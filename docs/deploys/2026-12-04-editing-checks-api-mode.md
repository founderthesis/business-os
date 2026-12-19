# Deploy: editing checks on the API (4 Dec 2026)

Change: routines/editing-checks.txt makes every Notion call and every mail from Zoya's inbox through tools/bos.py, never the Notion or MCP Emails connectors. Calendar, Drive and Docs stay on connectors. The transcript handoff uses the new `bos.py notion files` op (decision 733, Akshay, 4 Dec: "go - move editing asks to the API").

Review: Cleanup (session_019pwcV4ARgsTKdtt3j5SMD9) cleared 5e1c21f. Its nit, naming `notion body` and `notion append`, is applied in ff82df3. Still open from the review, and older than this change: the Calendar section has literal email addresses, which go into a separate cleanup.

Targets: trig_01AU4fQevmq39TDZX6LvC4cq, trig_01SXrnWJb2iz5Q3zts34VZu4, trig_0177CBiFc4zP8SGCaVip97Gc.

## Deploy results (Episode editor, 2026-12-04)
- trig_01AU4fQevmq39TDZX6LvC4cq: EQUAL, updated 2026-12-04T09:20:24Z, 11,373 bytes, sha256 d495aa675445d49872b8a9724e478309611ebf4d551d5adc4ac8488061b63a10
- trig_01SXrnWJb2iz5Q3zts34VZu4: EQUAL, updated 2026-12-04T09:20:24Z, 11,373 bytes, same sha256
- trig_0177CBiFc4zP8SGCaVip97Gc: EQUAL, updated 2026-12-04T09:20:25Z, 11,373 bytes, same sha256

Each update_trigger result's prompt was byte-compared with the file. The editor ran a smoke test of bos.py from the routine's container: the query returned rows and the files op is there.
