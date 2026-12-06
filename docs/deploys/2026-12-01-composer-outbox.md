# 1 Dec 2026: composers queue Outbox records; reconcile and action-key fixes

Why: with the Outbox live, SLOW and capture composers still wrote Zoya drafts, and each wake had to turn them into records. 28 drafts carried across 11 wakes (CTOA-03 finding 1).

What changed:
- docs/composer-seed.md: with MODE live, a composer queues each mail as an Outbox record with an "after_send" list of the AFTER SEND row writes. No draft, no Draft Activity. Drafts stay for shadow mode only.
- docs/zoya-wake-seed.md step 4: the unapplied log applies a record's after_send writes after re-reading the row. Blocked records requeue under the same key.
- routines/zoya-day.md: OUTBOX section now settles legacy drafts only; Bash added to COMPOSER TOOLS for outbox.py create.
- outbox/outbox.py: reconcile with result blocked or cancelled is final (it used to requeue blocked records with attempts left: Vobiz, 30 Nov). A blocked record that never reached a provider frees its action key, so no more ":r2" keys. 4 new tests, 23 pass.

Deploy: repo files only. Wake and composer chats read them from the branch tip at start; no trigger prompt changed.
