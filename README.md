# netbox-local-dateformat

NetBox shows every date as year-month-day (`2026-10-22`) and has no setting
to change it. This plugin lets each user see and type dates the way they are
used to, for example `22.10.2026`. It is for teams who find the ISO format
slow to read or easy to mistype.

Only the display changes. The plugin adds no database tables, so the
database can be moved to a NetBox without it as is.

## What it does

- Each user picks a format under *Preferences* → *Plugins* → **Date format**.
- An administrator sets the default for everyone under *Admin → System →
  Configuration* → **Default date format**.
- Dates follow the format in lists, detail pages, the changelog, the
  journal, custom fields, a site's local time and the page footer.
- Date fields in forms show and accept the format. ISO dates can also be
  typed or pasted. Anything else is marked as an error.
- Timestamps are shortened: the weekday within the past week
  (`Thu 14:55:07`), no year earlier this year (`15.10. 14:55:07`). Hover for
  the full date and time.

Formats: `31.12.2026`, `2026-12-31`, `31/12/2026`, `12/31/2026`,
`31-12-2026`, `2026/12/31`.

Stored data, CSV exports, the REST API and GraphQL stay ISO 8601.

## Requirements

NetBox 4.7 or later (tested on 4.7.0 and 4.7.7). On an older NetBox the
plugin is skipped with a warning and NetBox starts without it.

## Installation

In NetBox's Python environment:

```bash
pip install git+https://github.com/mattivaisanen/netbox-local-dateformat.git@v0.2.0
```

Add the plugin to `configuration.py` and restart NetBox:

```python
PLUGINS = ["netbox_local_dateformat"]
```

There are no migrations. The optional setting is described in
[docs/configuration.md](docs/configuration.md).

For netbox-docker, install it in a custom image (see the netbox-docker wiki
on using plugins) and list it in `configuration/plugins.py`.

## Upgrading

Install the new version the same way, then restart NetBox and its worker:

```bash
pip install --upgrade git+https://github.com/mattivaisanen/netbox-local-dateformat.git@v0.2.0
sudo systemctl restart netbox netbox-rq
```

**Admin → System → Plugins** shows the installed version.

## Uninstalling

Remove the plugin from `PLUGINS`, restart NetBox and run
`pip uninstall netbox-local-dateformat`. Dates go back to ISO 8601. The saved
format choices stay in NetBox's own settings and are ignored.

## Documentation

- [Configuration](docs/configuration.md)
- [Developer guide](DEVELOPER.md)
- [Changelog](CHANGELOG.md)

## License

Apache License 2.0. See [LICENSE](LICENSE).
