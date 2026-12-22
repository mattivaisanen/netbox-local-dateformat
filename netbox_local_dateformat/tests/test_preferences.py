import datetime

from django.core.cache import cache
from django.test import TestCase, override_settings
from django.urls import reverse

from circuits.models import Circuit, CircuitType, Provider
from core.models import ConfigRevision
from netbox.config import clear_config
from users.models import User

PREF = 'plugins.netbox_local_dateformat.date_format'


@override_settings(TIME_ZONE='UTC', LOGIN_REQUIRED=True)
class FormatChoiceTests(TestCase):
    """Each user's own choice, the System default, and the fallback."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_superuser('admin', 'admin@example.com', 'x')
        provider = Provider.objects.create(name='Provider 1', slug='provider-1')
        circuit_type = CircuitType.objects.create(name='Type 1', slug='type-1')
        cls.circuit = Circuit.objects.create(
            cid='C1', provider=provider, type=circuit_type, termination_date=datetime.date(2026, 10, 22),
        )

    def setUp(self):
        cache.delete('config')
        cache.delete('config_version')
        clear_config()
        self.client.force_login(self.user)
        self.today = datetime.date(2026, 10, 22)  # the circuit's end date

    def tearDown(self):
        cache.delete('config')
        cache.delete('config_version')
        clear_config()

    def set_system_default(self, fmt):
        ConfigRevision.objects.create(data={'LOCAL_DATE_FORMAT': fmt}).activate()
        clear_config()

    def set_user_format(self, fmt):
        self.user.config.set(PREF, fmt, commit=True)

    def page(self):
        response = self.client.get(self.circuit.get_absolute_url())
        self.assertEqual(response.status_code, 200)
        return response

    def test_fallback(self):
        self.assertContains(self.page(), self.today.strftime('%d.%m.%Y'))

    def test_system_default(self):
        self.set_system_default('d/m/Y')
        self.assertContains(self.page(), self.today.strftime('%d/%m/%Y'))

    def test_user_choice_wins_over_system_default(self):
        self.set_system_default('d/m/Y')
        self.set_user_format('Y/m/d')
        self.assertContains(self.page(), self.today.strftime('%Y/%m/%d'))

    def test_user_system_default_choice(self):
        self.set_system_default('m/d/Y')
        self.set_user_format('')
        self.assertContains(self.page(), self.today.strftime('%m/%d/%Y'))

    def test_unlisted_user_format_is_ignored(self):
        # The REST API accepts any value as a preference.
        for value in ('Y~m~d', 5, ['d']):
            with self.subTest(value=value):
                self.set_user_format(value)
                self.assertContains(self.page(), self.today.strftime('%d.%m.%Y'))

    def test_users_see_their_own_format(self):
        other = User.objects.create_user('other', 'other@example.com', 'x', is_superuser=True)
        # A new user's config starts out as the very dict that holds NetBox's
        # DEFAULT_USER_PREFERENCES, so set() on it would change the default for
        # everyone (in this test and all later ones). Reload it first.
        other.config.refresh_from_db()
        other.config.set(PREF, 'Y/m/d', commit=True)
        self.assertContains(self.page(), self.today.strftime('%d.%m.%Y'))
        self.client.force_login(other)
        self.assertContains(self.page(), self.today.strftime('%Y/%m/%d'))


@override_settings(LOGIN_REQUIRED=True)
class SettingsPageTests(TestCase):
    """The settings are saved in NetBox's existing storage, not new tables."""

    @classmethod
    def setUpTestData(cls):
        cls.user = User.objects.create_superuser('admin', 'admin@example.com', 'x')

    def setUp(self):
        self.client.force_login(self.user)

    def tearDown(self):
        cache.delete('config')
        cache.delete('config_version')
        clear_config()

    def test_preferences_page(self):
        url = reverse('account:preferences')
        response = self.client.get(url)
        self.assertContains(response, PREF)
        response = self.client.post(url, {PREF: 'm/d/Y'})
        self.assertEqual(response.status_code, 302)
        self.user.config.refresh_from_db()
        self.assertEqual(self.user.config.data['plugins']['netbox_local_dateformat']['date_format'], 'm/d/Y')

    def test_system_configuration_page(self):
        url = reverse('core:configrevision_add')
        response = self.client.get(url)
        self.assertContains(response, 'LOCAL_DATE_FORMAT')
        self.assertContains(response, 'Default date format')
        response = self.client.post(url, {'LOCAL_DATE_FORMAT': 'Y-m-d', 'comment': 'test'})
        self.assertEqual(response.status_code, 302)
        revision = ConfigRevision.objects.latest('pk')
        self.assertEqual(revision.data['LOCAL_DATE_FORMAT'], 'Y-m-d')
