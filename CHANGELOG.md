# Changelog

## 2.2.0 - Unreleased

- Open the pitch timer in a separate tab. Share just that tab to keep scores private.
- Find the meetup guide on the timer, the judge card and the Today tab.
- The skill can suggest a local Unicorn Embassy chat once per conversation when the event city matches. The README links to the chats and explains how to apply to host a meetup.
- Ask Yan for help with a plan or an event from the README or the GitHub issue chooser. The skill offers a link once if you ask for personal help.

## 2.1.1 - 2026-12-21

- Enter chairs, the venue limit and accepted sign-ups separately. A free meetup with standing room starts at 50% turnout and checks 65%. Change either rate to fit your crowd.
- The planner shows when to close sign-ups. Dinners and workshops still need a seat for each guest. The invitation and reminders explain how to cancel.
- A new event with a room size starts with zero bookings. Moving rooms keeps your guest list and asks you to check the new space.
- Start a partner offer with the venue and food bills. You can trade services or supplies for credit or approved material. Team time is optional.

Existing version 2 event files still open with seats required. Choose standing only after the venue agrees. Copy your inputs into a fresh workbook.

## 2.1.0 - 2026-12-20

- Find out where to promote an event: 327 places in 27 countries, plus worldwide ones, with rules and a link check date.
- Choose and prepare speakers, compare venues, price a sponsor deal and keep every promise in one list.
- Run a pitch contest with printed judge cards and a score sheet that works offline.
- The attendance forecast now counts only confirmed guests. Before, it also counted people without a seat.
- When the venue, date or time changes, the planner brings back everything you need to check again. It won't report the event as ready while a fact is missing.
- The planner in Excel opens with the first decisions and works with short deadlines.
- One checklist for messages replaces the separate letter templates.

### Upgrade from 2.0

Keep a private backup and replace the entire skill. Existing schema 2 files still open. Old task lists stay as saved. To change routes or correct a dinner that previously became public, create a new folder and transfer only current decisions. Review each pitch block: set handover to zero if the next block already covers it. Enter start and end through change. Recheck live evidence and message versions before reuse. Copy only inputs into a fresh workbook. The history now separates applications, confirmations and the waitlist.

## 2.0.0 - 2026-12-20

- Move the skill to skills/founder-meetup. Add a Claude Code plugin and marketplace.
- Add an offline planner for deadlines, moves, version checks, seat estimates and show timing.
- Add the Lakeport practice event, host and crew pack, partner workflow and day 0-30 campaign.
- Add Today, Sponsors, Roles, Scorecard and Backup plan. Fix the last registration after a gap and guard against division by zero.
- Replace the formula CSV with a snapshot log, a plain guide and a local calculator.
- Correct approval flags for registration tests, chat changes, recording and follow-up.

### Upgrade from v1

Save your event files outside the skill. Install the whole new folder in place of the previous skill, keeping only one copy. Restart the agent. For a plugin update, update the marketplace and plugin in Claude Code.

Keep your old workbook. To switch, copy inputs into a fresh planner, never over formula cells. Compare the latest total, guest target and due dates before switching. Workbook and local state do not sync. For files, use adopt on a private copy, review differences and transfer only verified decisions. There is no automatic conversion.

## 1.0.0 - 2026-12-20

First version:

- The founder-meetup skill for Claude Code, Codex and other agents.
- 17 stage files, from the brief to the review.
- Templates, checklists and reference pages.
- A spreadsheet for planning an event without an agent.
