# Founder Meetup Kit

Running your first founder meetup or pitch night?
Enter the date to see what to do today and whose reply you need.
Make a timed plan for the host and keep track of what you promised guests.

| [**Download the Excel planner**](https://github.com/unicorn-embassy/founder-meetup-kit/raw/refs/heads/main/downloads/event-planner.xlsx) | [**Install for your AI agent**](#install) |
| --- | --- |

Try a move: the venue cancels a week before the meetup.
Find the old address in two drafts and see what to tell guests.

From the kit folder, with Python 3.11 or later:

```sh
python3 skills/founder-meetup/scripts/meetup.py demo
```

![Today's tasks, the host's notes and the evening plan](docs/cover.png)

## I want to...

- [Plan my first meetup](https://unicornembassy.com/en/templates/meetup-planning-checklist) - [write a short brief](skills/founder-meetup/templates/event-brief.md)
- [Work out how many sign-ups I need](https://unicornembassy.com/en/tools/event-attendance-calculator)
- [Ask a venue for a room](https://unicornembassy.com/en/templates/venue-request-email)
- [Plan the evening](https://unicornembassy.com/en/templates/run-of-show) - [get the host script](skills/founder-meetup/templates/host-script.md)
- [Change the venue](skills/founder-meetup/references/commands.md#change-the-venue) - [check every place guests might see the old address](skills/founder-meetup/templates/backup-plan.md#if-the-date-or-venue-changes)
- [Write a partner report](skills/founder-meetup/templates/partner-report.md)
- [Print judge sheets](skills/founder-meetup/templates/scorecard.md) - one per team per judge

**Using Excel?** Save a private copy of the [workbook](downloads/event-planner.xlsx).
On **Today**, enter your date and choose Dinner, Meetup or Full.
Filter **Action** for Today and Overdue. Mark tasks you can skip as Not needed.

![A venue cancels. Find the old map, fix the drafts and check them again.](docs/demo.gif)

## Install

Choose one option. For Codex or Claude Code, run the [Skills CLI](https://skills.sh/docs/cli) in your project:

```sh
npx skills add unicorn-embassy/founder-meetup-kit
```

Or install the [Claude Code plugin](https://code.claude.com/docs/en/plugins/install#add-and-install-from-your-shell) with Claude Code 2.1.292 or later:

```sh
claude plugin install meetup-kit --marketplace unicorn-embassy/founder-meetup-kit
```

Start a new session. For the plugin, type `/meetup-kit:founder-meetup`.
Try this request:

> Use founder-meetup. I want 30 founders in Lisbon to meet their first customers.
> We have three weeks and no room yet. What should I do today?
> Keep all messages as drafts.

**Working offline?** [Start a local event](skills/founder-meetup/references/commands.md) with Python 3.11 or later.
The scripts use local files. They cannot send messages or publish pages.
Keep each event outside the kit. The planner and Excel do not sync.

[Manual install](skills/founder-meetup/references/commands.md#manual-install) - [Upgrade from v1](CHANGELOG.md#upgrade-from-v1)

## Where this came from

At Unicorn Embassy we have run 220+ events in 8 countries since 2023.
Here are two things we now check.

**[Bangkok](https://unicornembassy.com/en/events/bangkok-2026-12-04)** - We had 274 sign-ups across all platforms.
We estimate about 160 people came. The planner keeps sign-ups, seats and the door count separate.

**[Tbilisi](https://unicornembassy.com/en/events/how-americans-do-business-tbilisi)** - A local team ran the evening.
Ten teams pitched. Guests could vote for more than one team.
We keep the public vote separate from each team's private feedback.

[Read the guide](https://unicornembassy.com/guide) - [Try a fictional event](examples/lakeport/README.md) - [Contribute](CONTRIBUTING.md) - [MIT license](LICENSE)
