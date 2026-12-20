# Local planner

Use Python 3.11 or later with local time zones. No Python packages or account needed.
From the kit folder, run this line once per terminal session:

```sh
meetup() { python3 skills/founder-meetup/scripts/meetup.py "$@"; }
```

If you installed just the skill, use the full path to [meetup.py](../scripts/meetup.py) instead.
Keep your event folder outside the kit. The names and dates below are for practice.

## Start a meetup

```sh
meetup new ../night --city Oslo --tz Europe/Oslo --date 2027-01-10 --venue Mill
meetup today ../night
meetup done ../night "Event brief" --note "Founders can try a customer question. Free room."
meetup wait ../night Venue --note "Mill: can we use the side door?"
meetup today ../night
```

Leave out the date or venue if it is open. Use `--format dinner` for a private meal.
To include talks or pitches, add `--modules talks,pitches` to new. Other options are partners and recording.
For an existing folder without event.json, use `adopt` instead of new. Review the files it lists.

Use `today` each morning, `next` to start early and `status` for all tasks.
Copy a task name in quotes. Edit owners in event.json.

- `wait` records a question. Add `--approval` for a decision. Use `unwait` when the reply comes.
- `later ../night "Guest list" --until 2027-01-03 --note "Check new totals"` sets a due date.
- `skip` needs a reason in `--note`. Use `undo` to reopen a task. Review later work too.

## Change the venue

Mill cancels. Loft confirms in writing. Preview the move, then save it:

```sh
meetup unwait ../night Venue
meetup change ../night --venue Loft --map https://example.org/loft --dry-run
meetup change ../night --venue Loft --map https://example.org/loft
meetup done ../night Venue --note "Loft confirmed date, seats, entrance and backup in writing"
meetup check ../night
```

Only event.json changes. Edit each draft yourself. The search covers visible local text files
(Markdown, TXT, CSV, TSV, HTML, ICS and EML) including subfolders.
Check images, attachments and live pages by hand. Ask before sending the guest draft.

## Plan the evening

```sh
meetup run-show ../night --start 18:00 --end 20:00 --clear 10
meetup run-show ../night
meetup pack ../night --role host
meetup after ../night
```

The first command saves a draft for a small group. The room must be empty by 20:00.
Edit the blocks in event.json, then run the second command to see your changes.
Use `--role tech` or `--role lead` for the rest of the team.
To save a copy, add `> ../night/host.txt` to the host command.

After the event, record the door count and [team notes](../templates/handover.md).
Use `done` as each task is finished. Run `close ../night` to find missing proof.

## For agents

Append `--json` for plain lines, exit code and command data such as tasks, changes, blocks or scenarios.
Exit 0 means no blocking issue was found. Read manual checks too. Exit 1 means blocked. Exit 2 means fix the input or file.
Use `--dry-run` to preview edits. Set `NO_COLOR` for a terminal without colour. Redirected output has no colour or icons.

## Manual install

Copy the whole founder-meetup folder into your project's `.agents/skills/` for Codex
or `.claude/skills/` for Claude Code. Start a new session.
Other agents can follow [SKILL.md](../SKILL.md) directly.

## What check can see

Keep one private event.json (schema_version 2, created by new). Change core facts through `change`: date (YYYY-MM-DD), venue, map, speakers, partners, teams and deck. Separate multiple names with semicolons. A venue change clears the old map unless supplied. Keep confirmation, date, source and permission to use each fact in your [source log](../templates/fact-sheet.csv). Update both records after a decision.

Edit these sections of event.json as needed. Example entries:

```json
{
  "materials": {
    "invitation": {"file":"invite.md","uses":["date","venue","map"],"recipient":"team-a","channel":"email","sender":"lead","time":"2027-03-10 10:00 Lisbon","context":"Read reply, no prior invitation","decision":"yes","attachments":[]},
    "tickets": {"external":true,"uses":["date","venue"]},
    "full": {"file":"show.mp4","uses":["teams"],"includes":["team-a"]}
  },
  "permissions": {"team-a":{"full":"no"}},
  "promises": [{"item":"Venue credit","proof":"","delivered":false}],
  "registration_open": true
}
```

Run `check night`. Register each item, including automatic emails and external pages. Local paths stay under the event folder. Use one line per field in plain text, CSV or Markdown: `Date: 2027-03-19`, `Weekday: Friday`, `Venue: Loft`, `Map: https://example.org/map`. Only declared facts are compared. Use `Deadline:` or `Previous date:` for another valid date. Add count_source for Registrations or Attendance and counted: true only for a real count. Label estimates. Check prose, roles, attachments, actual URLs, ticket settings and QR codes yourself. A script cannot verify agreements or read a video.

After checking a changed item, set stale to false. For a live page add verified with its check date and proof. List everyone in a cut under includes. Record yes only for that exact use. A new edit needs new permission.

Run `review-message night invitation --recipient team-a`. A decision means the organizer selected that person for this offer. First show the exact action and obtain explicit send approval. Only then copy the printed version into approved and log who approved it. Run again. Clear expired approval before a new review. Record delivery as sent or unknown to stop retries. Never infer consent from a matching version.

## Day plan

To write a custom plan, replace the show section of event.json with a plan like this one. Times are local within one day. Use unique crew IDs per person, even when one person holds two jobs. Example:

```json
{"version":"v1","start":"18:00","end":"20:00","clear":10,"blocks":[
  {"name":"Welcome","minutes":10,"pages":2,"crew":{"host":"A","door":"B"}},
  {"name":"Pitches","minutes":0,"pitch":4,"talk":3,"questions":4,"switch":1,"judges":3,"spares":2,"pages":20,"crew":{"host":"A","timer":"B"}},
  {"name":"Meet","minutes":40,"pages":1,"crew":{"host":"A"}}
]}
```

Run `run-show night`, then `delay night --minutes 15`. Set at to HH:MM on a fixed start. A pitch block calculates minutes from team count, talk, shared questions and changes between teams. Include real page counts. On a change, update version, blocks and counts, verify the PDF, then clear show.stale. Use `pack night --role host` (or tech, lead) for the schedule and role notes. Add a "cue" string to each block for your own instructions. For longer checklists, use the [host card](../templates/host-script.md), [tech check](../templates/tech-check.md) and [team roles](../templates/roles.md).

Run `after night` for outstanding work. Record delivery proof, set registration_open to false after checking every route, then run `close night`. This audits the record only. Resolve open tasks and manual checks before calling the event closed.
