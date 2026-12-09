# Test F1 certificate checks

For the demo, use `BIO-123` to pass or `ABC-123` to trigger a correction.

1. Run `docker compose stop certification`.
2. Submit an organic product with `BIO-123` in Tasklist. Leave **View Pending
   Verification** open and confirm the listing stays unpublished.
3. Run `docker compose start certification`.
4. On the next scheduled retry, check that the notice disappears and exactly one
   listing is published. Camunda schedules a new 30-second wait after each outage.
