# Decide whether to offer a partnership

Start from what guests do. Look for a company that serves them here: a local product launch, a hiring team, a recent workshop buyer or a program with an open application window. Log the source and date in the [tracker](partner-tracker.csv).

## Qualify before pricing

Reject a deal that needs private guest data, control of judging, a hidden sales slot or rights already promised. Check eligibility, local availability and the buying deadline. A question mark calls for one check.

| Prospect ID | Guest need and fit | Why now | Prior spend signal | Budget owner and path | Can approve in time? | Useful without buying? |
|---|---|---|---|---|---|---|
| | | | | | | |
| | | | | | | |

Mark 0 for a mismatch, 1 for indirect evidence, 2 for direct evidence, ? for missing. Trial priority: double fit, timing and guest benefit. Compare only complete rows. A score sets call order. It cannot undo a rejection.

Ask what decision the buyer must make, what they tried, and what result would change that decision. Get a purchasing step, an owner and a date. A friendly reply alone covers no cost.

Decision: propose / check ___ by ___ / defer until ___ / decline because ___.

[Offer sponsorship](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=partner&utm_source=github-kit#event-help) or [a venue](https://unicornembassy.com/en/insights/how-to-run-founder-meetup?need=venue&utm_source=github-kit#event-help) to Unicorn Embassy.

## Build two deliverable options

Buyer decision ___  guest action ___  takeaway even without a sale ___  proof the buyer accepts ___
For market entry, separate testing a problem from meeting buyers. A small opt-in review can test a problem. A crowd alone cannot show demand.

| Option | Guest activity | Slot and limit | Our work | Their staff, materials and payment | Proof and deadline | Exclusions |
|---|---|---|---|---|---|---|
| Small test | | | | | | |
| Expanded if ___ | | | | | | |

For a clinic, capacity = parallel desks × whole appointments per desk after reset time. Compare with sign-up limits and available staff. Promise the desks and minutes. Leave conversations, sales and introductions open.

## Price from costs

Save a private copy of this **fictional** input as price.json. One currency, whole minor units. Run `meetup floor price.json`.

```json
{"bills":[[12000,2000],[3000,0]],"work":5000,"reserve":1000,"blocked":0,"margin":3000,
 "cash":4000,"riskLimit":5000,"days":[["2027-03-01",10000,0],["2027-03-10",3000,22000]]}
```

Each bill is [cost, confirmed cost removed]. Credit only a bill you would have paid. Split shared costs once across partners. Add work through reporting, the cost of a backup and lost contribution from exclusive rights. This gives the floor (19000). Add a fixed margin for the ask (22000). Compare with the buyer's alternative. If too high, remove work and reprice.

Cash is separate. Enter every [date, payment due, cleared receipt] including paid labor. Same-day bills come first. Here the peak gap is 9000, over the limit. Move a deposit earlier, reduce exposure or stop. Run again with late receipts and no unconfirmed savings. Keep the calculation private. Transfer only agreed terms to the [deal sheet](deal.md).
