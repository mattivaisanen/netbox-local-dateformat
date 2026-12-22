# Changelog

## Unreleased

Fixed:

- NetBox 4.8 and later refuse to load the plugin until it has been tested
  with them, instead of quietly showing ISO dates again after an upgrade.

## 0.1.0 (2026-11-21)

New:

- Show dates in NetBox's web UI as `dd.mm.yyyy` instead of ISO 8601:
  lists, detail pages, changelog, journal, date pickers in forms and the
  footer clock. Stored data, CSV exports and the API stay ISO.
- Each user picks their own format on the Preferences page; the default
  for everyone is set under Admin → System → Configuration. Both are saved
  in NetBox's existing settings, with no new tables or migrations.
- Timestamps from the past week show the weekday, and timestamps from
  earlier this year leave out the year.

Fixed:

- An ISO date typed or pasted into a date field (`2027-03-05`) is saved as
  that date. Before, it was saved as a different one without any warning.
- Text that isn't a date in your format or ISO, such as `31.02.2027`, is
  marked as an error and the form can't be saved until it is corrected.
  Before, it was changed to another date or emptied the field. This also
  applies to other separators (`05/03/2027` when your format is
  `05.03.2027`) and two-digit years.
- Date fields keep working when NetBox redraws a form, for example after you
  choose a virtual machine type. Before, a date typed as `05/03/2027` could
  be saved with the day and month swapped.
