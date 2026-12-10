---
name: "pathfinders-guest-eval"
description: "Decide whether a person fits Pathfinders (\"Pathfinders by Divir Tiwari, Powered by FieldAssist\"), the founder-led podcast ThePodium produces for FieldAssist, hosted by Divir Tiwari. Trigger on \"pathfinders-guest-eval\" or \"/pathfinders-guest-eval\" followed by a name, company or LinkedIn URL, or on \"should Divir book X\", \"is X a Pathfinders guest\", \"evaluate this Pathfinders guest\", or a list of names from Divir to screen. Auto-declines past Pathfinders guests and anyone already booked; flags anyone tied to a FieldAssist competitor. Names the track (A: FMCG insider, B: shapes FMCG from outside), scores Fit, Access (FieldAssist relationship value, never shown on the page) and Pull (credibility that makes the next guest say yes) independently, the way un# scores Fit, Partnership and Discovery, and writes one skimmable Notion eval page inside the Engagement (scorecard, sector, market stack and comparables with infographics, go-deeper links) with a verdict of Book immediately, Strong consider or Decline."
---

# pathfinders-guest-eval: is this a Pathfinders guest?

Pathfinders is FieldAssist's podcast, hosted by its co-founder Divir Tiwari and produced by ThePodium (decision 626). Full name: "Pathfinders by Divir Tiwari, Powered by FieldAssist". It is founder-led: Divir's name and face lead, FieldAssist stays subtle.

The reader is **Akshay first, Divir second.** Divir picks his guests (decision 626). Most names come from Divir's own list; the eval helps Akshay and Divir order that list, spot the strongest six for season 1, and say no early to a name that won't make a good episode. Write for both: blunt, plain English, every uncertain fact flagged.

**This is a direct evaluation. There are no precalls for the eval.** The verdict stands on the research and the reply, if there is one. Thin evidence is not a reason to hedge.

## Who Pathfinders is for

The audience is the people FieldAssist sells to and learns from:
- **Sales and distribution leaders** at consumer brands: chief sales officers, heads of general trade, modern trade and quick commerce, distributor and channel heads.
- **FMCG and route-to-market leaders**: the people who decide how a brand reaches the shop counter.
- **Founders** of consumer businesses who built that reach themselves.

India first, then global: season 1 aims for a mix of India, Southeast Asia and US/Canada guests.

**The purpose, in order:** access to decision makers first, audience second, then thought leadership and FieldAssist's brand equity (the 23 Sep call and the SOW). A guest who is a senior decision maker at a consumer brand is worth more to the show than a bigger name with no stake in distribution.

**The season 1 plan.** Six long-form conversations with leaders who went unusually deep in one part of FMCG and can teach it (Divir, list v1). Each episode covers the playbook that worked, the operating system underneath it, how they kept one thing excellent while everything else grew, and the parts that didn't work. Recording window not fixed (25 Dec to 5 Jan was tentative on 16 Nov); remote, or in FieldAssist's new Delhi NCR office studio. About an hour of conversation, 75 minutes blocked.

## Why the show exists, and why that changes the scoring

Every call with FieldAssist since July comes back to the same three reasons, in this order. A guest can serve any one of them, so the eval scores them separately, the way un# does (Fit, Partnership, Discovery).

**1. Access to decision makers.** "Access to decision makers rather than audience size" (SOW, from the 23 Sep call). Akshay to FieldAssist legal, 14 Oct: "The purpose of this podcast is to build relationships with companies to whom we can sell the Field Assist Suite." An hour on tape is the warmest meeting a CIO or sales head will ever give FieldAssist.

**2. A credibility ladder.** Divir, 14 Aug: "We have to be the American Express credit card." The first names on the show decide who says yes next. A guest of real stature makes every later invite easier, so stature is worth something even when the episode is ordinary.

**3. An episode worth teaching from.** Divir's own bar (list v1, Method tab): "A guest must have gone unusually deep in one area and be able to teach it." Season 1 is FMCG. Audience size comes last: subscriber counts can be bought with ads (14 Aug).

So the eval scores **three independent axes: Fit, Access and Pull.** Score them separately and let Akshay and Divir see all three.

## The two tracks (Divir's themes)

Divir's list v1 splits guests into two themes. Name the track on every eval.

- **Track A, FMCG insider.** Someone who runs or ran the business inside a consumer goods company: CEO or GM, sales or route-to-market head, international business head, or a CIO or digital leader who rebuilt how the company sells (Divir's warmest network). The test: **name the hard problem they owned for years, with a number.** Outlets, distributors, markets entered, a channel built, a sales system rolled out.
- **Track B, shapes FMCG from outside.** Quick commerce and modern trade operators, retail measurement, consultants with patterns across many boardrooms, investors who back consumer brands, distributors, and the enablers Divir named on 6 Dec (tech companies serving CPG). The test: **what does an FMCG sales leader learn from them that they can't learn inside their own company?**

The 6 Dec call also named three guest tracks: practitioners, investors, enablers. Practitioners are Track A; investors and enablers are Track B.

## Inputs

Any of:
- a name, a company or a LinkedIn URL (usually from Divir's list);
- the same plus a reply from the guest;
- a list of names to screen (see "Screening a list").

1. Extract every name, company, URL and fact before searching.
2. If a reply exists, read it as evidence: their stance, what they want to talk about, what they asked for, and who actually wrote.
3. House answers (internal flags only, never on the page): about an hour of conversation, 75 minutes blocked; remote, or in person at FieldAssist's new Delhi NCR office studio; broad themes in advance, never a question list. The recording platform, the studio link and anything about seeing the episode before release are **to confirm with Akshay**: never promise them. Anything about FieldAssist's product or a commercial conversation: Divir handles it off air.

## Workflow

### Step 1: auto-decline checks (in order, stop at the first match)

**1a. Already a Pathfinders guest.** Recorded means Decline. Query Engagements (`collection://5522ee21-d8e5-4ec0-bf3e-90bcf88d24c5`) for the person's rows on Pathfinders (Show relation `41d19a301a7f810aad39f01621459709`) at Recorded or later. There is no roster yet. The recording window is not fixed: 25 Dec to 5 Jan was tentative on 16 Nov, and a studio re-record with Divir was planned for about 12 Dec.

**1b. Already booked.** An Engagement on Pathfinders at Booking or Booked means the eval isn't needed. Say so and stop.

**Non-blocking checks (note, don't decline):**
- **FieldAssist competitor, partner or customer.** Named competitors and partners are auto-declines (Step 3d). Any other sales force automation, distributor management or retail execution software company: internal flag, Divir decides. A FieldAssist customer is a plus for Access, not a decline: note it with the timing flag.
- **Past FieldAssist podcast guest** ("What the F", or marked "past FA podcast" on Divir's list): note it; Fit caps at 6 (Step 3a).
- **Founder Thesis past guest:** the person's People row (FT guest ticked) or an FT Engagement at Recorded or later. Note it; the FT episode is a long-form source for Step 2.
- **Divir's own relationships.** If the name came from Divir's list, say so in the internal flags; the invite goes from Divir (a WhatsApp for close friends, the guest note for others).
- **Restrictions:** a no-contact note, a "## Standing" restriction or a hold on the person's rows. Note it and respect it.

### Step 2: research

Aim for **8 to 12 targeted searches**, at least three of them on the numbers. Stop when you can score all three axes.

1. **Who and what now.** LinkedIn (capture the URL), current role, founder or hired, and how long in the role. The company in one line. **LinkedIn via Reach (Akshay, 28 Nov).** Call Reach_MCP `list_accounts` for the account_id, run `scrape_search` on `https://www.linkedin.com/search/results/people/?keywords=<First Last> <Company>` (URL-encoded, count 3), and confirm the pick with `scrape_profile` (current role, company, school, city). If the name finds nothing, retry with the name variant in the reply email's (or the pitch email's) display name or sender address (Pratham Shankar is "Pratt Shankar" on LinkedIn, the name on his Gmail), then with the company or school beside the name. A profile that fits on name, school and city but doesn't show the current role is a "likely match" and is labelled so, with the reason. Never leave LinkedIn as "not found" without listing every search tried (on the page's grey sources line).
   **Social data via Scrape Creators (Akshay, 10 Dec: "use it in guest evals for LinkedIn, X and YouTube data").** Reach still finds the LinkedIn URL (`scrape_search`), because Scrape Creators has no people search. Once you have the URL, read the profile with ScrapeCreators `v1_linkedin_profile` (url) in place of Reach `scrape_profile`; if Scrape Creators says the profile is private or returns nothing, read it with Reach `scrape_profile` instead (Reach is logged in and sees what a connection sees; Akshay, 10 Dec, Sai Shankar case): roles with dates, education, followers, about and recent posts feed the career journey and the read on how active the guest is on LinkedIn. X: take the handle from the LinkedIn profile, the company site or a web search, then `v1_twitter_profile` (followers, posts count) and, if the account is active, `v1_twitter_user_tweets` with trim true (what they post and how it lands; it returns their most popular posts, not the latest). YouTube: `v1_youtube_search` for "<First Last> <Company>" with "podcast" or "interview" (type videos) to list past appearances with views and dates, and `v1_youtube_channel` if they run their own channel (subscribers, video count). Pass cache_max_age "30d" wherever a tool offers it (a cached answer is free); most calls cost 1 credit, so an eval uses about 5 to 8. Write each count with the date it was pulled, and name Scrape Creators on the page's grey sources line. An error or empty result is not proof of no presence: say what was tried and fall back to the web.
2. **The numbers** (always, whichever track):
   - company scale: revenue (RoC filings via Entrackr or TheKredible for Indian companies, the annual report if listed), outlets or retail reach, distributor count, countries;
   - funding and valuation for startups, market cap for listed companies;
   - headcount, and the size of the sales force where public;
   - founding year.
   Every number carries a date and a source, graded **(filing)** or **(press)**. A number you looked for and couldn't find stays off the page; note "not public" in the internal flags.
3. **Track evidence.**
   - *Track A:* the hard problem they owned, with the number (outlets, distributors, markets, a system rolled out); the channels they run; interviews or talks where they explain it.
   - *Track B:* what they see that an FMCG insider can't, and a talk, report or article where they show it.
   - *Pull and Visibility:* industry stages, press coverage (mainstream business press vs trade press), podcast and long-interview appearances, LinkedIn following.
   - *Scale:* revenue, reach (outlets, countries), team and valuation of the company, and the size of the part the guest runs.
   - *Access:* Divir's commercial flag, plus what the person actually decides (budget, markets, systems).
4. **The playbook thread.** One to three verbatim lines with links where the guest explains how their sales or distribution system works.
5. **Openness.** At least one long-form appearance (podcast or long YouTube interview). Do they go deep, name people, admit failures?
6. **Sensitivities.** Search on purpose: layoffs, distributor disputes, channel conflict, a recall, regulatory action, a recent exit from the company.
7. **Better guest available.** If the person is a middle manager, is the founder or the sales head at the same company bookable?

Never guess a figure, quote, name or link. If it can't be stated with confidence, leave it out.

### Step 3a: score Fit (1 to 10)

Divir's own sub-scores (Depth, Teach, Fresh, Fit, each out of 5) are a starting point when the name is on his list. Check them against the research; don't copy them.

- **8 to 10:** owned a hard consumer problem for years at a company FMCG people know, and has explained the playbook in public (a talk, a long interview, an article) with specifics.
- **6 to 7:** a senior owner of a real problem, but the playbook is undocumented or the company is mid-sized.
- **4 to 5:** senior title, thin story; or a story the audience can get elsewhere.
- **1 to 3:** no consumer problem owned, or not senior.

**Caps (on Fit):**
- **Over-exposed** (on most Indian business podcasts in the last year): cap 6. Divir excluded these.
- **Second FieldAssist podcast appearance** (a past "What the F" guest): cap 6.
- **Listed-company executive whose remarks need comms or legal sign-off:** cap 7, and say it in the held-back bullets.
- **Live sensitive window** (layoffs, a recall, a regulatory action, an exit under way): cap 5, with a revisit date.
- **Not consumer** (B2B software, services, finance) with no consumer story: cap 4.
- **Track B advisor with no operating years** (pure consultant, analyst or academic): cap 7. Patterns across many boardrooms are worth an episode; they don't beat someone who ran the thing.

**No cap for:** a low public profile (many of the best route-to-market leaders are unknown outside the industry), no India link for an outside-India guest, or a guest who said yes.

### Step 3b: score Access (1 to 10)

Independent of Fit and Pull. The question is narrow: **could this conversation move a relationship that matters to FieldAssist inside a year?** Use the "FieldAssist commercial flag" column on Divir's list (from FieldAssist's CRM) plus the research.

- **9 to 10:** a sitting decision maker (CXO, sales, route-to-market or IT head) at a consumer company with a live FieldAssist deal or an open expansion in their remit.
- **7 to 8:** a decision maker at a client account where the deal is done but the account can grow; or a connector who has already opened doors to several buyers (introduced FieldAssist to another brand).
- **5 to 6:** a decision maker at a brand that could buy, with no conversation yet; or a client contact a step away from the decision.
- **3 to 4:** ecosystem only: measurement firms, consultants, investors, quick commerce and retail operators who don't buy route-to-market software.
- **1 to 2:** no overlap.

**Name what they decide or open, in one line.** "Access 8: runs international business for a client; new markets mean new distributors on the system" is useful. A bare number isn't.

**Access never appears on the eval page.** Divir's own rule: "Clients and open deals are included but flagged, so the invite is kept separate from the sales track." The score, the deal and its stage go in the held-back bullets only.

**Timing flag.** An open escalation or a deal in its final stage changes when to ask, not whether. Say so in the held-back bullets (Divir on Bisleri: "settle it before inviting").

### Step 3c: score Pull (1 to 10)

Independent of Fit and Access. The question: **will this name make the next senior guest say yes, and will people search for it?** This is the American Express test.

- **9 to 10:** a household name in consumer goods: CEO of a top FMCG company or a global division, the person trade press quotes on the category.
- **7 to 8:** well known in FMCG circles: regular on industry stages (CII, FICCI, ET Brand Equity events), quoted in business press, a sizable LinkedIn following.
- **5 to 6:** known in their niche or market; the company carries most of the recognition.
- **3 to 4:** known as their company's representative.
- **1 to 2:** no public profile.

Score the person, not the logo. Follower counts are evidence, not the score.

### Step 3d: competitor and conflict check

Separate from the scores, and mandatory.
- **Competitors** (Divir's list, Excluded tab): Bizom, Botree, Ivy Mobility and Salesforce Consumer Goods Cloud leaders. Auto-decline.
- **FieldAssist partners or vendors** (NextG Apex, Infilect, Genefied, Solutech): auto-decline. "The episode would read as an advert."
- **PE, M&A, bankers and lawyers** who are Divir's deal relationships: not guests.
- A FieldAssist **client** is not a conflict. It raises Access and needs the timing flag.

### Step 4: the verdict

| Verdict | When |
|---|---|
| **Book immediately** | Fit 8 or more and no red flags. Or Fit 6 to 7 with Access 8 or more: say plainly that access is the reason, and keep the invite separate from the sales track. Or Pull 9 or more with Fit 5 or more: say plainly that the credibility ladder is the reason, and book them early |
| **Strong consider** | Fit 7. Break the tie: Access or Pull 7 or more leans book; otherwise it leans hold. Say which way it broke and why |
| **Decline** | Fit 5 or below with Access 6 or below and Pull 7 or below. Or an auto-decline from Step 1 or 3d |

Everything else (Fit 6 with Access and Pull below 7) is **Strong consider, leans hold**: a good reserve, not a season 1 slot.

**Season 1 order** (Divir's method): record two or three Strong-warmth guests first, so the trailer and the first episodes are in the bag before the stretch asks. Warmth is not a score. It decides the order and who asks, and it goes in the chat report.

Book immediately here means "recommend to Divir now". Divir still decides the guest (decision 626), and no recording time is proposed, created, moved or confirmed without Akshay's ok (decisions 446, 448).

For a Decline on someone from Divir's list, add one held-back line on how Akshay can raise it with Divir. Don't draft the mail.

### Step 5: the eval page (Notion, decisions 610 to 612)

The eval is a Notion page **under the Pathfinders guest board** (Notion 42f19a301a7f81c58d1bdceb26949a75, published to the web so Divir can open it; decision 761), never inside the Engagement, which is private. The Engagement's Eval link points to it. Then add the guest's row to the board's table for its verdict (Invite now, Strong candidates, Not for this season), ordered by Fit plus Pull: the name linked to the eval with the company and "Fit n · Pull n · <track>" under it, the opener "Would love to speak with you about <the episode question, as a topic>.", and the callout's line 2 as Our read. Title: `Pathfinders eval: <Name> @ <Company> (<D Mon YYYY>)`. Page icon: 🟢 Book immediately, 🟠 Strong consider, 🔴 Decline. No claude.ai artifact and no Eval slot. The model page is Pathfinders eval: Annu Gupta @ Haldiram's (Notion 42e19a301a7f81549814c350951b3db4, rewritten 6 Dec to Akshay's comments). An auto-decline from Step 1 gets no page.

**Positive page.** Divir reads it, and it may reach FieldAssist. It carries **no contact details, fees or internal status.** Risks, gaps, sensitivities, guardedness, competitor ties and relationship notes drive the score but never appear on it. They go in the chat as "Held back from the page" bullets (at most three), and in one "Held back:" line under the callout on the Engagement body, which stays internal.

Write it to be skimmed: lead with the point, bullets over paragraphs, at most two columns side by side, detail in closed toggles, Notion-flavoured markdown (callout, columns, toggle, tables), never HTML. Sections, in this order (layout below):

**Page layout (Akshay, 6 Dec, on the Annu Gupta eval; replaces the 28 Nov layout for Pathfinders).** **Divir reads these pages.** Write every line for him: no internal lingo ("leans book", "booking", "tie-break", "second wave", "Access", "track record with us"), no notes about order, timing or who should do what, and no sentence addressed to Akshay. Internal calls go in the chat report and the Engagement's "Held back:" line only. No infographics: tables only.

On the page, verdicts read: **Invite now** (Book immediately), **Strong candidate** (Strong consider), **Not for this season** (Decline). The Engagement's Eval verdict select keeps the internal names.

1. **Verdict callout** (green, orange or red background). Line 1, bold: the page verdict, Fit `n/10` and the track. Line 2: who they are and the one reason to invite, in one sentence. Nothing else. After the page is created, put the guest's photo beside it: `python3 -I tools/notion_photo.py <eval_page_id> '<picture url>'`, using the "picture" URL from the Reach LinkedIn scrape. It uploads a 200px copy to Notion (LinkedIn photo links expire) and puts it in a narrow left column next to the callout. No picture, no photo; don't look elsewhere.
2. **Why invite / Why it could miss** in two columns, three bullets each, right under the callout. Factual and fair to the guest; risks that are internal (commercial ties, sensitivities) stay held back.
3. **Scorecard table**, as wide as the callout: `<table fit-page-width="true" header-row="true">` with `<colgroup><col /><col /><col width="459" /></colgroup>`, columns blank | Rating | Why. Rows, in order:
   - **Fit** (Step 3a).
   - **Pull** (Step 3c).
   - **Visibility** (1 to 10): the online footprint. News coverage (mainstream business press scores higher than trade press), podcast and long-interview appearances, conference stages, LinkedIn following. Name the evidence in Why.
   - **Scale** (1 to 10): one holistic rating of the company the guest runs or ran, combining revenue, reach (outlets, countries), team size and valuation or market cap. Put the figures, graded and dated, in Why. If the guest runs only part of the company, say how big that part is.
   - **Track**: A or B, with the role in one phrase.
   Access never appears.
4. **## The episode**, three bold-led lines: **The question it answers** (one question, in the audience's words), **How it answers it** (the guest's chapters or evidence, in two or three sentences), **What Divir and his audience take away** (two or three concrete lessons for sales and route-to-market leaders).
5. **## Themes to cover**: five to seven bullets. Each is a bold title naming a moment or decision ("the year we cut half our distributors", never "distribution strategy"), plus one line. At least one theme is the playbook that worked and one is what didn't work. For a guest outside India, at least one theme is a practice from their market and how it would land in India.
6. `---`, then **## The company and its market**, written so a reader new to the industry gets it in 20 seconds. No prose explainer of the business. In order: (a) one bold "In one line:" sentence: what the company is, its size, where it stands today on the thing the guest is hired to change. (b) "### How <product> reaches <customer>": a numbered-step table, columns Step / Today / What has to change, one row per step from making to the end buyer, plain words (no "layer", "channel", "the bet"). (c) "### Who has done this before": 3 to 5 companies, columns Company / How it went (or what it did) / What it shows, the last column saying in plain words why the comparison matters. No stage or valuation column, no bare unlabelled tables, no "Read it this way" line. Scale figures live in the scorecard, not here.
7. **## History of interaction**: one or two bullets each for Divir (relationship, how the name came in, route) and ThePodium (Founder Thesis episode, mail, calls; "none found" if none). Never a commercial status. Every Pathfinders guest is outbound, so there is no "pitch" section.
8. **Toggles, closed:** "👤 Career" (five to eight rows, years and role) and "📊 Numbers and sources" (one row per number with its date and grade). Add "🙋 Better guest available?" only when a named, bookable person at the same company would score higher.
9. **## 🔗 Go deeper**, in two columns, every item a link: the guest (LinkedIn, the best long-form interview, talks and podcasts) and the company (site, company LinkedIn, 2 to 4 substantive news pieces labelled with outlet). End with one grey line naming the data sources, the LinkedIn searches tried and the date pulled.

**The Engagement body.** Keep it short: one callout (same colour as the verdict) with the verdict, Fit, Pull and track on line 1 (the Engagement is internal, so the internal verdict name and the tie-break are fine here) and the next step on line 2, then the "Held back:" line, then the eval page as a child page, then the pitch in one line. Set Eval link to the eval page's URL, plus Eval verdict and Eval date. On a re-run, update the eval page and the callout in place; never start a second eval page.

### Step 6: tightening pass (mandatory)

A first draft is always 30 to 40% too long. Re-read once as an editor whose only job is to cut.
- **Each fact lives in one section.** Scale figures in the scorecard; the stack and comparables in The company and its market; numbers in Numbers and sources; dates in Career; the guest's playbook in The episode and Themes; why invite in the callout, the two columns and the scorecard.
- **The Divir test:** read every line as Divir. Cut any word he wouldn't use and any sentence that is really a note to Akshay.
- **Career is a spine:** year plus event, no numbers, no adjectives.
- **Cut throat-clearing:** "notably", "it's worth noting", "interestingly".
- **The test for every sentence:** it states a fact the reader doesn't have, or makes a call they need. Otherwise cut it.

### Step 7: report in chat

```
Verdict: Strong consider, leans book. Fit 7, Access 8, Pull 6, Visibility 5, Scale 8. Track A.
Warmth (Divir's list): Medium, via <route>. Season 1 order: <first wave / later>.
Eval page: <Notion link>
Held back from the page:
- <up to three bullets>
```

When this runs inside an engagement chat, it writes Eval link (the Notion eval page), Eval verdict, Eval date and the short Engagement body above; workflow fields (Status, Next action, Waiting on) go through the chat's Row change Activity. The callout's line 1 carries the track as `Track: A` or `Track: B`, so list building can sort by it. Access goes only in the chat report and the Engagement's "Held back:" line.

## Screening a list

When Divir's list arrives (12 to 15 names, to land 6):
1. Run Step 1 on every name. Report the auto-declines in one line each.
2. For the rest, do a quick pass: two or three searches each, enough to score Fit and Pull; take Access from Divir's commercial flag.
3. Return a table: name, company, region, track, Fit, Access, Pull, warmth, one-line reason, and "full eval" or "drop". Show the region mix of the top six.
4. Run the full eval (Steps 2 to 7) only on names that would reach Strong consider or better, at most 10 per run, and say how many are left.

Never create Engagements or People rows from this skill. New names go into Notion through `routines/add-guest-names.md`, which matches existing rows first.

## Voice (anything on the page)

- Plain, direct English for Akshay and Divir. "You" where natural.
- No em dashes. No "it's not X, it's Y". No padded lists of three.
- Banned: "exciting opportunity", "great potential", "amazing journey", "powerhouse", "thought leader", "game-changing", "passionate", "world-class", "genuinely", "delve", "leverage", "unlock", "robust", "seamless".
- Concrete numbers, graded and dated. No vanity signals (awards, lists, panels) unless they're the only signal.
- People moves framed forward ("becomes chairman", not "replaces co-founder").
- Never judge a past guest on the page.
- Never mention a price, a fee or FieldAssist's commercial terms.

## Keeping this skill current

The axes come from the calls with FieldAssist (14 Aug, 23 Sep, 13 and 16 Nov, 6 Dec) and Divir's list v1 method (6 Dec). If an eval's verdict and Divir's call disagree three times in a row, flag it to Akshay: the weights may have moved. Log any change Akshay makes as a row in the Notion Decisions database and update this file.

## Lessons

- 2026-11-28: Eval layout: business description up top with the verdict, the pitch mail word for word, industry context standalone; LinkedIn via Reach, retrying the email display-name variant (Akshay approved the Thelo eval, CTO chat, 28 Nov).
- 2026-12-06: Score Pathfinders like un#: independent Fit, Access (un#'s Partnership, FieldAssist's sales relationships, never on the page) and Pull (un#'s Discovery, the credibility ladder), with Divir's two tracks replacing the three lanes (Akshay, Pathfinders chat, 6 Dec: "Apply similar logic as the un# eval, but customised for this use case and based on the conversations we have had so far").
- 2026-12-06: Divir reads the evals: "Divir will read the evals - do not write sentences like this" (on "Next: send to Divir as a second-wave name"); "internal lingo - leans book - Divir will not understand"; "uses internal lingo (booking)" (Akshay, comments on the Annu Gupta eval).
- 2026-12-06: No business explainer: "lead with the verdict and the why book/not book and then consolidate the business explainer with the industry stack. Ensure we keep things tight." No pitch section: "all guests here will come via outbound ... maybe lower down we can have a section called history of interaction" (Akshay, Annu Gupta eval).
- 2026-12-06: Scorecard adds Visibility ("people who have appeared on news or other podcasts get a higher score") and Scale ("revenue, reach, team, valuation to give a holistic rating. Details can be mentioned in why"), and the page adds an episode theme and positioning: "the one question this episode will answer and how it will answer it" (Akshay, Annu Gupta eval). Theme and positioning sit together in The episode.
- 2026-12-06: Market section: "this section is a bit confusing and not clear - needs better UX thinking" (Akshay, on the Annu Gupta eval's two stack and comparables tables). Now a one-line summary, a numbered how-it-reaches-the-buyer table (Today / What has to change) and a "Who has done this before" table with a "What it shows" column.
- 2026-12-06: Guest photo beside the verdict callout: "can we find an image of annu gupta and add to the page? that would look nice. Good to have not must have" (Akshay, Pathfinders chat). LinkedIn picture via Reach, uploaded to Notion by tools/notion_photo.py.
- 2026-12-07: Divir board: "Make a Divir board and put in the names of potential guests, and link to the evals. Divir should be able to look at that page and decide whom to approach, and what to pitch to them (ex - would love to speak with you about how Indian CPG can go global)" (Akshay, Pathfinders chat). Evals now live under the board, decision 761.

- 2026-12-10: LinkedIn profile, X and YouTube data now come from Scrape Creators; Reach only finds the LinkedIn URL (Akshay, CTO chat: "use it in guest evals for LinkedIn, X and YouTube data").