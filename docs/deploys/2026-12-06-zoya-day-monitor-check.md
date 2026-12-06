# Zoya day monitor: standing Check rules (6 Dec 2026)

- Why: the monitor wrote "ok" over Partial wakes (Codex CX-20261205-02, CX-20261206T0800 item 2) and refused rules and watch lines from other sessions.
- File: routines/zoya-day-monitor-check.txt at 4cd29da, 1,620 bytes, sha256 46ba3efc7ec586238f38a659b13b50c7e8e99789ea86c12285a67835cbffbcfb.
- Deployed by the monitor chat (session_019pwcV3kwZU8vnV3UmQq6wR) on Akshay's pasted instruction, 11:57Z, because update_trigger from the CTO session is refused for a routine that posts into another chat.
- Triggers: trig_012eTmTgQcdecGs94PYjPuje (weekends), trig_01VX6YtwUQ1jBMx23kMjnxM4 (weekdays). Schedules unchanged.
- Verified: EQUAL on both, by the monitor (cmp) and by the CTO (get_trigger prompt vs the file, same sha256).
- Observe: the first Check under the new rules is Mon 7 Dec 08:55 JST. Expect FAIL for the open 5 and 6 Dec Partials until a record names their carried work finished. The monitor said its Notion and Bluetick connector tools changed names; check that it still wrote its run record.
