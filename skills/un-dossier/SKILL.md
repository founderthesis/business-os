---
name: "un-dossier"
description: "Build the pre-interview prep pack for a guest going on un# (Unhashed), Sri Misra's onchain finance podcast. Trigger on \"un-dossier\" plus a guest name, LinkedIn URL, company or backgrounder. Research in one run (web, full video transcripts, the guest's own X and LinkedIn posts), then a dark host dossier published as an artifact with a markdown copy Sri can mark up, and a link-only guest prep note carrying a conversation outline. Ends by logging the Dossier link on the guest's Engagement in the Business OS (Notion)."
---

# un-dossier

## un# editorial direction (decision 688, Akshay for Sri, 27 Nov 2026). Read first: it overrides anything below.

un# is a show about onchain finance: traditional finance embracing new rails. aarnâ is moving in a regulated direction and un# supports that journey, so nothing Sri puts out on un# should make a regulator uncomfortable.

- **Words we never write** in anything published or read on air (titles, thumbnails, captions, posts, newsletters, show notes, trailers, intros, VO, dossier questions): "crypto", "DeFi", "Web3", "altcoin", "memecoin", "degen", "token launch". "DeFi" has a different vibe from where the show is going, so it goes too.
- **Words we use:** onchain finance, tokenization, real-world assets (RWAs), stablecoins, digital assets, onchain capital markets, programmable finance, settlement infrastructure. A named asset or protocol (Bitcoin, a stablecoin, a tokenized fund) can be named as a fact when the episode is about it.
- **The frame:** TradFi embracing onchain rails. Institutions, regulated products, market structure, compliance, capital formation. Not crypto insiders talking to crypto insiders.
- **Nothing a regulator would flinch at:** no price predictions or targets, no token promotion, no yield claims, nothing that reads as investment advice, no hype for unregistered products. A guest's market view is reported as theirs, never endorsed.
- **When a guest says "crypto" or "DeFi" on tape:** prefer bites and quotes that don't use the words; keep them only inside a verbatim quote whose point needs them; never carry them into a title, thumbnail, caption, overlay or summary line. Paraphrase in onchain terms.
- **Test before anything ships:** would a SEBI, RBI or MAS officer reading or hearing this be comfortable? If not, rewrite it.


Pre-interview prep for Sri Misra, host of un#. Two jobs, and the skill fails if it does either badly.

**Job one: find what Sri would otherwise find himself.** He said it directly on 27 May 2026, about the Goldfeder episode: "he has made some tweets which are very important ones and which is what I started with and there is no more reference in that Lord [Claude]... I just did my diligence of looking through the profiles. Secondly I knew about that other important thing which had happened, which was that their whole decision to freeze assets, we spent like 20 minutes discussing that. So don't relegate this to claude only." Those were the two best segments of that episode. Neither came from the brief.

**Job two: write questions he would actually ask.** A dossier full of sharp, clean, adversarial questions is a different host's dossier. Sri's questions look nothing like that, and the shape is documented below.

Read `claude/sri-interview-method-2026-09.md` in the project if it is available. It is the full evidence base from 44 transcripts. The rules below are the operative summary and are authoritative where they differ from anything else.

## Era warning

The transcript archive splits in two and the older half will mislead you.

The **older** episodes, from before the show was un#, had the guest read their own bio, ran a founder toast with a real drink in every episode, and opened on a bare definitional question. All of that is gone.

The current **un#** era opens "[Name], welcome to Unhashed", records the bio separately as a VO, has no toast at all, and opens on the present: breaking news, the guest's own recent statement, or a demystify-this ask. Generate for this era. Never put a toast prompt in a dossier.

## Inputs

Any of: guest name, LinkedIn URL, company or protocol name, a PR backgrounder, pre-call notes (often a Gemini-exported call between Akshay and the guest), a recording date.

Extract every name, URL, role, number and date before doing anything else. Pre-call notes are high value: they carry the guest's own current framing, which is usually broader than the web picture, plus confirmed logistics and candid admissions.

## Outputs

> **un# dossiers are artifacts (decision 773, Akshay, 10 Dec 2026: "un# dossiers to always be artefacts"; for un# this replaces decision 677's Notion pages).** Build the host dossier as the dark artifact described below, ship the markdown copy with it, and set Dossier link on the Engagement to the artifact URL. No Notion dossier page. The guest prep note is unchanged. Model: the Mike Cagney dossier (https://claude.ai/artifact/AqBp2YZBBYbKgBCfqFbcYr).


Two published pages and one markdown file. The two documents have different readers and different jobs, so they ship differently.

1. **The host dossier, published as a page** with the Artifact tool. Dark theme, aarna teal on charcoal, jump links. The primary artefact.
2. `/mnt/user-data/outputs/un-dossier-<lastname>.md`: the same content in plain text. **This ships every time, without being asked.** Sri marks it up, cuts themes, reorders them and adds his own questions before recording, and a published page gives him nowhere to do that.
3. **The guest prep note, published as a page.** The link is the whole delivery, because it gets pasted into an email or a DM to the guest. No markdown copy: a second file in a folder only creates a version that drifts out of sync with the page.

The markdown file delivers itself when written with Write or Edit. Do not call a separate present tool. Hand over the dossier link, then its markdown, then the guest note link, then log the dossier in Notion (last section below).

**The markdown is a real conversion, not a dump.** Page furniture (nav, jump links, styling hooks) becomes headings, bold labels and lists. The reading order stays identical, and nothing that exists on the page goes missing from the file.

Both pages are private on publish. Say so once: Sri and the guest cannot open their links until Akshay shares each page from its Share menu.

---

# Phase 1: research

Two parallel jobs. Never skip either.

## 1a. Web search, immediately

Run these first:

1. `"<Guest>" <Company>` for role and recent press
2. `"<Guest>" linkedin` for the profile if not supplied
3. `<Company> funding OR raise OR valuation` for current scale
4. `<Company> "2026"` for the recent quarter and recent moves
5. `<Guest> podcast OR interview` for existing long-form, and what he has already said elsewhere
6. `<Company> hack OR exploit OR freeze OR lawsuit OR controversy` for the incident sweep, and **date every hit**
7. A search on the guest's own public thesis or signature phrase
8. If recording is this week: a fresh sector-news search for something live the guest can react to

`web_fetch` two or three substantive pieces: the most recent long interview, the most recent thesis post, any live incident. Skip the company's own marketing pages.

## 1b. The social and long-form pass (no Grok, no stop)

Akshay, 10 Dec 2026: "kill the grok pass" (decision 774). Do this yourself in the same run; never stop to ask for outside research. It is long, so hand each source to a background agent and keep working on the web search while they run. Save every raw transcript and post file in the scratchpad so quotes can be checked.

1. **Video.** Every long-form appearance in the last 12 months: podcasts, TV, panels, AMAs. PR often sends the recent ones when asked for the guest's video setup; use them. Pull the full transcript of each with Scrape Creators (`youtube_video_transcript`; `youtube_search` to find them), Apify's YouTube transcript actors as the fallback. Never quote from AI transcript-summary sites.
2. **X.** The guest's own posts and quote posts for the last 90 days, and the company's. Scrape Creators `twitter_user_tweets` returns only the most popular ~100, so add `twitter_search_posts` with "from:<handle> <topic>" queries (Google-indexed, several pages), and an Apify tweet scraper with a date floor where credits allow. Say what coverage you got.
3. **LinkedIn.** The guest's posts with Reach `list_user_posts` (account 374, read only). Company pages with Scrape Creators `linkedin_company_posts`. Resolve the company page's address first (Reach `scrape_company` or a web search): the obvious vanity is often someone else's ("figure" is an accounting firm; Figure is "figuretechnologies").
4. **Pushback.** Replies and quote posts against the guest, and analysts who cover the company.

Mine the haul for the eight areas below, and check every quote against its raw file before it goes in, including what the guest was talking about at the time:

1. Recent posts that state a position, announce something, pick a fight or put a number in public, verbatim, dated, linked
2. What is actually working: the case FOR the company, in evidence
3. Live incidents in the last 6 months, dated, with older ones listed apart
4. Their own numbers, and any that changed between statements or stayed frozen when they should have moved
5. Sector numbers, current and sourced
6. Disagreements: who disputes them, and how
7. The unanswered question: what they were asked and did not answer cleanly, with the nearest thing to an answer
8. Recent long-form: what they said there that they have not said elsewhere

Rules: date-stamp everything, link everything, verbatim inside quote marks only, and distinguish the company's claims from independent facts. Write the coverage you got (and what you missed) into the dossier header.

---

# Phase 2: build

## Gate one: fact-check every premise before writing a single question

Sri builds questions on premises and gets corrected on tape roughly once per episode. Three of five transcripts in one sample contained at least one. "you build on polygon CDKs" met "No, actually we build on the Ethereum." That is a question wasted and a small credibility hit.

Before any theme is written:

- Every number gets a source and a date. If two sources disagree, say so in the dossier text rather than picking one
- Every claim about what the company does gets checked against a primary source, not a press summary
- Anything you cannot verify either gets left out or gets hedged inside the sentence ("reported at", "he has put it as high as")
- **A quote block contains verbatim text only.** If you are summarising, write it as prose. A paraphrase formatted as a quote is a fabrication, and it is worse here than usual because Sri will read it out
- **A figure nobody can source gets dropped, not hedged.** If the research pass reports that a number cannot be found, it does not go in the dossier in any form, and no theme is built on it. This has already happened once: a Pathy dossier built a whole theme on a "$12B annualized volume" post that does not appear to exist, while the company's own comms had been repeating $5B unchanged for six months. The unchanged number was the better question. When a claimed figure evaporates, look at what the surviving numbers actually say

## Sri's brief format (Sri, Arthur Hayes brief, 25 Nov 2026; supersedes "Dossier structure" below where they differ)

Sri rewrote the Arthur Hayes dossier into his own "Host and production brief" and shared it on Slack as the model. After that recording he said our dossier "read as a good research piece but not as talking points" and missed out-of-the-box topics (agentic commerce, how agents actually work). Sri likes the research and keeps it: his brief is built on our dossier, which is why it carries little research of its own (Akshay, 8 Dec: "overall he likes what we build, his feedback was only on questions. his version does not have much research because he got it from our version"). So the dossier keeps every research section below (background, angle, the dated timeline, the deeper briefs, sources) as the reference part, and adds his brief as the front part Sri runs the hour from. What changes is the questions: see "Provocative questions" below.

## Provocative questions (Sri, Arthur Hayes brief; Akshay, 8 Dec)

Our Arthur questions came from the evidence: a fact we found, then a question about it ("by your own bar, was that a pop?"). The guest answers those with a number or by correcting the premise. Sri's came from the guest's thesis, aimed at its weak point, so the guest has to defend something. Build every act's main question, and most follow-up angles, with one of these six moves. The research is the ammunition inside them, not the question itself.

1. **His own legacy turned back on him.** "You helped create the perpetual swap... you could also argue that the perp helped turn crypto into a giant leveraged casino. How do you reconcile those two things?"
2. **The contradiction inside his worldview.** "Bitcoin was born out of the failure of the traditional financial system and the bailouts of 2008. Yet... the biggest driver of Bitcoin's success is precisely those bailouts... Has Bitcoin become dependent on the very system it was designed to escape?" Also: what he says against what he builds ("You argue we're massively overinvesting in AI compute. How does that square with building a compute economy?").
3. **Falsifiability.** "the mechanisms change... But the ending is almost always the same... What would actually falsify your thesis?"
4. **Counterfactual or analogy.** "Had FTX survived long enough for that Anthropic investment to mature... would Silicon Valley be celebrating him...?" / "Electricity is fundamental to economic activity, yet businesses don't denominate their balance sheets in kilowatt-hours."
5. **The industry-sized question.** One act per brief asks whether the whole field has kept its promise: "If you strip away the wealth created by rising token prices, what do you think crypto has actually contributed to the world over the last fifteen years?" Mark it DO NOT SKIP. Under decision 688 write the same provocation in onchain terms ("Has onchain finance delivered on its promise, or is it the next trade?"); Sri can choose his own words on tape.
6. **Capture and value.** Who wins when the field succeeds: "Is that crypto winning, or traditional finance absorbing crypto?" / "who captures the economics... Why should it necessarily be the blockchain?"

The test for every main question: could the guest answer it with a talking point, a product line or a single number? Then rewrite it with one of the six moves. Questions that only check a fact go to the follow-up angles or the verify flags.

Hard on ideas, inventions and incentives; never an accusation of the person. "Did the perp help build a casino?" is fair. "Did you mislead investors?" is not. Keep his long spoken shape (preamble, his own read, a number, then the ask) for the main question; the follow-up angles can be short.

**Page 1, editorial direction.**
- A provocative title question as the episode's frame ("Has crypto failed?" was his; under decision 688 write it in onchain terms, e.g. "Is TradFi absorbing onchain finance?").
- A one-line subtitle thesis ("From the casino to programmable finance") and a short paragraph on why the question is live now.
- The objective in one line: a founder-to-founder conversation about incentives, financial infrastructure and where capital goes, "rather than another interview about price targets or a product tour".
- Run of show: 5 or 6 acts with minute ranges adding to 60 (00 to 08, 08 to 18, ...), each a short title.
- "In the chair": 2 or 3 lines of host craft for this guest (lead with a provocative premise, listen, press on the implication; treat follow-ups as options, not a checklist; protect the final act from a long detour).

**Each act, one page.** Act number, minutes, a title and a three-to-five-word tagline. Then:
- **Opening / Main question:** the line he actually says, written out in full: 40 to 70 words, one provocation, his spoken voice, the current hook in it. Keep the research out of it: the numbers, dates and sources that power it go in a one-line **Context** note directly under it (Sri's Arthur brief). A main question that carries several figures or runs past about 70 words is a research paragraph, not a talking point.
- **Named follow-up angles:** 3 to 5 short labelled blocks ("FOLLOW THE IDEA", "HIS OWN LEGACY", "INCENTIVE DESIGN", "VALUE ACCRUAL", "INSTITUTIONAL CAPTURE"), each one or two questions.
- **"DO NOT SKIP"** on the one question the act exists for, when there is one.
- **Host lens / Host note:** one or two lines on what to listen for, what to avoid, or how to use an example ("use the India example as an illustration, not a company pitch").
- **Verify flags inline:** any number or event that must be checked before it is said goes in the act, in one line ("confirm the valuation and dilution basis before quoting a number").
- **Read:** the guest's own essays, posts or papers that the act draws on, by title.

**What the recent tapes show (Adrian, Ryan Louvar, Pathy and Arthur, Sep to Nov 2026; Akshay asked for the review on 11 Dec).** These sit on top of the rules above:
- **One short question per act.** Every act carries one either/or or "how much of your book is X?" question under 20 words. These made the clips: "Now how much of this is institutional and how much of this is DGEN DeFi?" (Adrian, 31:42), "unbundling banking or rebuilding banking?" (Pathy, 24:07), "Is DeFi dead?" (Sidney Powell, 1:01).
- **Say against do, in the guest's own firm.** One short question per brief on whether they use it themselves: "As CIO of your own fund Maelstrom, would you use an agent to make decisions and actually deploy capital?" got Arthur's best line, "I don't think agents can create alpha"; asking Ryan for WisdomTree's own internal number got "17 billion... a twinkle in our eye".
- **Aim provocations at the field or the idea, not the guest's record.** Sri drops the personal ones even from his own brief (SBF, the perp legacy, FLOP incentives with Arthur; Resolv with Adrian). Industry-level ones survive ("has crypto failed", the kilowatt-hours analogy).
- **Write the market's common misread as Sri's crystallisation.** A premise the guest corrects is good tape when the error is the market's, not ours: "wrapped structure" (Ryan, 24:47), DAI as "algorithmic" (Adrian, 4:10), "crypto card company" (Pathy, 5:52) each led to the episode's best explainer. Fact-check that it really is a misread; never a wrong number.
- **Walk one named user or product through it.** "imagine a user who's just using the Robin Hood app" (Adrian, 18:48); "take a specific example... BlackRock's... Biddle fund" (Ryan, 29:16). Each act's follow-ups include one.
- **Give two or three opener options** (the news hook, the guest's own quote, a light curiosity question like "why is it called Stake House?"), not one template. The "explain your job in TradFi terms" opener went unused in both dossiers that had it.
- **His stock figures, refreshed every brief:** the tokenized-RWA total and its growth (he says "10 billion to... close to 40 billion over the last 18 20 months") and the 2030s projection range (he says "four, five trillion all the way to 28 trillion"). Put current, sourced numbers in a Context line.
- **Sri's thesis gets pushback, so write it as a claim the guest can reject, under 70 words.** Arthur on India: "Nothing, because the regulators determine when the access happens."
- **aarnâ and vaults are optional.** No on-air aarnâ mention in the four recent tapes, and no "Your point" vault box was used. Keep one hook, marked optional; drop per-theme "Your point" boxes.
- **Written openers stay short because he inflates them.** His 50 to 60 word written Arthur openers ran 107 to 177 words on air; recent spoken main questions run 95 to 180 words and sometimes 250 to 345. The long ones drew agreement or generic answers; the under-25-word ones drew the quotable lines.

**Sri's own thesis belongs in the brief.** He brings a point of view (tokenization makes assets programmable, agentic AI makes decisions programmable; Indian performing private credit that global capital can't reach). Build acts that let him put it to the guest and test it.

**One forward-looking, out-of-the-box act, always,** placed last and protected: where the guest's world goes next, beyond the obvious (agentic commerce and agentic finance, how agents actually transact, machine-native capital markets, who controls autonomous capital). This is what Sri said was missing.

**Reserve questions:** a page of 3 to 5 uncomfortable questions to use once the conversation has a rhythm (talking your book, financial extraction, the bear case on the guest's own thesis). Keep them regulator-safe under decision 688: hard on incentives, never a call on a price or a token.

**Pre-recording checks:** a short list of every fact, date, quote and number to reverify the morning of the recording, plus any technical distinction Sri should not blur (e.g. unlocks raise tradable supply but don't dilute ownership).

**Host card, last page:** ten questions to keep in front of him, one per line, each with a two-to-four-word label, ending on the horizon close (a number for market size, adoption or share, never a price), with the optional "biggest misconception" question under it

The theme spec, question grammar, crystallisation and press ladder below still apply inside each act: they are how the questions get written, not labels on the page. On the page, merge the crystallisation and the press ladder into one short **If he goes vague:** line per act, and never print the name of the move used ("Move: counterfactual"): Sri's brief carries no scaffolding. The long preamble-plus-number shape in "Sri's question grammar" is how he speaks live; the written main question stays short and the numbers sit in Context. Two to three acts should be big-idea questions about the field (Arthur: "Has crypto failed?", "Is that crypto winning, or traditional finance absorbing crypto?"), not only the guest's company mechanics. The intro VO still ships at the end.

## Dossier structure

**Header.** Guest, company, role, recording date, X handle.

**Background block, at the TOP.** Two prose paragraphs, moved here at Sri's explicit request in June 2026. Never bury it at the end.
- *Guest in brief*, 70 to 90 words: career arc, prior ventures, and the bet they made
- *The firm*, 70 to 90 words as its own paragraph: what it is, where it runs from, scale, backers, and what has moved recently

**Write this block plainer than the rest of the dossier.** It is orientation, and Sri reads it in about fifteen seconds. Short declarative sentences. Plain verbs.

- **No registration numbers, CNPJs, filing IDs or legal entity names** unless one of them is load-bearing for a theme. Comoros incorporation matters. "KAST Tech, Reg No. 16223" does not
- **No sourcing hedges inside the sentence.** "Live in 170 countries" beats "live across 170 countries by its current product pages". Put the uncertainty in the theme where it does work, or leave it out
- **Attribute company claims once, plainly.** "KAST says it has over a million users" does the job that "Company figures: over one million users, stated at the Series A and unchanged in comms since" does badly
- **No stacked appositives.** If a sentence has three commas doing the work of three clauses, split it

**The angle.** One paragraph. The single sharpest reason this conversation matters now, ideally a tension, ending on the most current hook.

**Pre-call callout**, only if a pre-call actually happened. A short highlighted block capturing the guest's own framing, which themes absorbed it, and confirmed logistics. This is the guest's own words, not comms-team intel.

**How to use this.** One line, then the numbered theme index as jump links.

**Themes, 5 to 7.** Spec below.

**The close.** One horizon question. Spec below.

**Note and links.** One caution if there is a real one. Compact links, no narration. The bio does not repeat here.

**Intro VO.** Final section.

## Theme spec

Each theme is self-contained and carries five parts, in this order.

**1. A specific title.** The guest's own phrase where there is a good one. "Reserve's honest secret" passes. "Tokenomics" fails. The test: could this title belong to any other guest in the category? If yes, rewrite it.

**2. Context, with the thing that powers it.** The post, stat, event or decision, with its date and an inline link. Mandatory. A theme with no grounding is the "no real context" failure Sri named.

**3. One crystallisation.** See below. This is the most under-used device in past dossiers and the highest-yield one.

**4. Two or three questions, written in his grammar.** Single asks, not stacks.

**5. A press ladder.** One or two short reframes to deploy if the first answer goes vague. Sri presses twice at most and his second press is always short and reframed rather than repeated.

Order the themes in a logical arc and number them. The default arc runs credibility, then thesis, then live proof, then why it holds, then why it might not, then frontier, then zoom-out. **Treat it as a default you may break.** When the guest does not fit it, break it and say why in one line under the theme index. A regulator, a protocol founder and a sector analyst do not share one shape. An arbitrary pile drew the "the flow seems a bit random" critique; a forced arc produces a dumb dossier. Order it deliberately and defend the order.

**At least two themes must come from the case FOR the company**, built off area 2 of the social and long-form pass. The live-proof and why-it-holds slots are not filler. A dossier where every theme is a challenge has turned Sri into a prosecutor, which is the same failure as writing journalist questions, wearing different clothes.

Flag the **spine** (the sharpest tension) and any **breaking** theme. Place breaking where it fits the arc, not forced to the front. The tag lets Sri open cold on it if he wants.

Each idea appears in exactly one theme.

---

# Sri's question grammar

This is the section that decides whether the dossier is usable. Past dossiers failed here, not on research.

## The shape

His spoken questions run the whole range (51-episode review, 11 Dec 2026: in 10 current-era episodes, 21 turns under 25 words, 21 at 25 to 60, 27 at 60 to 100, 37 over 100), with the interrogative usually in the last clause. The under-25-word ones draw the quotable answers; the over-100-word ones mostly draw agreement, unless they carry a claim the guest can reject. Write the main question short (see Sri's brief format); he lengthens it on air.

The long form carries, in order: his own read on the situation, at least one number he supplies himself, then the ask.

> "There's a BCG Ripple report at nineteen, Ark Invest is saying eleven, Cities at five to six, McKinsey at two to four, and today we're at thirty-four billion. So you can see the wide divergence in this. And what's your thinking?"

> "in terms of the whole ecosystem, there's around, I think 11 billion circulation. If you take DAI, 4 billion, along with 7 billion of USDS. Roughly around three and a half goes through Sparks allocation. Who are the other two?"

**Write the preamble.** Do not write a bare question and assume he will build the runway. Supplying the runway, with a checked number in it, is most of the value. Area 5 of the social and long-form pass exists to feed exactly this, so use those figures rather than reaching for whatever is nearest.

## The crystallisation, built to be corrected

His highest-yield device. He states his own model of the thing and hands it over. Guests reject it about half the time, and the rejection is the good tape.

> "So Spark is the whole full stack asset management or capital allocation layer over the sky ecosystem as one of the major hubs. Is that how one should understand it?"

> "if I were to take a step back and draw an analogy, you're building the aladin of digital assets." The guest's reply: "That one I did hear before. We're not."

> "in New York parlance, do you refer to them as subnets? Is that how one should understand that?" The guest's reply: "No, I don't think that's quite right."

**Write one per theme.** Make it a real, committed, falsifiable model of the business, not a hedge. A crystallisation the guest can only agree with is wasted.

Launch phrases: "if I were to rephrase what you said" / "if I were to kind of deconstruct that" / "Got it, so it's basically" / "correct me if I'm wrong" / "Is that how one should understand it?"

## Comprehension checks

Roughly one turn in three is him compressing a long answer into one sentence and handing it back. It is what he does instead of interrupting, and he improvises all of it live. Pre-drafting these is the single most useful thing the prep can hand him.

> "And this is basically multi sig."
> "So it's like the on-chain Swift basically."
> "So just to be clear for everybody, it's not a primary issuance. There's already a secondary. It's a digital reflection or a tokenization of an existing."
> "And the cross-chain bridges, are they like the new mixers?"
> "So we are introducing the whole element of trust here into what's supposed to be all trustless architecture. And the trust is residing where?"

**Ship a dedicated block of five to eight**, one line each, one per concept in this episode that a wider audience will not follow. He told a guest why he does it: "the audience is not only DeFi, it's wider."

## Pushback register

He challenges the architecture and the market logic, and in his own brief he challenges the guest's ideas, inventions and incentives head on (see "Provocative questions"). He never accuses the person.

**Concede first, then counter.** "Yeah, no, very true. But at the same time, I also feel..."

**Attribute the objection.** "purists in the space" / "naysayers of the space have always been saying" / "I get asked this every time by any TradFi participant" / "crypto bros"

**Credit the guest's own values before landing it.**

> "Is there a risk of platforms like yours becoming gatekeepers for DeFi when DeFi was supposed to be completely accessible, permissionlessly for everybody? And as somebody who also passionately believes in the ethos of crypto, how do you balance this?"

**Never run a gotcha about the guest's own incident.** He said why, off-record: "you're running a centralized exchange, so I didn't want to go too much deeper into that."

But he is not avoiding controversy. He spent 20 minutes with Goldfeder on the Kelp DAO freeze and raised the same incident again with Sam at Spark. **The difference is he asks it as a systems and decision question, not a character accusation.** This is the model:

> "how difficult was the decision more recently... walk us through that whole decision making system and where you stand on this whole requirement for recourse. And secondly, as somebody who comes with the old foundation of decentralized systems, how do you balance this in the very core architecture?"

So: take the ugly thing, and ask what it reveals about how the system should be designed. "Is my money still mine" is an accusation. "What does custody actually mean in a business that takes stablecoin balances, and where did you land on it" is the same territory, and he will actually ask it.

**Supply ammunition for the second press.** He presses withheld facts well and folds on contested opinions immediately, announcing the retreat out loud ("I'll let that pass"). The only thing that reliably gets him a second push on an opinion is an on-record contradiction from the guest's own past words. Area 7 of the social and long-form pass is built to find these. Put one in the press ladder.

## What to route toward

His standing obsessions, in order of how reliably he gets there regardless of subject. **Check the finished dossier against this list.** If a guest touches one of these and no theme covers it, that is a miss.

1. **Liquidity**: fragmentation, depth, slippage, price impact. He raises it at a tax company and at a security company
2. **Tokenization, and what it actually fixes**: never "is it real", always which problem. "Just tokenizing for the sake of tokenizing really doesn't make sense"
3. **Decentralisation purity against the institutional turn**: his most reliable source of genuine tension
4. **Institutional adoption mechanics**: what specifically is blocking them, who moved first
5. **Regulation as a constraint on builders**: what it prevents you from doing. He holds an original position that regulation itself should be borderless
6. **Composability and collateral**: can this be posted as collateral, looped, borrowed against
7. **The $300bn stablecoin pool as the new capital market**: same number, same framing, in at least five episodes. If the guest touches stablecoins at all, this belongs in the dossier
8. **The reverse flow**: which direction does traffic move, TradFi onto chain or crypto into wrappers
9. **Vaults as the future of asset management**: his personal thesis, inserted whether or not the guest raised it
10. **Timelines**: at least one "when" question with a number demanded

**One forced mechanic question per dossier.** He turns abstractions into a worked case and it is distinctive:

> "can I as a holder of a particular vault token be able to collateralize that on any lending platform, take a USDC loan against that and be able to use it for a leverage loop strategy?"

**One aarna insertion point, optional.** He named aarna Protocol on air in 8 of 19 early-era episodes, once (unnamed) in the next 20, and in none of the 12 current-era ones (51-episode review, 11 Dec 2026). Offer one hook, framed as a shared engineering problem rather than a plug, and mark it optional.

**India is conditional.** It appears constantly but mostly as his *own* pre-roll positioning, not as a question. Generate an India or emerging-markets question only when the guest has a real surface for it: remittances, capital controls, emerging-market credit, dollar access. When there is one it is strong, and he has a line he reuses: "India has the largest inward remittance market in the world." When there is no hook, leave it out.

## Backstory placement

Optional (decision 777, Akshay, 11 Dec 2026, after the 51-episode review: backstory sat at 70 to 85% of the runtime in only 4 of 51 episodes, all older; in the 12 current-era ones it was absent in 7, the opener in 3 and after the close in 2). Write it as an optional opener when the guest is known for the story (a failed first company, an early fund, a famous exit: Pathy, "I want to start by going back before Cast, before Circle"). Otherwise leave it out of the run of show and keep one origin question in reserve.

His origin questions are corporate and numeric: "how did you land up at GSR", "what was the AUM at that point in time", "when did you get orange-pilled". Across 44 transcripts there is one personal-life question. **Do not write:** the hardest month, the low point, what kept you up at night, childhood, family, mentors.

Give the backstory theme a callback line to the opening question. He does this out loud: "that's why that was my opening question when we started out."

## The close

Horizon close by default (decision 776, Akshay, 11 Dec 2026, after the 51-episode review: Sri used a horizon close 23 times and the conviction close 0 times, not even when it sat on his own Arthur brief). One question, a three-year or 2030 horizon, with a number asked for market size, adoption or share. Never a price (decision 688).

> "Jim, what would a successful tokenized capital market look like to you in 2030?"
> "what would be your three-year projection around what sky issuance will be at? Where do you see your TVL? Just paint that picture."
> "Let's take a one and a half year from now and a three year horizon. What's your take on the TVL?"

Optional last question, under it: the biggest misconception, in his words ("What do you think is the sort of biggest misconception that tradi has about defi and blockchain?", Parfin, which drew five strong minutes); write it in decision 688 vocabulary. The conviction close ("what are most intelligent people getting wrong") is retired as the default.

Put it in the dossier as its own short section after the last theme, not buried inside one.

## Gate two: the polish pass, before anything ships

Run this over the finished dossier body. It is the `post-polish` craft applied to prose nobody will edit again, and it is a subtraction pass: nothing here adds a word.

**The disposition:** a grammatically correct sentence carrying true information can still be cut. Polish is weight-checking, not error-finding. Connective tissue is where AI writing shows, so when in doubt about a transition, cut it.

**Flag and rewrite every instance of these.**

- **Negative parallelism.** "The question is not whether X. It is whether Y." / "Business was not a roadmap item, it was a leak." Banned outright, and it is the tell that survives longest because it reads as insight. Make the positive claim and stop
- **Self-import.** "This is the thing I find genuinely interesting rather than the thing Twitter found interesting" / "what most people miss" / "a rare thing about". The observation should carry itself
- **Telegraphed contrast.** "But here's the thing", "Here's where it gets interesting", "The plot twist is". A good contrast happens without announcement
- **Connective tissue.** "What I find more interesting is", "This is where", "It is worth pausing on", "Let's turn to"
- **Borrowed clichés.** "Said the quiet part out loud", "the elephant in the room", "moving the goalposts". They read as borrowed because they are
- **Restating what was just shown.** "That is the tension this theme is built on", after the tension has been demonstrated
- **Three fragments doing one job.** Stacked short fragments all expressing the same idea. Keep the best one
- **Hedges before a real claim.** "While X is true, Y matters more" should just be the Y claim
- **Precious closing clauses.** "where the callback lands hardest", "which is the whole point". Stop at the fact
- **Throat-clearing first words.** A paragraph opening on "Now," "So," "Well," "Frankly"

**Then the subtraction sweep.** Sentence by sentence: is this claim made elsewhere, is it setting up a sentence that stands alone without it, is it connective tissue between two sentences that could sit next to each other. Cuts compound, so the second sweep finds what the first one's new rhythm exposed.

**What this pass does not touch.** Sri's own verbatim quotes, the guest's verbatim quotes, and the questions written in his grammar. His questions are deliberately long and full of "sort of", and tightening them into clean prose is the exact failure this skill exists to prevent. Polish the dossier's own writing: context paragraphs, the angle, the background block, crystallisations, notes.

## Voice rules for the dossier body

- Internal-tool voice. Direct and blunt. This is Sri's read, not PR
- **No em-dashes.** Commas, parentheses, or two short sentences
- **Banned:** exciting opportunity, great potential, amazing journey, powerhouse, thought leader, game-changing, passionate, world-class, trailblazing, pioneering, revolutionary, disruptive, deep dive, unpack
- Concrete numbers everywhere. If a number is unknown, write "Unknown". Never guess
- No coaching notes under questions. No "why this lands". Sri cut them as noise
- Posts live inside the theme they power. No standalone recent-posts list
- Do not recycle the company's marketing language

---

# The host dossier page

Published with the Artifact tool. **Load the `artifact-design` skill before writing it**, and write page content only: no doctype, html, head or body tags, since the tool wraps the file in its own skeleton. Put the `<title>` and `<style>` at the top.

Title it as a name, two to four words, identifiable in a gallery of other artifacts. "Raagulan Pathy dossier" works. "Host dossier" does not.

This page commits to a single dark theme by design, which the artifact contract allows as long as every colour is painted explicitly and nothing is left to inherit from the host ground. Define the full palette on bare `:root`, set `color-scheme: dark`, and give `body` an explicit background. A sticky header uses `top: env(safe-area-inset-top, 0px)`, never `0`.

Inline all CSS. Google Fonts is the only external host the page may use.

Dark theme, aarna palette.

```
--bg:#0E1010  --surface:#171A1A  --raised:#1F2423  --rule:#2C3030
--ink:#E8EAEA  --ink-soft:#B5BCBC  --ink-mute:#6B7474
--teal:#1FBFB0  --teal-deep:#0FA095  --teal-glow:#6FE5D8
--coral:#C97A4B
```

Fonts: Manrope for body and UI, Newsreader for the angle and pull quotes, JetBrains Mono for numbers, dates and tags. Load from Google Fonts with a system fallback stack.

Layout:
- Sticky header with the guest name and a numbered theme index as jump links
- Background block and angle at the top, angle set in Newsreader at a larger size
- Each theme as a card on `--surface` with a teal left border. Breaking themes take `--coral` instead. Spine gets a teal filled tag
- Context paragraph in `--ink-soft`, quotes in a bordered block with the date and link in mono
- Crystallisation in its own visually distinct box, labelled, so Sri can find it fast
- Comprehension-check block styled as a compact list, since he scans it mid-recording
- Questions numbered, press ladder indented under them in `--ink-mute`
- Max width 860px, generous line height, and it must read on a phone, because that is where Sri reads it
- Theme cards get `scroll-margin-top` clear of the sticky header, or the jump links land under it

## The markdown file

Write it every time, alongside the page. It carries identical content in the same order, and it is the copy Sri works on: he cuts themes, reorders them, strikes questions and writes his own in. Markdown is the only format that lets him do that.

So it has to survive editing. Plain headings and bold labels, no HTML left in, no styling hooks, nothing that breaks when he deletes the paragraph above it. Jump links become a plain numbered index, the crystallisation box becomes a bold **Crystallisation.** label, the press ladder becomes an indented sub-list under its question.

---

# The guest prep note

A published page, and the link is the whole delivery. It goes out once the guest has shown interest but before the date is locked, so it carries two jobs at once: tell them what to expect, and quietly confirm they want to do it.

Akshay's voice, founder to founder. Warm, specific, logistics-clear. Written to the guest, never about them.

This is **not** the sell document. The `guest-note` skill does that job, with reach figures and a case for coming on. This one assumes interest already exists, so it makes no audience claims and never argues for the show.

## How it ships

Build a self-contained HTML page and publish it with the Artifact tool. Akshay gets a link he can paste into an email or a DM, and the guest can reopen it or forward it to whoever handles their calendar. **Load the `artifact-design` skill before writing the page.**

No markdown copy for this one. Nobody edits it, and a file sitting in a folder just becomes a stale second version of a page that can be updated in place.

Light theme, the aarna palette the host dossier inverts:

```
--bg:#FAFAF6  --paper:#FFFFFF  --rule:#E4E2DA
--ink:#0E1010  --ink-soft:#2C3030  --ink-mute:#6B7474
--teal:#0FA095  --teal-deep:#0E7F76
```

Unlike the host dossier, this page renders in the guest's own theme, so give it the full three-state treatment: light tokens on bare `:root`, a dark set under `@media (prefers-color-scheme: dark)` guarded as `:root:not([data-theme="light"])`, and the same tokens again under `:root[data-theme="dark"]`.

Newsreader for the page title and section headings, Manrope for body. Quiet and readable, closer to a letter than a deck.

Title it for the guest, not for the system. "un# with Sri Misra" works. "Guest prep note" does not.

No email furniture. No "Hey [Name]," opening and no "Best, Akshay" sign-off. It ends on one warm line and a byline.

## What goes on the page, in order

**1. A one-line frame.** What un# is, in the guest's terms. Never "Sri Misra's show on aarna Protocol", which reads as though the show is about the company. Sri has been explicit that the podcast is delinked from aarna.

**2. Who Sri is, and why that matters.** Two or three sentences. Second-time founder, built and sold Milk Mantra after more than a decade, now building aarna Protocol and launching a regulated tokenization platform for Indian financial assets. This is what makes it a peer conversation rather than a press interview, and it is the thing most likely to make a founder say yes. The old version left it out entirely.

**3. Recent guests, chosen for this guest.** Three or four names from the **current** roster, not whoever appears first in the archive. Pick for relevance: a guest talking stablecoins should see the stablecoin and payments names. Where a name connects directly to the guest's own history, lead with it. Use the same names the dossier's own research surfaced, and never a guest older than about six months.

**4. The conversation outline.** The section below. This is the part guests actually read.

**5. Format and logistics.** Never mention edit rights, review or approval, in any form (Akshay, 5 Nov and 17 Nov).
- Riverside, link sent ahead, quick A/V check at the top
- 90 minutes held, roughly 60 minutes published
- **Sri records the introduction separately**, so the conversation starts cold with a welcome. Say this. Guests are visibly thrown when it happens unannounced
- Headphones help, and a window behind them does not

**6. Where it goes afterwards.** YouTube, Spotify and the other podcast platforms, the newsletter, and clips on LinkedIn. Name the channels. No subscriber or view numbers, since this is a prep note and numbers belong to the sell document. A guest deciding how much effort to put in wants to know where it lands.

**7. The close.** One line looking forward to it. A byline, not a signature block.

## The conversation outline

The addition that matters most, and the thing the previous version had no version of. Six topic bullets is a list. An outline gives the guest the shape of the hour.

Build it from the dossier's own themes, in the order the dossier puts them, then strip out everything rehearsable. Six to eight lines, one line each. Because the hour genuinely is a sequence, a timeline treatment with phase markers is honest here rather than decorative.

**Rules:**

- **No question marks anywhere in this section.** If a line could be answered, rewrite it as territory. "How Reserve's economics actually work" is territory. "Whether the yield is sustainable" is a question in disguise and will be prepped against
- **Say that it opens on the present**, on where the company is right now, rather than on their career. This is true and it surprises people
- **Say that their own story comes later**, past the middle. Guests arrive ready to lead with the origin story and are thrown when it does not come. Telling them is useful and it is a real differentiator
- **Say that Sri will restate things in plainer terms as they go**, because the audience runs wider than DeFi. It reads as courtesy and it stops guests treating a comprehension check as a challenge
- **Say that it closes on a forward view with numbers attached**, so they can decide in advance whether they want to commit to one on tape
- Where the dossier's spine rests on something contested, **name the territory neutrally and do not hide it**. "The custody conversation from July, and what account structure should look like for a business holding stablecoin balances" is fair warning without being an ambush, and it matches how Sri will actually ask. A guest who is surprised on tape makes worse tape
- If the guest asked for a topic, it appears in the outline so they can see it is covered

## Voice rules for the guest note

- Contractions throughout. This is a person writing to a person
- No em-dashes
- Say the agile thing **once**. The old version promised the same flexibility three separate times
- No hype about the show and no adjectives doing work that facts should do
- Specifics over reassurance. "90 minutes held, roughly 60 published" beats "it won't take long"
- Gate two applies here too, and harder. This page is read by someone outside the company

---

# The intro VO

Final section of the dossier, page and markdown both. Titled "Intro VO (record after the conversation)".

Pre-interview mode: the recording has not happened, so the tease is topic territory, not quotes.

**Five variations at 55 to 75 words**, each labelled with its hook angle, plus a one-line recommended pick with the reason.

Structure, in this order: macro context first, then the guest, then the tease. It does not open with the guest.

**Closing line is fixed:** "Let's find out more on Unhashed." or "Let's look into this with [Guest Name] on Unhashed." The show name lands in the closing slot. He says "Unhashed" on tape, never "un#".

**Also ship one bio card**, which is the short form he actually records in take sessions. One sentence, the formula is `[Name] is [credential], the [role] of [company], [plain-English decode of what it does]. And now, he's building [current thing].`

> "Joseph Onorati is a crypto OG and is the founder of DeFi Development Corp, a US listed digital asset treasury company or a DAT that invests in Solana."
> "Arthur Breitman is the co-founder of Tezos, known for on-chain governance and energy-efficient staking. And now, he's building Etherlink."

**Accuracy gate on the decode clause.** In one recorded VO session Sri killed three drafts purely on technical precision: "But the other one is not correct" / "This is not technically correct" / "This is not correct also, this is not what they are doing. They are not doing that." The one-line description of what the company does must be exactly right. Check it against a primary source, not a press release headline.

No em-dashes, no markdown, no unexplained jargon. This is read aloud.

---

# Defensive notes

Each of these is a real failure, not a hypothetical.

- **Don't skip Phase 1b.** Even with good web results, the transcripts and the guest's own posts are mandatory. Sri's best segments come from what the guest said and posted, never from a press summary. Skipping it is the failure this skill exists to fix
- **Don't write clean journalist questions.** Sharp, short, single-clause and adversarial is the wrong host. Preamble plus his own number plus the ask
- **Don't build an act on backstory by default.** It is optional (decision 777): the opener only when the guest is known for the story, otherwise one reserve question
- **Don't write an emotional origin question.** No hardest month, no low point, no childhood
- **Don't accuse the guest.** Take the controversy and ask the systems question underneath it
- **Don't ship a dossier with no comprehension checks.** One turn in three is this move
- **Don't ship a theme with no crystallisation.** His highest-yield device
- **Don't format a paraphrase as a quote.** Verbatim only inside quote marks, with date and link
- **Don't confuse incidents across time.** The original Goldfeder dossier put a 2023 governance episode where the 2026 incident belonged. Date every incident, and when there are several, list them with dates and flag the most recent
- **Don't file by source type.** No standalone Signals or recent-posts section. Every post lives in the theme it powers
- **Don't repeat an idea across themes.** Once, where it lands hardest
- **Don't write a theme that would work for any guest in the category.** "Tokenomics" is a category, "Why ARB holders see $0 of $26M ARR" is a theme
- **Don't generate a toast prompt.** That ritual ended with the older episodes
- **Don't ask about valuation, cap table, burn, runway, raise size or headcount.** He asks how a business makes money as a mechanism, never the number
- **Don't ask about hiring, team or culture.** He never does
- **Don't add an India angle by default.** Only with a real hook
- **Don't build a PR-intel section.** Sri cut it. A pre-call callout from the guest's own words is different and is allowed
- **Don't surface a confidence-flag legend or a verify-list.** Keep the no-fabrication discipline, note real uncertainty inline in a phrase, and leave the scaffolding out
- **Don't stack questions.** He does this himself (turns with three or more question marks in 24 of 31 recent episodes, and the guest answers one), loses half of them, and has to re-ask twenty minutes later. One ask per main question, follow-ups listed separately
- **Never a price in the horizon close.** Two past closes asked for token prices ("your projection for Solana's price one year down the road", Onorati; Raman). Under decision 688 the horizon close asks for market size, adoption or share, never a price
- **Don't ship either page as a loose file.** Both the host dossier and the guest note get published and handed over as links. An HTML file in a folder is not shareable, and the guest note in particular is the only artefact the guest sees, so it is a first impression of how the show is run
- **Don't ship the dossier without its markdown file.** Sri edits before he records, and a published page gives him nowhere to do it. The guest note is the opposite case: link only, because nobody edits it and a second copy just goes stale
- **Don't put a question in the guest outline.** Territory only, no question marks. A guest who can rehearse an answer gives a worse one
- **Don't use stale guest names as social proof.** Pull them from the current roster, pick for relevance to this guest, and drop anything older than about six months
- **Don't put reach numbers in the guest note.** This is a prep note. Numbers belong to `guest-note`, which is the document that wins the booking
- **Don't build the dossier only from the adversarial half of the research.** Two themes minimum come from area 2 of the social and long-form pass. A dossier where every theme is a challenge is the wrong host again, in different clothes
- **Don't ship without the polish pass.** Gate two is not optional and it is not a formatting check. Negative parallelism in particular survives every other review because it reads like insight
- **Don't load the background block with filing detail.** Registration numbers, CNPJs and entity names belong in the theme that needs them, or nowhere. Sri reads that block in fifteen seconds
- **Don't polish the questions.** They are supposed to be long, hedged and full of "sort of". Gate two applies to the dossier's own prose only

## Last step: log the dossier in the Business OS (Notion)

The team works from Notion, so the dossier has to be findable on the guest's Engagement without anyone pasting links by hand. Run this after the dossier and guest note ship.

1. **Find the Engagement.** Engagements data source `collection://5522ee21-d8e5-4ec0-bf3e-90bcf88d24c5`, un# rows only (`Show LIKE '%3ed19a301a7f8111b5e4d46002a7afe1%'`). Find the guest in People (`collection://e6c44319-7f81-4da6-8b80-8441a4875d7a`) by LinkedIn first, then exact name, then match `Guest LIKE '%<people page id>%'`. If there is no match, or more than one open Engagement could be it, do not guess and do not create one: say so in the chat reply.
2. **The link.** Use the shareable link to the dossier: the published page URL if it was published, otherwise this chat's URL if you have it. If there is no link you can give, leave Dossier link alone and say "add the dossier link by hand" in the reply.
3. **Write.** `Dossier link` = the link. Add one line at the top of `Claude note`: `YYYY-MM-DD: Sri's dossier and guest prep note ready (<link>)`, keeping existing lines below it. `Claude updated` = today. Do not change Status, Next action, Tier, Payment or anything else: the team sends the guest note and moves the status.
4. **Reply.** End the chat reply with one line: `Notion: Dossier link added to <Engagement name>` (or what failed). A failed Notion write never blocks shipping the dossier.

The calendar routine copies the Dossier link into Akshay's private prep entry on its next run.

## The bar

Sri's own fear about his show, stated 6 March 2026, is the standard the dossier has to clear:

> "is it boring content? I might be finding it very exciting to talk to someone else who is in the same boat as me and going into stuff which we both enjoy talking about. So we are both happy but the audience is not. Those are all lost opportunities then."

A dossier that only helps two insiders enjoy themselves has failed. Every theme should be something a smart outsider would want to hear the answer to.

## Lessons

- 2026-11-25: our Arthur Hayes dossier "read as a good research piece but not as talking points" and missed out-of-the-box topics like agentic commerce (Sri, after the recording; meeting notes 42319a301a7f802e94c2c9f494f0348c). Fixed by "Sri's brief format" above.
- 2026-11-27: build every brief in Sri's format from his Arthur Hayes brief on Slack (#unhashed_podcast, 25 Nov), and in the decision 688 vocabulary (Akshay).
- 2026-12-08: Sri likes what we build; his only feedback was on the questions, and his Arthur brief builds on our research rather than replacing it (Akshay, CTO chat: "overall he likes what we build, his feedback was only on questions. his version does not have much research because he got it from our version. See his work as building on what we submitted"). Kept the research sections; added "Provocative questions" and the conviction close.
- 2026-12-10: "kill the grok pass" and "un# dossiers to always be artefacts" (Akshay, Mike Cagney engagement chat). The Grok prompt and STOP are gone; the social and long-form pass in 1b replaces them (decision 774), and the dossier ships as an artifact again (decision 773).
- 2026-12-10: the Mike Cagney dossier repeated the Arthur failure inside the questions: openers of 130 to 200 words stuffed with figures, and "Move:" labels on the page. Akshay: "have we learnt from that feedback and built a better dossier this time?" Fixed: openers 40 to 70 words with a Context line below, one "If he goes vague" line per act, no scaffolding labels, and two or three big-idea acts (model: Sri's Arthur brief PDF on Slack, #unhashed_podcast, 25 Nov).
- 2026-12-11: review of Sri's recent tapes (Adrian, Ryan Louvar, Pathy, Arthur against our dossiers and his own Arthur brief), at Akshay's ask ("go through past transcripts of recordings by Sri and see if any lessons there on how to ask questions", Mike Cagney engagement chat). Added "What the recent tapes show" under Sri's brief format. Two findings contradict standing rules and went to Akshay first: the horizon close was used in four of five recent tapes and the conviction close in none; backstory came first (Pathy, Zackon) or after the close (Adrian), not at 70 to 85%.
- 2026-12-11: Sarika's review of the Mike Cagney dossier (WhatsApp, Google Doc "Mike Cagney - A slightly different angle"), agreed by the engagement chat and applied: treat a guest's recycled set pieces as clues and press where the shorthand breaks ("If truth replaces trust onchain, why does this deal still need Wilmington Trust as trustee and tZERO as custodian?"), not as lines to cut short; keep one idea per opening act (split "why the asset is useful" from "who controls it"); ask what happens on default and who takes the haircut for any securitized product; name the incumbent's own version of the guest's product (DTCC's October 2026 tokenization service); frame a pond-and-ocean metaphor as who sets the price once capital flows in.
- 2026-12-11: 51-episode review of the un# archive at Akshay's ask ("read more than just the last 4"). Corrected three lines it contradicted: the bimodal question shape, aarnâ "in nearly every episode" (0 of 12 current-era), and the Alexander 50:51 backstory citation (not on the tape). Added: one ask per main question, never a price in the horizon close. The default close and backstory placement are with Akshay: across 51 episodes the conviction close was used 0 times and the horizon close 23; backstory landed at 70 to 85% in 4 episodes and was absent in 7 of 12 current-era ones.
- 2026-12-11: Akshay, "yes to both" (Mike Cagney engagement chat), on the 51-episode review: the horizon close with a number is the default and the conviction close is retired (decision 776); backstory is optional, the opener only when the guest is known for the story (decision 777).
