# Publishing founderthesis.com without the Substack editor

Research for Akshay's ask of 7 Dec: "I want to solve the manual issue on substack - I want to publish via MCP - need to research options for that."

Research only. Nothing was logged in to, no draft was created, no credential was asked for. Every network host this needed was reachable (substack.com, the thepodium.substack.com API, GitHub, PyPI); nothing was blocked. Two pages could not be read: Substack's Publisher API docs (publisher-api.substack.com/v1/docs) answer "Unauthorized" without a key, so what that API covers comes from a client built against its spec, not from the docs themselves.

## The short answer

Build a small publisher of our own, `tools/substack.py`, on top of the open-source python-substack library (MIT, maintained, last commit 3 Dec). It talks to the same internal endpoints the Substack editor uses, so it can do everything the ft-substack-publish skill does by hand: title, subtitle, H2s, block quotes, YouTube and Spotify players, images with alt text and captions, the social-preview image, tags, SEO title, description and slug, audience, email on or off, and scheduling. It runs from a cloud session or a routine with no browser and no human at a keyboard.

The cost is risk, not money. Substack has no official way to create posts, its terms bar reverse engineering and "processes that run while you are not logged into Substack", and the session cookie we'd use expires (about 90 days, per one maintainer). We keep that risk small by acting like one careful editor: one post a day, drafts by default, schedule only after a check, never a bulk action.

## What the publish step has to do today

From skills/ft-substack-publish: title, subtitle, author (Akshay Datt), body with H2s and block quotes, YouTube embed near the top, Spotify episode player plus an Apple and Amazon "Listen on" line, guest and company links, infographics with alt text and captions, the 1260 x 900 social-preview thumbnail, SEO title, SEO description, slug (fixed after first publish), 1 to 3 tags, audience Everyone, email only for the weekly episode, then a stop at Publish. Decision 758 adds a calendar: an FT article on release day + 1 and one feature on every other day, so the step now runs almost daily.

One thing turned up while checking live posts: the five newest posts on founderthesis.com (1 to 7 Dec) all have an empty SEO title and SEO description. The by-hand settings step is being skipped or isn't saving. A script that sets every field on every post fixes that as a side effect.

## The options compared

| # | Option | Automates end to end | Stays manual | Main risk | Build effort | Running cost |
|---|---|---|---|---|---|---|
| 1a | conorbronsdon/substack-mcp (npm, MIT, 52 stars, active) | Rich drafts, images, Notes, analytics | Publishing and scheduling long-form posts: it is draft-only by design. No Spotify player, no SEO fields found in the code | Cookie auth, unofficial API | Low to install | Free |
| 1b | ma2za/python-substack (PyPI, MIT, 185 stars, active; ships an MCP server) | Draft from Markdown, image upload with alt text and caption, block quotes, headings, tags, SEO title and description, slug, schedule, unschedule, publish with email on or off | No Spotify player node, no social-preview image call, YouTube only through the low-level builder | Cookie auth, unofficial API | Low to install, small additions needed | Free |
| 1c | Other MCP servers (marcomoauro, ty13r, nanameru, jakub-k-slys gateway, IgnazioDS, others) | Varying subsets of the above | Varies | Smaller or stale projects; nanameru also calls a third-party image service (fal.run); hosted ones (cotlet.dev, apisubstack.com, PublishPort, Narrareach) would hold our session cookie on their servers | Low | Free to paid |
| 2 | Call the unofficial API directly ourselves | Everything the editor does | Nothing, once built | Same as 1, plus we own every fix | Medium | Free |
| 3 | Official routes | Publisher API: read posts, post stats, subscriber counts, subscriber import. Developer API: public profile data. Importer: pulls an archive from another platform's URL | Creating, scheduling and publishing posts: no official route does it. There's no post-by-email | None (sanctioned) | None | Free |
| 4 | Our own `tools/substack.py` on python-substack (recommended) | Everything in the skill: all fields, both players, cover image, schedule, email setting | Picking the title (already Ranjita's), the first live check of each new post type | Cookie expiry and endpoint drift (caught by a daily read check); ToS breach if Substack enforces it | About 2 to 3 days of CTO work plus a test day | Free; Akshay refreshes a cookie every 2 to 3 months |
| 5 | Move to Ghost (or WordPress, or Beehiiv) | Ghost: full official Admin API for posts, scheduling, email. Beehiiv: create-post API only on Max or Enterprise plans, still beta | The move itself: redirects for every /p/ URL, subscriber import, theme, email setup | SEO loss on a site with about 300k monthly search impressions if any redirect is missed; Substack app and network discovery lost; Notes and recommendations lost | 2 to 4 weeks plus a risky cutover | Ghost hosting and email, a monthly fee instead of free |
| 6 | Playwright in a cloud container with a stored session | Same as today, without a person at the browser | Breaks whenever the editor UI changes | Same cookie and ToS risk as 2 and 4, plus UI breakage; bot checks on a headless login | Medium, ongoing fixes | Free, slow runs |

## Notes behind the table

**1. Existing MCP servers.** I cloned and read the seven most relevant. All of them use the same unofficial endpoints and a browser session cookie; none uses an official write API, because there isn't one. The two worth considering are python-substack and conorbronsdon's server. Conor's deliberately cannot publish or schedule long-form posts, which rules it out for the calendar. python-substack has the right safety shape: `drafts create` never publishes, and publish, schedule and delete each need an explicit flag. Its only outbound host is substack.com. Neither has telemetry or a third-party call. Gaps for us: no Spotify node, no call to set the social-preview image, no SEO fields beyond title, description and slug. Those are small additions on the same endpoints.

**2. The unofficial API.** From python-substack's code, on `https://thepodium.substack.com/api/v1` (founderthesis.com's Substack subdomain is `thepodium`):
- `POST /drafts` creates a draft (title, subtitle, bylines, ProseMirror body, audience).
- `PUT /drafts/{id}` sets fields: `search_engine_title`, `search_engine_description`, `slug`, `draft_section_id`, and by the same route the cover image and other settings.
- `POST /image` uploads an image (base64) and returns a Substack CDN URL.
- `POST /publication/post-tag` and `POST /post/{id}/tag/{tag}` create and apply tags.
- `GET /drafts/{id}/prepublish` runs Substack's own pre-publish checks.
- `POST /drafts/{id}/publish` with `send` true or false publishes now, emailing or not.
- `POST /drafts/{id}/scheduled_release` with `trigger_at` schedules; `DELETE` on the same path unschedules.
- `GET /publication/embed?url=` resolves an embed's metadata.

Our own live posts show the two embed nodes we need: `youtube2` (attrs `videoId`, `startTime`, `endTime`) and `spotify2` (attrs `url`, `image`, `title`, `subtitle`, `description`, `belowTheFold`, `noScroll`, `isVideo`). The public post JSON also shows the fields we must set: `cover_image`, `search_engine_title`, `search_engine_description`, `slug`, `postTags`, `audience`, `publishedBylines`.

Auth is a session cookie: `substack.sid` for substack.com and the `*.substack.com` host, or `connect.sid` for a custom domain. Conor's README puts the lifetime at about 90 days; a third-party guide says 2 to 4 weeks. Either way it expires, and the fix is a fresh copy from a logged-in browser. A password login also exists in the library, but Substack often answers it with a captcha or magic link, so it's not reliable unattended.

ToS: Substack's Terms of Use (updated 6 Oct 2026) bar reverse engineering and "any processes that run or are activated while you are not logged into Substack". A script using Akshay's own session on his own publication is the gray zone many writers live in (hundreds of stars across these projects), but it's not sanctioned. I found no report of an account banned for posting through these libraries; the realistic risk is that Substack changes an endpoint or adds a bot check without notice.

**3. Official options.** Three exist, none publishes:
- The Publisher API (key from the publication dashboard, where enabled) covers reading posts, post stats, subscriber counts, subscriber lookup and import. The client synced to its spec on 25 Nov has no post-create call. Worth adding later, read-only, for stats in the morning brief.
- The Developer API (terms of 8 Jan 2026) is approval-gated and returns public creator profile data.
- The importer (Settings, Import) pulls posts from another platform's URL or RSS feed. It's a one-time archive tool, not a daily channel, and gives no control over embeds, SEO fields or scheduling.

**5. Moving platforms.** Ghost is the only move that gives a real, official publishing API with scheduling and email. Ghost's own Substack migrator brings posts and free subscribers; paid members need their Stripe IDs. The trap is URLs: Substack posts live at `/p/<slug>`, and Ghost uses `/p/` for previews, so every old URL needs a redirect rule or it 404s. With about 300k monthly search impressions and 40% of traffic from Google, a slip there costs more than the editor ever will. We'd also lose Substack's app, Notes, recommendations and network discovery. Beehiiv's create-post API is beta and on Max or Enterprise plans only. WordPress has a solid REST API but means running a site and a separate email tool. Not worth it to fix a publishing step.

**5b. Strapi (looked at 9 Dec, Akshay's ask).** Strapi is a headless CMS: it stores and serves content, and since 5.47 it has a free, built-in, official MCP server (create, update, publish, unpublish, authenticated with an Admin token). On the publishing step alone it's the cleanest fit of anything here. But it's only the back end of a site. To replace founderthesis.com we'd also have to build and host:
- a public website (e.g. Next.js) with the article layout, SEO tags, sitemap, RSS feed (Zoya's feature match reads it) and a 301 for every old /p/ URL;
- the newsletter: subscriber signup, double opt-in, unsubscribe, the email template and a sending service (Brevo, Resend or similar). Strapi has no newsletter; the community newsletter plugins are small, and the most cited one is archived;
- hosting for Strapi (Strapi Cloud's free plan ended in Aug 2026, paid plans now) plus the front end, a database, backups and upgrades.

So Strapi is option 5 with more build: everything Ghost does out of the box (site, members, email, an official API), we'd write and run ourselves, with the same SEO and URL risk on cutover and the same loss of Substack's app and network. Verdict: technically feasible, wrong trade for us. A few weeks of build and a site to maintain forever, to fix a step a 2 to 3 day script fixes. If we ever leave Substack, Ghost beats Strapi, because the newsletter half comes built in. Strapi only makes sense if founderthesis.com became a custom product site (guest database pages, search, member features) rather than a newsletter.

**6. Playwright with a stored session.** It uses the same cookie and carries the same ToS exposure as 4, but it also breaks whenever Substack redesigns the editor, and a headless browser is likelier to trip a bot check than plain API calls. It's slower and less reliable than 4, so its only advantage is that it mimics a human more closely. Not worth it.

## Recommendation: option 4

A small, owned script on python-substack, called the same way routines call bos.py. Why:
- It's the only option that covers every field in the skill, including the schedule the calendar (decision 758) needs, without moving the site.
- python-substack already handles the hard parts (Markdown to Substack's editor format, image upload, alt text, captions, tags, schedule) and has the draft-first safety model we want. We add the three missing pieces and keep the ProseMirror format in one place we control.
- One script, called from a routine or a chat, fits our own rules: one writer, read-back after every write, and a report line, the same as bos.py.
- No third party holds the cookie, and we pay nothing.

Why not just plug in an MCP server: an MCP needs a connector or a local process in every session, while a script in the repo runs in any cloud session and any routine, and can be tested and pinned. If Akshay wants it as an MCP for chat use too, python-substack's own MCP server can sit on the same code later.

Top risk: the session cookie expires or Substack changes an endpoint, and a scheduled article silently doesn't go out. The guard is a daily read check (below) and a read-back of every scheduled post, so a break shows in the morning brief the same day, with the browser skill kept as the fallback.

## Build plan

### What Akshay does once

1. Agree to the approach (unofficial API, his own session, ToS gray zone), and say whether scheduled posts may publish without a human click, or whether Ranjita still clicks Schedule on a draft the script built. My suggestion: drafts only for the first two weeks, then scheduling on.
2. Give a session cookie, once, without pasting it anywhere: logged in to Substack in Chrome on his Mac, open founderthesis.com's dashboard, DevTools, Application, Cookies, copy `substack.sid` for substack.com. He saves it as a network secret on the cloud environment (environment settings, Network secrets) for the hosts `substack.com` and `thepodium.substack.com`, header `Cookie`, value `substack.sid=<value>`. If the Network secrets form won't take a `Cookie` header (the request_credential form only accepts headers ending in key, token or auth), the fallback is an environment variable `SUBSTACK_COOKIE` on that environment, which every session in it can read. It never goes in the repo, data/, Notion, or the Credentials page.
3. Repeat step 2 when the daily check says the session expired (about every 2 to 3 months).

### What the CTO builds

1. `tools/substack.py`, a CLI in bos.py's style (one JSON document out, `{"error": ...}` and exit 2 on failure), with python-substack pinned to an exact version in requirements:
   - `substack check`: one read (`GET /drafts?limit=1`) to prove the session works.
   - `substack draft <article.md> --meta <meta.json>`: builds the post from the ft-substack-article output. The meta file carries title, subtitle, SEO title, SEO description, slug, tags, YouTube URL, Spotify episode URL, thumbnail path, email on or off. Creates the draft, uploads images with alt text and captions, inserts `youtube2` and `spotify2` nodes where the article marks them (Spotify via `GET /publication/embed` for its attrs), uploads the thumbnail and sets it as the cover image, sets the SEO fields, slug, audience Everyone, byline Akshay Datt and tags. Prints the draft id and edit URL.
   - `substack readback <id>`: fetches the draft and checks every field against the meta file, printing what's missing.
   - `substack schedule <id> --at <ISO time> --email on|off`: runs prepublish, sets the email setting, schedules, then reads back the scheduled state.
   - No `publish now` and no `delete` commands. Scheduling is the only way out, so there's always a window to cancel.
2. ft-substack-publish gets a new first path: run `tools/substack.py draft`, then `readback`, then hand the draft link to Ranjita. The browser steps stay in the skill as the fallback when `check` fails.
3. The calendar (decision 758): once Akshay turns scheduling on, the routine that owns Ranjita's publishing calendar runs `schedule` for each article row whose draft is approved, at its Go live date, and writes the draft id and scheduled time on the row. The RSS match in zoya-day.md that sets Published feature stays as it is; it now also proves the scheduled post went out.
4. A morning brief line: `substack check` result, and any scheduled post whose time passed without appearing in the RSS feed, under Broke.
5. A Lessons line in ft-substack-publish and a decision row for the change, per CLAUDE.md.

### How we test safely before anything publishes or emails

1. Offline first: unit tests that build the draft JSON from a real past article (e.g. the Shailesh Dhuri post) and compare its node types and fields with that post's live JSON. No network.
2. One live read: `substack check`, nothing written.
3. One test draft, never published: a copy of an already-live article with the title prefixed "TEST, do not publish" and a throwaway slug. Ranjita opens it in the editor and compares it with the live post side by side: players, images, alt text, cover image, SEO fields, tags, byline. Then she deletes it by hand. Drafts are invisible to readers and send no email, so this step can't reach a subscriber.
4. Two weeks of drafts only: the script builds every real article as a draft, and Ranjita reviews and clicks Schedule herself. Each draft's readback goes in the row's notes.
5. Scheduling on, after Akshay's ok: first with email off on a feature (web only), then one weekly episode with email on, with a human watching the send.

### What stays manual

- Picking the title from the five options (Ranjita, as today).
- The reverse links into two older posts, until a later `update` command exists (editing a published post through this API is possible but riskier; leave it to phase 2).
- Search Console's "Request indexing" after publish.
- Refreshing the cookie every few months.

## Sources

- python-substack: https://github.com/ma2za/python-substack (code read: substack/api.py, mdrender.py, post.py, substack_mcp/mcp_server.py)
- conorbronsdon/substack-mcp: https://github.com/conorbronsdon/substack-mcp
- substack-publisher-mcp (Publisher API client): https://github.com/dkships/substack-publisher-mcp
- Other servers read: marcomoauro/substack-mcp, ty13r/substack-mcp-plus, nanameru/substack-mcp, jakub-k-slys/substack-gateway-oss (all on GitHub)
- Substack Terms of Use (6 Oct 2026): https://substack.com/tos
- Substack Developer API terms (8 Jan 2026): https://substack.com/api-tos
- Substack importer help: https://support.substack.com/hc/en-us/articles/360037830351
- Ghost Substack migration: https://docs.ghost.org/migration/substack
- Ghost Admin API, creating a post: https://docs.ghost.org/admin-api/posts/creating-a-post
- Beehiiv create-post endpoint: https://www.beehiiv.com/support/article/36759164012439-using-the-send-api-and-create-post-endpoint
- Live founderthesis.com post JSON (public): /api/v1/archive and /api/v1/posts/how-shailesh-dhuri-moved-decimal
