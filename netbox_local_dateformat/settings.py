"""Reads PLUGINS_CONFIG and warns about wrong values."""
import re

from django.core.checks import Warning, register

from netbox.plugins.utils import get_plugin_config

PLUGIN = 'netbox_local_dateformat'
FALLBACK = 'd.m.Y'

# Letters that mean the same in Django, which shows dates, and in flatpickr,
# which NetBox's date pickers use.
SHARED_LETTERS = set('dmYjny')


def get_date_format_setting():
    """The date_format setting, or the fallback when it isn't usable."""
    value = get_plugin_config(PLUGIN, 'date_format')
    return value if value and isinstance(value, str) else FALLBACK


@register()
def check_settings(app_configs, **kwargs):
    """Runs with manage.py commands such as migrate. No database queries."""
    value = get_plugin_config(PLUGIN, 'date_format')
    if not value or not isinstance(value, str):
        return [Warning(
            f'date_format must be a date format such as "{FALLBACK}". The default "{FALLBACK}" is used.',
            id=f'{PLUGIN}.W001',
        )]
    # A letter after a backslash is plain text, not a format letter.
    letters = set(re.findall(r'[A-Za-z]', re.sub(r'\\.', '', value)))
    if unsupported := sorted(letters - SHARED_LETTERS):
        return [Warning(
            f"date_format contains letters that date fields in forms do not support: {', '.join(unsupported)}.",
            hint='Use only d, m, Y, j, n and y.',
            id=f'{PLUGIN}.W002',
        )]
    return []
