# Founder Meetup Kit

A free kit for organizing a founder meetup, a pitch night or a small conference. Inside: an Excel planner, templates you can print or edit, and a skill for Claude Code and Codex. You don't need to code.

Made by [Unicorn Embassy](https://unicornembassy.com/?utm_source=github-kit&utm_medium=readme-intro) after 220+ startup events in 8 countries. We put our [first Bangkok meetup](https://unicornembassy.com/en/events/bangkok-2026-12-04?utm_source=github-kit&utm_medium=readme-bangkok) together in 17 days. 274 people signed up, and we spent $0 on ads.

![The Today tab of the planner: tasks, owners, due dates and how many seats are still free to offer.](docs/cover.png)

## Start with the planner

[Download the Excel planner](https://github.com/unicorn-embassy/founder-meetup-kit/raw/main/downloads/event-planner.xlsx). The download starts right away, no account needed.

1. Open the **Today** tab and enter your event date and the day you start planning.
2. Choose a format: Dinner, Meetup, or Full if you also have talks, pitches, partners or a recording.
3. Enter how many guests the room can hold and how many you've already accepted. Add seats set aside and seats offered to people who haven't replied yet. Enter 0 for none.

You'll see what to do first, by when, and how many places you can still offer. Change the names in the Owner column to the people on your team.

Using Claude Code or Codex? [Install the skill instead](#for-claude-code-and-codex).

## Or take one file

Each of these works on its own.

| Start with your job | Take this |
|---|---|
| Agree on what the event is for | [One-page brief](skills/founder-meetup/templates/event-brief.md) and [formats: dinner, meetup, talk, conference](skills/founder-meetup/references/event-formats.md) |
| Find a room | [Compare venues and agree on terms](skills/founder-meetup/templates/venue-agreement.md), including standing space and minimum spend |
| Choose a speaker | [Check what they can teach](skills/founder-meetup/templates/speaker-brief.md) and [rehearse the talk](skills/founder-meetup/templates/talk.md) |
| Work with a sponsor | [Work out what to charge](skills/founder-meetup/templates/partner-proposal.md), [agree on terms](skills/founder-meetup/templates/deal.md) and [report the results](skills/founder-meetup/templates/partner-report.md) |
| Bring people in | [327 places to reach an audience](data/event-places.csv) in 27 countries: where you can post yourself, where you ask an editor and where you offer a partnership. Also, [how to choose among them](skills/founder-meetup/stages/12-distribution.md) |
| Decide how many sign-ups to accept | [Registration calculator](skills/founder-meetup/templates/registration-calculator.md) |
| Run a pitch contest | [Judge cards to print](skills/founder-meetup/templates/judge-card.pdf), [rules](skills/founder-meetup/templates/scorecard.md) and an [offline score sheet with a separate pitch timer](skills/founder-meetup/templates/pitch-desk.html) |
| Let a local team run the evening without you | [Host notes](skills/founder-meetup/templates/host-script.md), [handover](skills/founder-meetup/templates/handover.md) and [backup plan](skills/founder-meetup/templates/backup-plan.md) |

**Why a calculator for sign-ups?** About half the people who sign up for a free event come. Say you have 40 chairs and the venue allows 55 people, including those who stand. With 80 sign-ups you'll usually see about 40 guests. On a popular night, when 65% come, that's 52, and you're still within the limit. The planner tells you when to close registration. For a dinner or a workshop, where everyone needs a seat, it counts every place.

## Ask Yan

[Yan Nerovny](https://nerovny.com/?utm_source=github-kit&utm_medium=readme-founder) founded Unicorn Embassy and replies to every message himself. [Send him your plan](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=plan-review&utm_source=github-kit&utm_medium=readme-start#event-help) and the decision you're stuck on - a simple question is free.

He also helps [run events](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=organize&utm_source=github-kit&utm_medium=readme-start#event-help), sets up meetups for [companies entering a new city](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=new-market&utm_source=github-kit&utm_medium=readme-start#event-help) and works with [venues, partners and local hosts](#contact-yan). For paid work you agree on the scope and price first.

## For a team of volunteers

One person keeps the planner. Upload it to your shared drive and agree who updates it. Before the event, print the notes each person needs: [host](skills/founder-meetup/templates/host-script.md), [local lead](skills/founder-meetup/templates/handover.md), [backup plan](skills/founder-meetup/templates/backup-plan.md).

[Lakeport](examples/lakeport/README.md) is a finished practice event with made-up names. You can see how the team split the work, how they moved to another venue and what they still owed people after the event.

The files are in English. You can translate and change them for your city.

## For Claude Code and Codex

Run this in an empty folder where you want to keep the event:

```sh
npx skills add unicorn-embassy/founder-meetup-kit
```

Then ask: "Use founder-meetup. We're running a 40-seat meetup in ten days. What should we decide today?"

The skill keeps the plan in a local folder. You tell it when a venue or a speaker replies, and it shows what is due and what is still open. The scripts work only with local files. The skill tells your assistant to ask you before it sends, books or publishes anything.

### Try a venue change

A made-up venue cancels a week before the event. The demo finds three places in the sample files that still show the old address and writes an update for guests. You need Python 3.11 or newer and no packages.

```sh
git clone https://github.com/unicorn-embassy/founder-meetup-kit
cd founder-meetup-kit
python3 skills/founder-meetup/scripts/meetup.py demo
```

- The skill's main file is about 5 KB. It opens other files only when a task needs them.
- The planner is plain Python with no packages, no account and no network calls.
- Without npx: [download the skill](https://github.com/unicorn-embassy/founder-meetup-kit/releases/download/v2.2.0/founder-meetup-skill-v2.2.0.zip) and unzip it into `.claude/skills/` or `.agents/skills/`. To check it, run `python3 founder-meetup/scripts/meetup.py selftest` from that folder. If you copy it by hand, keep [LICENSE](LICENSE) and [CREDITS.md](CREDITS.md) with it.
- [All commands](skills/founder-meetup/references/commands.md) and [two longer practice runs](examples/practice-runs.md): 40 guests in ten days, 600 guests in four months.
- Excel and the skill don't sync. Pick one of them for each event.

## Where it comes from and how it's tested

The process comes from our own meetups and from [public guides and standards](CREDITS.md). The repository has tests for the planner, the schedule, a change of venue and the release files, and the examples use made-up events. You can change the default deadlines and show-up rates. Try them on your event and [tell us where they fail](CONTRIBUTING.md).

Did something go wrong at your event that the kit didn't catch? [Describe it](https://github.com/unicorn-embassy/founder-meetup-kit/issues/new/choose) with made-up names. Developers can add it as a test. [Contribute](CONTRIBUTING.md) · [Roadmap](ROADMAP.md) · [Changes](CHANGELOG.md) · [MIT license](LICENSE)

## Contact Yan

Each link opens a form with your request selected. Yan reads it and replies himself. A simple question is free. If you want him to help run your event, you agree on the work and price first.

| What would you like to do? | What to tell Yan |
|---|---|
| [Check my plan](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=plan-review&utm_source=github-kit&utm_medium=readme-contact#event-help) | Share the plan and what you can still change. Yan can point out which assumption to test first and how. |
| [Get help running my event](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=organize&utm_source=github-kit&utm_medium=readme-contact#event-help) | Say what's booked and which parts you'd like Yan to handle. |
| [Meet founders in a new market](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=new-market&utm_source=github-kit&utm_medium=readme-contact#event-help) | Yan can organize the meetup for your team. Which city is your company exploring? Who would you invite, and what do you want to learn from them? |
| [Sponsor or partner with Unicorn Embassy](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=partner&utm_source=github-kit&utm_medium=readme-contact#event-help) | Who would your team like to meet? What could you help them do? |
| [Offer a venue](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=venue&utm_source=github-kit&utm_medium=readme-contact#event-help) | Include the city, available dates, number of seats and total guest limit. For scale: our first Bangkok meetup drew 274 registrations and about 160 guests. |
| [Host a Unicorn Embassy meetup in my city](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=city-lead&utm_source=github-kit&utm_medium=readme-contact#event-help) | Tell Yan where you'd host and who you'd invite. Unicorn Embassy can help with the format, invitations, speakers from other cities and the local chat. You agree on who does what before the first meetup. [What a city lead does](https://unicornembassy.com/en/city-leads?utm_source=github-kit&utm_medium=readme-contact) |

Prefer to write directly? <yan@nerovny.com> · [Telegram](https://t.me/nerovny) · [LinkedIn](https://www.linkedin.com/in/nerovny/)

Read the [full meetup guide](https://unicornembassy.com/guide?utm_source=github-kit&utm_medium=readme-guide), see [how partnerships work](https://unicornembassy.com/en/partners?utm_source=github-kit&utm_medium=readme-partners) or [what a city lead does](https://unicornembassy.com/en/city-leads?utm_source=github-kit&utm_medium=readme-city-leads).

Looking for a speaker or a co-host? Check the [city chats](skills/founder-meetup/data/city-chats.csv) or [join an upcoming meetup](https://luma.com/unicorn_embassy?utm_source=github-kit&utm_medium=readme-events).
