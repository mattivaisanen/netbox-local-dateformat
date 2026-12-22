# Developer guide

How the plugin works and why, for anyone changing it.

## Rule one: display only

Nothing in this plugin writes dates or changes how they are parsed. Stored
data, CSV exports, the REST API and GraphQL stay ISO 8601, and the plugin
has no models or migrations, so a database can be moved to a NetBox
without the plugin. Keep it that way: a new feature that needs its own
table is a different plugin.

## Which format (`formats.py`)

`get_date_format()` reads the current request from NetBox's
`netbox.context.current_request` and returns, in order: the user's
preference, NetBox's `DEFAULT_USER_PREFERENCES` (via `UserConfig.get`),
the `LOCAL_DATE_FORMAT` system default, the `date_format` plugin setting,
then `d.m.Y`. `user.config` and `get_config()` are cached per request, so
this costs no queries per row. A preference or system default that isn't in
`DATE_FORMATS` is skipped, because the REST API accepts any value as a
preference. `settings.py` reads the plugin setting and checks it.

## Shorter timestamps

`timestamp_date_format()` shortens the date part of a datetime (never a
plain date): `D` (weekday) within the past 7 days, the user's format
without the year (`without_year()`) earlier in the same year, the full
format otherwise. Used by the `isodate`/`isodatetime` filters for
datetimes and by `DateTimeColumn.render`. The hover text shows the
full date and time, then NetBox's relative time.

## Where the settings live

- **User preference:** `PluginConfig.user_preferences` points at
  `preferences.py`. This is NetBox's documented hook; the value is saved in
  the existing `UserConfig.data` JSON.
- **System default:** NetBox has no hook for plugins to add configuration
  parameters, so `patches.add_system_default()` appends a `ConfigParam` to
  NetBox's `PARAMS` tuple and rebinds it where it was imported by name
  (`netbox.config`, `core.forms.model_forms`, `core.views`), then adds the
  field and a "Date Format" fieldset to `ConfigRevisionForm`. The value is
  saved in the existing `ConfigRevision.data` JSON. NetBox only reads
  parameters it knows by name, so the extra key is ignored without the
  plugin. It is not shown on the read-only System page (that template
  lists parameters by hand).

## What is patched (`patches.py`)

NetBox 4.x renders dates with its own ISO helpers and there is no plugin
hook for them:

| Patched | Used for |
|---|---|
| `netbox.tables.columns.DateColumn.render` / `DateTimeColumn.render` | Date columns in object lists. `value()` (CSV export) is not patched. |
| `netbox.tables.columns.CustomFieldColumn.render` | Custom date fields in object lists; other types go to the original |
| `utilities.templatetags.builtins.filters.isodate` / `isodatetime` (module and template library) | Detail pages, changelog, journal |
| `netbox.tables.columns.isodatetime` | Custom date and time fields in object lists (imported by name) |
| `django.utils.formats.get_format` | `DATE_FORMAT`, `SHORT_DATE_FORMAT`, `DATETIME_FORMAT`, `SHORT_DATETIME_FORMAT` only, i.e. `\|date` without an argument. Input formats are untouched. |
| `django.template.defaulttags.NowNode.render` | Only `{% now 'Y-m-d H:i:s T' %}` (footer, system page) and `{% now 'Y-m-d H:i' %}` (a site's local time) |
| `utilities.forms.widgets.DatePicker` / `DateTimePicker` `.get_context` | Adds `data-alt-input`, `data-alt-format`, `data-date-format` and `data-invalid-date`. flatpickr reads options from data attributes, shows a second input in the user's format and keeps the submitted field ISO. |
| `netbox.config.PARAMS` (also in `core.views` and `core.forms.model_forms`), `ConfigRevisionForm` | The system default, see above |

The template filters replace the originals outright. The other patches
remember them, so applying twice is safe.

## Typed dates (`templates/netbox_local_dateformat/inc/head.html`)

flatpickr's parser never rejects text: with `d.m.Y` it reads `2027-03-05` as
day 20, month 27 and rolls over to another date. A script in the page head,
added with NetBox's `PluginTemplateExtension.head()`, wraps `setDate()` on
the plugin's pickers, which flatpickr calls for all typed text. Typed text
must match the user's format or ISO 8601 exactly (leading zeros, seconds and
the time are optional). Otherwise the text stays visible and
`setCustomValidity()` stops the form from being submitted. The script also
moves the field's label to the input flatpickr shows.

- The script relies on `window.flatpickr`, which NetBox's `netbox.js` sets,
  and must run before NetBox creates the pickers on `DOMContentLoaded`.
- NetBox only creates pickers when the page loads. The script creates them
  for fields that HTMX adds later, with the same options.
- It is inline, so upgrading the plugin needs no `collectstatic`.
- Timestamps with a time zone (`...Z`, `+02:00`) are rejected, because the
  field has no time zone and the time would be saved wrong.
- The Django tests only check that the script and its message are on the
  page. After changing it, try the fields in a browser.

## Keeping it working across NetBox releases

The patched functions are NetBox internals, so a NetBox release can rename
or change them. If a patch no longer fits, `apply()` logs a warning and skips
it, and the dates it covers stay ISO. When testing a new NetBox release,
compare its versions of the functions above with the replacements in
`patches.py`, and try the date fields in a browser.

`ready()` runs no database queries.

## Running tests

From a NetBox checkout with this plugin installed in editable mode
(`pip install -e /path/to/netbox-local-dateformat`) and listed in `PLUGINS`:

```bash
python manage.py test netbox_local_dateformat
```

`tests/test_dateformat.py` tests the patched helpers directly,
`tests/test_views.py` renders a real NetBox page, and
`tests/test_preferences.py` covers the user preference, the System
default and where both are saved.

## CI

`.github/workflows/test.yml` runs `ruff check` and the tests on the newest
supported NetBox for each pull request. Run it by hand before a release to
test NetBox 4.7.0 as well.
