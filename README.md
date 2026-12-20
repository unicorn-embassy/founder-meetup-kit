# Founder Meetup Kit

Plan and run a founder event with a practical checklist, reusable templates and an AI skill for Claude Code, Codex and other agents.

It is for anyone who wants to bring founders together in their city: community organizers, founders, coworking spaces, and teams that plan a workshop, a side event or a small conference. You can use it on your own or with your team. You do not need an AI agent to use the templates.

The process comes from the guide [How to host a founder meetup](https://unicornembassy.com/guide) by Unicorn Embassy, a community for founders.

Need help with your event? https://unicornembassy.com/guide#event-help

## What is inside

| Part | What it is for |
|---|---|
| [downloads/event-planner.xlsx](downloads/event-planner.xlsx) | One spreadsheet with the brief, the checklist, facts, venues, speakers, registrations, channels, run sheet, follow-up and review |
| [founder-meetup/SKILL.md](founder-meetup/SKILL.md) | Instructions for an AI agent |
| [founder-meetup/stages/](founder-meetup/stages/) | 17 stages, from the brief to the review. Each one has steps, approvals and a "done when" list |
| [founder-meetup/templates/](founder-meetup/templates/) | The event brief, messages to venues, speakers and guests, the run sheet, trackers and emails |
| [founder-meetup/checklists/](founder-meetup/checklists/) | The full task list (141 tasks) and short lists for publishing, the event day and the days after |
| [founder-meetup/references/](founder-meetup/references/) | How to adapt the process to 20, 50 or 150 guests, to other formats, and which tools to start with |

The task list was rewritten for any organizer, so its tasks do not match the steps in the guide one to one.

## Use it without an agent

1. Open `downloads/event-planner.xlsx` in Excel, Google Sheets or LibreOffice.
2. Fill in the Event brief tab, then set your guest target in the Registrations tab.
3. Go through the Checklist tab from top to bottom. Open the stage file when you need more detail, and copy messages from the templates folder.

The `.md` files are plain text. They open in any text editor and look best on GitHub.

## Install it for Claude Code or Codex

1. Download this repository as a ZIP, unzip it and find the `founder-meetup` folder that contains `SKILL.md`.
2. Copy that folder into your project: `.claude/skills/` for Claude Code or `.agents/skills/` for Codex. Create the folder if it does not exist.
3. Start a new session in your project and ask: "Use the founder-meetup skill to help me plan an event in [city]."

The result should look like `.claude/skills/founder-meetup/SKILL.md` or `.agents/skills/founder-meetup/SKILL.md`. Folders that start with a dot are hidden by default on a Mac. Press Cmd+Shift+. in Finder to see them.

If your agent does not support skills, give it the `founder-meetup` folder and ask it to follow `SKILL.md` as instructions.

## First prompts

**Plan a new event**

> Use the founder-meetup skill. I want to organize a free founder meetup in [city] for [audience]. Help me write the brief and decide what to do first.

**Review an existing plan**

> Use the founder-meetup skill to review my event plan. Show me what is missing, what needs approval and what might stop us from opening registration.

**Find a venue**

> Use the founder-meetup skill to help me compare venue options for [event]. Prepare a tracker and draft the first messages. Do not contact anyone.

**Improve registration**

> Use the founder-meetup skill to review my current registrations, target and distribution plan. Tell me which assumptions need checking and prepare a plan for the remaining time.

**Prepare for event day**

> Use the founder-meetup skill to turn my confirmed program into a run sheet. Include guest arrival, speaker changes, equipment checks and a fallback plan.

**Follow up**

> Use the founder-meetup skill and my event notes to prepare a recap, thank-you messages and a 30-day follow-up plan.

**Explore a new market**

> Use the founder-meetup skill to help me decide whether a founder event would be useful for reaching [audience] in [market]. Start with the conversations and outcomes we need.

## What the agent does and what you decide

The agent can research, plan, draft, calculate and check. The skill tells it to ask you before it contacts anyone, publishes anything, pays, or accepts terms. You choose the format, the venue, the people on stage and the final texts.

These are instructions, not a technical lock. If your agent has access to your email or social accounts, keep its own permission settings on as well.

Keep guest lists, private messages and passwords out of public repositories, including your copy of this one.

## License

MIT. You can use, change and share the kit, also for paid events. See [LICENSE](LICENSE).
