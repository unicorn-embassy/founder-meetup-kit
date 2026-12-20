# Lakeport - fictional example

All names, places, dates, decisions and figures here are made up. Links in the [practice invitation](invitation.md) are examples. Nothing was sent. [Local state at day 30](event.json) runs offline.

**Idea.** Two founders need a first pilot. Invite 32 local makers to learn one customer question and try it with a neighbor. Free entry. The Loft provides the room and Bench lends a recorder. No spend required. Check two weeks later whether either team tried the question.

**Before.** Ask on the form: "What kind of buyer do you need to meet?" Start with the library calendar, then the maker group. At day -7 we had two teams and only one judge. A second request asked for people who had bought a pilot. Two more judges agreed. One booking list: 36 confirmed, four waiting, 40 guest seats after crew. The remaining seats are held for access needs. This example opts into a door count.

**Move.** The first venue fell through. The lead got written confirmation for Loft on Friday 19 March 2027. The original date stayed as the application deadline. See the move in the history of event.json. Recheck the ticket cutoff, scheduled reminders, map, east entrance, calendar, confirmation and speaker availability. Reuse the approved bio. Before sending a notice, check who already got an automatic update.

**Offer to Bench.** Can you lend a recorder by 17:00 and show our operator how to check sound? We will credit you in the invitation and on the closing slide, then send the recap by March 26. You can see what founders ask about a first pilot. Tell us which question helped. No guest list or rights to reuse the recording.

## Host and screen copy - v1, 19 pages, Lisbon time

A leads locally. B runs slides, C counts at the door, D keeps time. A can cut the open mic if access is late. B has a second laptop and paper prompts. At 17:30 test both mics, play back the recording and check page 19 offline. Record only the talk.

| Local | Screen | Cue |
|---|---|---|
| 18:00 | 1 | Ask for one buyer each guest wants to meet. Take 30 seconds each. |
| 18:20 | 2-3 | Pair up. Ask what the other person last bought for work. Welcome and exits. |
| 18:30 | 4-7 | Maker: winning a first pilot. Fixed start. Start recorder. |
| 18:45 | 8 | Stop recording. What made the buyer say yes? |
| 18:55 | 9 | Three judges. Print six sheets plus two spares. |
| 19:00 | 10-17 | Kite on 10-13, Reed on 14-17. Three minutes each, four for questions, one change of one minute. Handover is zero here: the vote block owns it. |
| 19:15 | 18 | One paper vote per guest for a project to hear more about. Thank Bench. Collect sheets. |
| 19:20 | 19 | Ask a founder for their next question. Give a warning at 19:35. |
| 19:45 | Off | Guests leave. Pack in ten minutes. Hand back by 20:00. |

## After

- **Night:** 30 guests counted by C. B backed up the talk. Six sheets collected. Closed tickets and reminders.
- **Day 1:** "What did your last pilot replace? Try asking that before showing a demo. Which answer surprised you?" Sent to the booking list in this example, including people who missed the evening.
- **Day 3:** Three sheets returned privately to each team. No pitch video. Maker reviewed the talk.
- **Day 7 - report to Bench:** "We reached 30 guests by door count. We credited the recorder in the invitation and on page 18. Here is the recap. We did not track clicks. Did one question stand out? Would you lend the recorder for another pilot clinic?" The talk went live and Maker received a direct link separately.
- **Day 14:** Both teams tried the question. Whether either won a pilot is unknown.
- **Day 30:** Repeat the paired question. Recruit reviewers before launching. Ask the library calendar first. Next brief: compare what two buyers said after a trial.

## Rehearse the move

From the kit root run `python3 skills/founder-meetup/scripts/meetup.py run-show examples/lakeport`. Try `delay examples/lakeport --minutes 15` instead of run-show. The talk would start late and pack-up would run ten minutes over. Cut 15 minutes from the open mic to keep the talk and conversations intact.

Try `change examples/lakeport --venue Hall --date 2027-03-26 --dry-run`. Use a private copy for real edits. Then run check on that copy to see which lines need work.
