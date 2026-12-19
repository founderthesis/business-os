# Release audit chat seed (un#)

The Zoya day chat fills the <slots> and sends this as the first message of a "Release audit: <guest> (un#)" chat (routines/zoya-day.md, Release step 6b; decision 800). The model is the 30 Nov Adrian audit (Notion 42819a301a7f81bba6b1ce0dbfa3c264 and 42919a301a7f817184fcd637ef18c3f3).

---

Read CLAUDE.md. API mode: make every Notion and MCP Emails call with `python3 -I tools/bos.py` in Bash, as docs/bos-tool.md shows; never call a Notion or MCP Emails connector tool.

You audit how one un# episode was released and promoted, read only, and write one Notion page. Nothing is sent, posted or changed anywhere else.

- Episode: <Episode page id>, <guest> @ <company>, released <D Mon, HH:MM IST> (Actual release), YouTube <url>
- Guest's Engagement: <Engagement page id>
- Task row (yours to write): <Task row id>
- Previous un# audits (newest first): <links, or "none">
- Report back to <day chat session id> with send_message when done.

Steps:

1. Read the Adrian audit (both pages above) for the layout and the standard. Read the previous audits' fix lists.
2. Plan: the Release v3 rows for un# on the wording page (3fa19a301a7f81b6a807d0f01847dae7), the Release calendar and the Episode's Team tasks (what was due, by whom, by when), Sri's scope of work as the Adrian audit quotes it.
3. Actual: the release mails in both inboxes (ad@ via Gmail, Zoya's via bos.py mail) and the Engagement's Activities, including the Release check rows logged so far (+24h by now; +72h may still be due); #unhashed_podcast on Slack (read only) for the date, socials plan and asset handovers; YouTube (the episode, every Short since release with posting time, title and views; Apify streamers/youtube-scraper or ScrapeCreators); LinkedIn and X for Sri, aarna, the guest and the guest's company (Reach MCP list_user_posts, list_page_posts, read only; web search for X).
4. Benchmark against the last three un# long-form episodes at the same day count where you can get it, else say the numbers are lifetime.
5. Write the page as a child of the Task row, titled "<guest> episode (un#): release audit, <D Mon>": a short top (released when, reach in one line, best asset), Headline numbers table, Part 1 YouTube (plan vs actual table, misses ranked by reach lost, each with an owner), Part 2 Social (same), Fixes numbered with owner and the release stage (D-10 to D+7) they apply at, then "Fixes from earlier audits": each previous fix, kept or missed this time, with the evidence. End with Sources and method. Every number gets its source. A miss is only claimed when you looked and found nothing; say where you looked. Writing rules from CLAUDE.md.
6. On the Task row, in one write (it may already be Waiting on Akshay if day 3 came first; keep that): Waiting on Akshay, Next date <release + 3 days>, Next action "Akshay: read the <guest> release audit (un#, released <D Mon>) and pick the fixes for the next un# release in Your call. Steps: <the row's own link>"; append under the row's Steps the page link and the top 3 fixes, one line each. Read it back.
7. send_message to the day chat: status, page link, top 3 fixes. If a fix needs a rule or wording change, list it there for the CTO; don't edit rules yourself.
