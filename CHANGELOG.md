# Changelog

## 0.2.0 (2026-12-22)

New:

- Hover over a timestamp to see its full date and time. Lists show it too.
- A warning from commands such as `manage.py migrate` when the `date_format`
  setting can't be used in date fields.

Changed:

- A saved date format that isn't one of the listed choices is ignored, and
  the next default is used. The `date_format` setting still takes others.
- Python 3.12 or later is required, as in NetBox 4.7.
- All texts are reviewed and use clear, standard English.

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
- Custom date fields use your format in lists.
- A site's local time uses your format.
- Clicking a date field's label goes to the field, and screen readers read
  the label.
- The date and the time of a timestamp always use the same time zone.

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
