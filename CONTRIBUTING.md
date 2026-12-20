# Share one useful change

Start with a field note or a bug report. Tell us where the plan broke, what the person in the room needed and how someone else can check the fix. Use fictional details. Keep guest lists, contact details, judge feedback and private terms out of issues and files.

For a change, edit the original under [skills/founder-meetup](skills/founder-meetup/). Keep it usable on its own. Use plain English and Python 3.11+ with the standard library. If you change [task dates](skills/founder-meetup/data/tasks.json), update Today to match. Try one small dinner and one pitch night. Show what changed and how you checked it.

From the kit root:

```sh
python3 -B -m unittest discover -s tests
python3 skills/founder-meetup/scripts/meetup.py selftest
python3 tools/build_release.py
claude plugin validate . --strict
claude plugin validate .claude-plugin/plugin.json --strict
```

The last two checks need Claude Code. To build the kit and skill archives locally, add `--out dist` to the release check. It reads the version from the plugin manifest. Review the contents manually, including workbook metadata and example files. The checks catch common mistakes, not every private detail.
