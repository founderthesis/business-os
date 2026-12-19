---
name: "pathfinders-host-dossier"
description: "Produce the host dossier for a guest on Pathfinders (\"Pathfinders by Divir Tiwari, Powered by FieldAssist\"), the podcast hosted by Divir Tiwari, as a Notion page under the guest's Engagement, plus a ~500-word guest prep note. Trigger whenever Akshay types \"pathfinders-host-dossier\" followed by a guest name, LinkedIn URL, or backgrounder. Also trigger on \"Pathfinders dossier for [guest]\", \"host dossier for Divir\", \"make the Pathfinders dossier\". Single continuous run: deep research first (Apify for every YouTube interview transcript, the guest's Substack and LinkedIn newsletter, LinkedIn posts via Reach), then a skimmable page: career journey table, the guest's thinking in 4 to 6 big ideas with quotes and links, and a menu of hot-take questions, each with a context line, mapped to what Divir wants to learn (playbooks behind excellence in consumer businesses, sales and distribution, route to market). Never coaches Divir on how to interview. Ends by logging the Dossier link on the guest's Engagement in the Business OS (Notion)."
---

# pathfinders-host-dossier: Pathfinders host dossier

A pre-interview prep workflow for **Divir Tiwari**, co-founder of FieldAssist and host of *Pathfinders* (full name "Pathfinders by Divir Tiwari, Powered by FieldAssist"). Season 1: long-form conversations with founders and leaders who built consumer businesses that scale, in India, Southeast Asia and beyond. Each episode covers the playbook that worked, the operating system underneath it, how they kept one thing excellent while everything else grew, and the parts that didn't work.

## What this dossier is for

Divir is a sharp, seasoned founder. He has spent more than a decade on how consumer brands reach the shop counter: distributors, beats, outlets, general trade, modern trade, quick commerce, trade spend, field force productivity. The dossier gives him two things and nothing else:

1. **The guest's thought leadership, in full.** He walks in knowing what the guest believes, the frameworks they have named, the positions they repeat and where they have changed their mind. Not a hint of it.
2. **A menu of questions that lead to hot takes,** each with enough context that someone who doesn't know the story can follow it, and follow-ups that dig for the playbook.

It is never a lesson in how to interview. No "how to run the conversation", no steers on tone, no "land here" coaching. He decides how to use the menu.

**Curate by Divir's interest, nothing else.** A story the guest has told on other shows stays in if Divir would care about it; each podcast has its own audience. Leave a topic out only when it sits outside his world.

**What Divir cares about**, in order: how marketing and sales or distribution work together; general trade vs modern trade vs quick commerce; trade spend and schemes; field execution, the sales force and incentives; distributors and their economics; what a sales leader can take from the guest's playbooks; and the playbooks behind excellence (what they kept excellent while everything else grew, and what didn't work). Hot takes that matter to today's marketers are welcome when they connect to these.

**Indirect benchmarking for sensitive numbers.** Guests dodge direct number questions (margins, distributor economics, attrition). Frame them through a benchmark or the guest's own published claim, never "what is your margin?".

## Inputs

One or more of: guest name, LinkedIn URL, company, backgrounder, the guest's Pathfinders eval page on the Engagement, Divir's notes, recording date and place. A name alone is enough. If the Engagement has an eval page, mine it first and treat its claims as prep-grade until research confirms them.

## Output

**A Notion page under the guest's Engagement** (decision 677), laid out as below and in docs/dossier-notion-layout.md (Pathfinders variant). No HTML, no artifact. Updating a dossier means editing that page in place, never making a second page.

**A guest prep note** (about 500 words, rules below), only when asked for or when the run is a real episode rather than a mock.

## The workflow: one continuous run

Research read-only first, write once at the end. Save raw data under `data/` (git-ignored) or the scratchpad, never in the repo. Don't stop to ask permission unless the guest can't be identified.

### Stage 1: collect everything the guest has said in public

**(a) YouTube, through Apify.**
1. Search with `delicious_zebu/youtube-video-scraper-by-keyword` (`type: "videos"`, `country: "IN"` for Indian guests, `fetch_video_details: true`). Use several keyword sets: the name alone, name + each employer, name + each podcast already known, name + "podcast", name + "interview". Keep only videos where the guest's name is in the title or description, and drop namesakes (check the channel and topic).
2. Pull transcripts with `johnvc/YoutubeTranscripts` (`youtube_url` as an array of up to 100 URLs, `languages: ["en", "hi"]`). Download the dataset to disk with curl on the signed output URL rather than reading it into context. Expect Hindi or Hinglish captions written in Devanagari; read them for meaning.
3. Every podcast appearance in the dossier links to its **YouTube episode**, not Apple or Spotify, wherever a YouTube version exists.

**(b) Substack or blog.** If the guest writes one, pull every post. Substack's API works directly: `https://<pub>.substack.com/api/v1/posts?limit=50`, paging with the `nextCursor` it returns (the `offset` parameter is rejected). Strip the HTML to text.

**(c) LinkedIn.** Posts: Reach `list_user_posts` on account 374, count 50 (the result is large; save it to disk and read it there). Newsletter: find it with Apify `apify--web-search` (`"<name>" newsletter site:linkedin.com/newsletters`) and fetch its page with `apify--web-fetch`. If its editions are the same essays as the Substack, say so and don't scrape twice.

**(d) The usual web research.** Current role and recent press; company revenue (Entrackr plus RoC is filing-grade; the annual report if listed); channel mix, distribution and sales-force facts; category benchmarks with a named source and year (NielsenIQ, Kantar, Bain, Redseer, company results). Moneycontrol and ET mobile URLs often block; fall back to Business Standard, Inc42, YourStory, BusinessToday, afaqs, exchange4media.

**Read it all.** A large corpus (dozens of posts, hours of transcripts) can go to read-only subagents in parallel, each given the files, Divir's interests and the exact sections to return, with every quote an exact substring of the source and every URL taken from the source. Spot-check their quotes with grep before using them.

### Stage 2: derive the patterns

From the whole corpus, work out:
- the guest's 4 to 6 core theses and named frameworks, each with a short verbatim quote and a link;
- the positions they take again and again, and their contrarian claims;
- what they have changed their mind on, with dates;
- the stories they tell (brand, year, decision, result) and where the facts drift between tellings;
- what interviewers have already asked, and what nobody has asked that sits in Divir's world. The gap between what they write about and what they avoid (often trade spend, distributors, incentives) is usually Divir's best opening.

Settle conflicts before writing: if two sources disagree on a number or on which brand a quote is about, go back to the transcript. A trailer or clip montage can put a line next to the wrong story.

### Stage 3: write the page

Build it in one pass in Notion-flavored Markdown, then read it back once. Sections, in order:

1. **Privacy callout** (gray_bg, 🔒): for Divir and the ThePodium team, not the guest; date, place, length.
2. **Photo and name.** Two columns (about 22/78): the guest's photo top left, as in guest evals; name as H1; a gray one-line role; LinkedIn link and one line of context.
3. **Hook and spine.** Two equal columns: the hook (yellow_bg, ★) and the question this episode answers (purple_bg, 🎯).
4. **Handle with care.** One red_bg callout, **one line**, not a paragraph.
5. **🗺️ Career journey.** A full-width table: Years | Company | Role | What they did, with the facts that matter to Divir (sales, distribution, turnarounds, the numbers they claim). Colour the current venture's row green_bg. A gray source line under it. No "at a glance" stat table.
6. **🧠 Their thinking, in N ideas.** A gray line naming what was read (post and transcript counts). Then a full-width table: Big idea (bold title plus one or two plain lines) | In their words (short verbatim quote or two) | Source (linked). Then a short "Where they have changed their mind" list with dates, and one gray line naming the gap in their record that Divir can use.
7. **🔥 Questions for hot takes.** A gray line: ordered by heat, ★ marks the best three. Then 8 to 12 questions, each as:
   - `### N. ★ <title naming the story>`
   - **Context:** two to four sentences with the facts a stranger needs: what happened, when, the numbers, and the guest's own words with a source. Never a question that only makes sense if you already know the story.
   - **Ask:** the question in Divir's voice, peer to peer.
   - Two or three follow-ups that dig for the playbook, each anchored in a named fact, person, number or quote.
   
   End with a **Close**, also with a context line. Most questions should sit where the guest's work meets Divir's world; check the list against every interest above and fill the gaps before shipping.
8. **🎧 How they talk.** Their named frameworks, the kind of stories that make the best clips, words to play back, and one gray line listing topics left out because they sit outside Divir's world.
9. **Collapsed toggles (h3):** 🚩 Fact flags (a red_bg-header table: Topic | What we found | How to handle it), 📰 Past appearances (every YouTube link, with what each covers and which is most useful for Divir), 🔢 Benchmarks cheat sheet, 📚 Sources (grouped; filing-grade vs prep-grade flagged; YouTube quotes marked as auto-captions).

**Look.** Every table as wide as the page (`fit-page-width="true"`). Never more than two columns side by side. The top must look balanced. No themes section: go straight from the thinking to the questions. Use dividers between the top block, the thinking, the questions and the rest.

### Stage 4: log the dossier in the Business OS (Notion)

1. **Find the Engagement.** Engagements data source `collection://5522ee21-d8e5-4ec0-bf3e-90bcf88d24c5`, Pathfinders rows only (`Show LIKE '%41d19a301a7f810aad39f01621459709%'`). Find the guest in People (`collection://e6c44319-7f81-4da6-8b80-8441a4875d7a`) by LinkedIn first, then exact name, then match `Guest LIKE '%<people page id>%'`. No match, or more than one open Engagement: don't guess and don't create one; say so in the reply.
2. **Write.** `Dossier link` = the page URL. Inside an engagement chat, the Claude note line goes through the chat's Row change Activity, and the decision 617 sharing task for Akshay is created as the engagement chat seed says. Do not change Status, Next action, Waiting on or anything else.
3. **Reply.** In chat: what you found (three to five lines), where research ran thin, which numbers Akshay may want to check, and the link. End with `Notion: Dossier link added to <Engagement name>` (or what failed). A failed Notion write never blocks shipping the dossier.

When Akshay comments on the page, reply in each comment's own thread saying what changed, and add his correction to Lessons below.

## Voice rules: dossier

- Internal to Divir. Plain, confident, peer respect. Sentence case headings.
- **No em dashes** anywhere. Short paragraphs, specifics over generalities.
- Never teach Divir how to interview. Give him the menu and the follow-ups.
- Concrete numbers wherever possible. Unknown means "unknown"; never fabricate a figure, report name, quote or URL.
- Quotes verbatim, short, and linked. Auto-caption quotes are marked as such.
- Never mention FieldAssist's product, pricing or a pitch. If the guest is a FieldAssist customer, note it once in Fact flags, never as a question.

## Voice rules: guest prep note

Different audience: the guest. First person from Divir. About 500 words.

- **Peer to peer, operator to operator.** Divir is a fellow builder who has spent a decade on route to market, not a journalist.
- **Facts about the show come only from the Pathfinders pitch sheet** on the Notion page "Client show mails" (decision 306). A line there marked "to confirm" never goes in the note.
- **Format bullet:** about an hour of conversation, with 75 minutes blocked; remote, or in person at FieldAssist's studio in Delhi NCR. Don't name a recording platform or a link until the pitch sheet has one.
- **Never mention edit rights, review, approval or seeing the episode before release**, in any form (Akshay, 17 Nov, engagement chat seed).
- **No specific questions in the note.** Broad territory only.
- **Bulleted "How the conversation will run":** five bullets covering format, style, the theme, what Divir will lean on, and what he's most interested in. No pre-call bullet.
- **One pull quote**: a single italic line that sets the tone.
- **End with a P.S.** inviting the guest to reply if anything sits wrong (a topic or a name they'd rather we not raise), framed as "much rather hear it in advance than discover it on the recording", without promising a call.
- No "deep and real" framing. No prices or fees, ever.

## Pre-delivery checks

- [ ] Every YouTube interview found through Apify and its transcript read; every Substack post and the LinkedIn newsletter read; last 50 LinkedIn posts read
- [ ] Photo top left; top block balanced; handle with care is one line
- [ ] Career journey table, no "at a glance" stat table, no themes section
- [ ] Thinking section: 4 to 6 big ideas, each with a verbatim quote and a working link; where they changed their mind
- [ ] Every question has a Context line a stranger could follow, an Ask and 2 or 3 anchored follow-ups; ★ on the best three
- [ ] Question list checked against every one of Divir's interests; topics cut only for being outside his world
- [ ] No coaching of Divir anywhere
- [ ] Every podcast link is the YouTube episode where one exists
- [ ] Every table full width; never more than two columns side by side
- [ ] Fact flags, Past appearances, Benchmarks and Sources are collapsed toggles
- [ ] No em dashes; no emails or phone numbers on the page
- [ ] No direct number-extraction question
- [ ] Page read back once after writing
- [ ] Dossier link written to the guest's Pathfinders Engagement, or the reply says why not

## Defensive notes

- **Don't thin out the research.** A dossier that only hints at the guest's thinking fails; Akshay wants Divir to go in knowing it.
- **Don't trust a montage.** Trailers and clips cut lines next to the wrong story; check the full episode.
- **Don't fabricate outlet counts, distributor numbers or quotes.** If the data isn't there, say "signal unclear".
- **Don't ship an unverified link.** If a link won't resolve, write "verify live".

## Lessons

- 2026-12-07, Akshay in the Rashi Goel dossier chat: "don't go into teaching mode - he is a very sharp and seasoned founder - give him a menu of ideas to explore and recommend follow up questions. Keep in mind what he is seeking to learn (playbooks for excellence etc)."
- 2026-12-07, Akshay on the Rashi Goel dossier: put the guest's photo in, as in guest evals; the UI must look balanced; "handle with care" is one line, not a paragraph; no "at a glance" stat table, a career journey table instead; every table as wide as the page.
- 2026-12-07, Akshay on the Rashi Goel dossier, on the themes section: "better to start straight with the meat - the questions that will lead to hot takes and add value to marketers of today"
- 2026-12-08, Akshay in chat: "the dossier does not look researched enough - I would want to go in learning more about her thought leadership, right now I just get a hint of it. Use apify to parse her youtube interviews and also to parse her substack newsletter. She also wrote a newsletter on Linkedin - get all that info to derive patterns."
- 2026-12-08, Akshay's comment on the questions: "these questions need some more context, I was lost when I read the close up question"
- 2026-12-08, Akshay's comment on the questions: "also - have we made sure that we have covered questions that would of interest to Divir?"
- 2026-12-08, Akshay's comment on a podcast link: "youtube link preferred"; on another: "use apify to get episode link from youtube"
- 2026-12-08, Akshay's comment on a line skipping stories told on other shows: "this is not a factor to care about - each podcast has it’w own unique audience - only skip topics that Divir will not care about. Curate based on Divir’s interest."
- 2026-12-08, Akshay's comment on Fact flags: "this can be a collapsible list"
