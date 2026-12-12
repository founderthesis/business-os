# Outbox live, 29 Nov 00:40 JST (decision 697)

- Akshay added the Notion connector to "Zoya sender (outbox)" (trig_015WTkbkqudSUk3YKPRn7RAG). Saving in the UI had reverted its stored prompt to an older dry-only text.
- Stored prompt now lives in routines/zoya-sender-trigger.txt (1,715 bytes, sha256 66405cd3825ab1b8...). Redeployed with update_trigger; the prompt in its own result compared to the file: EQUAL.
- docs/outbox-status.txt set to MODE: live. Wake chats now compose and queue; the sender sends.
- Test record test-live-20261129 queued on zoya-outbox (a one-line WhatsApp to the Zoya group) and the sender fired by hand.
- Go-live check trig_01BsQ4FDdsgU1v1mbGHps5J6 disabled (done early); check of the first live wake and sender at 09:05 JST (trig_01FqsduxcMs1t49jUTWYQSaK).
- Added the same session: scheduled messages with "expect" (exact field compare in outbox.py) and an 8-day horizon; Akshay-voice mail from ad@ via Gmail on his ok (decision 700).
- 00:38 JST test: sent, accepted (Zoya group). Findings fixed: outbox.py now keeps the queue in .git/outbox-wt (it had switched the caller's checkout); the sender reads the saved Rules for Zoya file in full for links and recipients; its report is its final line, not a message to the CTO (the classifier refused that and it pushed to Akshay's phone). Prompt redeployed, EQUAL.
