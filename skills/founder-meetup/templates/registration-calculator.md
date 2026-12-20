# Can we promise another seat?

Use the [snapshot log](registrations.csv). Replace earlier totals from the same source. Check for overlap across platforms, include companion seats and reconcile all active offers before opening another channel.

```sh
meetup registrations --target 40 --capacity 40 --current 67 --confirmed 40 --rates 40,50,60
```

Practice: 67 active applications, 40 confirmed, 27 waiting. At 60% of confirmed guests, expect about 24. Reaching 40 at that rate would require 67 confirmed places. This room cannot offer them. A better turnout is possible, never guaranteed.

- Capacity is guest seats after crew. Free to offer = capacity minus confirmations, unused reserves (--held) and unexpired offers (--offers). No double counting. One owner releases unused reserves across platforms.
- Current includes confirmed, offered, pending and waiting. By default all remaining applications are waiting. Set --waitlisted if some are pending. Omit --confirmed for unknown. Zero means nobody can enter yet.
- Use --replacements 3 to model three cancellations followed by three acceptances. Confirmations stay flat. Track offer expiry and stop at capacity.
- Choose rates from comparable confirmed groups or label them assumptions. In Excel enter current capacity and confirmed places on Today. Registrations keeps separate historical snapshots.
- Measuring turnout is optional. To calculate a rate, count arrivals from the confirmed group only and use the same cutoff. Keep walk-ins separate.
