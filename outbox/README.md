# Zoya outbox

A git-backed queue that separates composing (Zoya wake chats) from sending (the Zoya sender). Design: Notion 42619a301a7f814c9f08e96a819695c6, with Codex's OUTBOX-20261128 changes. Code: outbox.py. Fault tests: `python3 -W ignore outbox/tests/test_outbox.py`.

- Branches: `zoya-outbox` (live) and `zoya-outbox-dry` (dry). A record's `mode` must match its branch, so a dry record can never be sent live.
- Ownership: compare-and-swap on the remote tip, non-force push. A rejected push reloads and re-checks before anything else.
- States:
  - queued > claimed > accepted, unknown, failed_retryable (back to queued, at most 2 attempts, then blocked), blocked, expired or cancelled
  - withdraw_requested on a claimed record stops the send at the pre-send check
  - unknown and stale outcomes need `reconcile`
- Two receipts: delivery (status) and Notion application (application.state pending > applied). `unapplied` lists sent work the wake chat has not yet logged. Caps count accepted, unknown and in-flight sends from `ledger`.
- Privacy: every write is scanned. No email addresses, phone numbers, handles or WhatsApp links are ever committed (CLAUDE.md). Recipients are People refs. Contact details and Akshay's number are filled at send time.

## Rollout
1. Done 28 Nov: offline build and 14 fault tests.
2. Shadow dry run, from Sun 29 Nov: wake chats keep sending as now, and also write a dry record for every mail or WhatsApp they send to `zoya-outbox-dry`. A dry sender pass claims each record and runs every pre-send check, without a provider call. Compare what it would have done with what was actually sent.
3. Cutover, after one clean dry day and Akshay's go:
   - Stop and reconcile the current sender, the wake chat.
   - Switch wake chats to compose-only.
   - Start the live sender via the launcher, 12 minutes after each wake.
   - Urgent links (a call within 60 minutes) are claimed and sent by the wake chat through the same `claim`, `check` and `outcome` calls. There is never a second path.
   - Check the first naturally due messages against provider receipts and row effects.
4. Rollback: disable the sender, reconcile unknown and claimed records, and give wake chats back their direct sends. Keep queued and sent-unapplied work.
