# 2026-12-01: Zoya sender recipient assertion

What: routines/zoya-sender.md step d gains RECIPIENT ASSERTION: To and Cc are always the resolved to_refs and cc_refs; the draft is read back and compared before the send; a To that is one of our own inboxes (unless named in to_refs) blocks the record; the Sent copy's To and Cc are read after the send.
Why: Mandar Dandekar Mail 6 (outbox mandar-mail6-patron-20261130, 30 Nov 17:52 JST) replied on our own Sent message and went To Zoya's inbox. Codex CX-20261201T0800 finding 2. Mail issues row 42819a301a7f810ba441eff91954aac8.
Deploy: the sender trigger (trig_015WTkbkqudSUk3YKPRn7RAG) reads routines/zoya-sender.md from the branch tip at each run, so this commit is live from the next :50 run. Stored trigger prompt unchanged.
Observed: not yet. Acceptance: the next sender final lines show no "recipient mismatch", or show one blocked where a mismatch existed.
Review: CTO only (prose rule inside an approved routine, no code change); Cleanup review requested at its next pass.
