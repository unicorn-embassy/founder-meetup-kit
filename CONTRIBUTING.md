# Three ways to help

1. **Add a place.** Add a public listing route to `data/event-places.csv` at the kit root (inside the skill for a standalone copy). Open the submission rules, confirm who may post and state conditions on free access. Include a date (YYYY-MM-DD). Use UTF-8 and this header:
   ```csv
   id,level,posting_rules,site_timing,name,url,country,city,region,type,audience,free_submission,suggested_days_before,who_can_submit,how_to_submit,watch_out_for,link_checked
   ```
2. **Share a lesson.** Use the [field note](.github/ISSUE_TEMPLATE/field-note.md). Give the format, the decision that failed, one change and how to check it. Label an untested idea as a trial.
3. **Translate one tool.** Start with a card or checklist. Keep links, IDs, commands and CSV headers intact. Ask a local organizer to try it. Note the language and original version.

Use roles and fictional inputs. Keep completed plans, contacts, private numbers, credentials, local paths and saved rounds outside the kit. Submit only work you can share under MIT. Follow [credits](CREDITS.md) for any third-party material.

## Check a change

```sh
python3 -B -m unittest discover -s tests
python3 skills/founder-meetup/scripts/meetup.py selftest
python3 tools/build_release.py --out dist
```

Run these before you open a pull request. You need Python 3.11 or newer and Node for the scoring test. Check the HTML example manually too. The archive uses an explicit inventory in [the builder](tools/build_release.py). Add intended files there. Inspect changed binary content and metadata before updating its digest. Review the archive list and text by hand: a pattern scan cannot identify every person or confidential figure.
