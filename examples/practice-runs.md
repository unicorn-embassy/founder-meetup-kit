# Two practice runs

Use Python 3.11 or later. Open a terminal in the kit folder. Leave room for two new folders next to it, called night and summit. Both events are made up.

Paste this shortcut once in the same terminal:

```sh
meetup() { python3 skills/founder-meetup/scripts/meetup.py "$@"; }
```

## 40 guests in ten days

Pick one thing guests should learn. Then check how many guests you can accept and whether six pitches will fit. Run one line at a time.

```sh
meetup new ../night --city Lakeport --tz UTC --kickoff 2027-03-09 --date 2027-03-19 --modules talks,pitches --start 18:00 --end 20:00
meetup status ../night
meetup registrations --target 40 --capacity 40 --venue-limit 55 --seating standing --current 80 --confirmed 80
meetup registrations --format dinner --target 40 --capacity 40 --current 80 --confirmed 40
meetup run-show ../night --pitch-mode contest --pitch-count 6 --judges 3
meetup delay ../night --minutes 15
```

- **Sign-ups.** The free meetup can take 80 registrations. Expect 40 guests and plan for 52. With 40 chairs, agree where 12 people can stand. Try adding 5 registrations: the forecast rises to 56 and exceeds the venue limit. For the dinner, 40 people get seats and 40 wait.
- **Contest.** Six pitches take 54 minutes. Allow five more for the rules and five for counting votes. Print 18 cards for three judges and six for a backup judge. If one judge steps aside, only two can score that team. Wait for a third score before giving the award. Without scoring, six pitches take 48 minutes.
- **Late start.** You have five minutes to spare. Start 15 minutes late and you need ten minutes back. Shorten the welcome or the talk by agreement. Leave time to hand over the microphone and pack up.

See how the [Lakeport team](lakeport/README.md) handled a change of venue and followed up.

## 600 guests in four months

Decide how much you can afford to lose before you pay a deposit. Then try the same two rooms with two different walking times.

```sh
meetup new ../summit --city Lakeport --tz UTC --route conference --remote --modules talks,partners --kickoff 2026-12-20 --date 2027-04-20
meetup status ../summit
meetup tracks examples/tracks.csv --capacity 600 --transfer 10
meetup tracks examples/tracks.csv --capacity 600 --transfer 16
```

The rooms fit 360 and 240 guests. The speakers have a 15-minute break to change rooms. A ten-minute walk works. A 16-minute walk makes both moves late. Change rooms or extend the break before printing the schedule.

Try your own times in a copy of the [room plan](tracks.csv). Then [check queues and staffing](../skills/founder-meetup/references/conference.md).

The last command in each run gives a warning and exits with code 1. That is the problem you were looking for.
