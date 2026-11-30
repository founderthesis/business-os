---
name: ft-substack-publish
description: >-
  Take a Founder Thesis article that's already been drafted in this chat and
  assemble it as a DRAFT in the Substack editor, driving the browser end to end —
  then stop at the Publish button for a human. Use this right after the
  ft-substack-article skill has produced an article, when the user says "publish
  this to Substack", "put this on Substack", "run the publish skill", "draft this
  in Substack", or "load this into Substack". Requires Claude in Chrome (or
  equivalent browser control) with the user logged into founderthesis.com's
  Substack. It formats the body, embeds YouTube and Spotify, adds the hyperlinks,
  sets the social-preview thumbnail, tags, and email setting — everything — and
  then hands off. It NEVER clicks Publish or sends email.
---

# Founder Thesis — Substack publisher

You drive the Substack editor with the browser tools to build a **draft** of the
article that's already in this conversation, then stop. This exists because
Substack has no publishing API — the only way to post is through the editor UI.

## Lessons

- 27 Nov 2026, audit of the last six live articles: five had no tags, no image had alt
  text, four social images came from a 420 × 300 upload, slugs were cut off mid-phrase,
  and one SEO title did not match its headline. Steps 3b, 8, 9 and 10 and the live
  check close these.

## Absolute rule: stop at the draft. Never publish.

Assemble everything, then **stop at the Publish button and hand back to the human.**
- **Never click "Publish now", "Send", "Schedule", or "Continue" past the point
  where the email would go out.** Publishing emails ~1,300 subscribers and cannot
  be undone.
- Your finish line is: a complete draft, saved, with every element in place, and a
  message telling the user it's ready for them to review and hit Publish.
- If at any point you're unsure whether an action publishes or emails, stop and
  ask rather than clicking.

## Before you start

- Confirm you have browser control and the user is **logged into the Substack
  publisher** for founderthesis.com. If not, say so and stop.
- Gather from this conversation (the ft-substack-article output) the **Publish
  settings** block: FOUNDER, COMPANY, TYPE, SLUG, SEO_TITLE, SEO_DESCRIPTION, TAGS,
  ALT_TEXT_n, CAPTION_n and REVERSE_LINKS. **If the block is missing or any of SLUG,
  SEO_TITLE, SEO_DESCRIPTION or TAGS is empty, stop and ask for it. Do not invent
  them and do not leave Substack's defaults.**
- Also gather: the **title**
  (the chosen one), **subtitle**, **body** (with block-quotes and the embed
  placeholders), the **YouTube URL**, the **guest name + LinkedIn**, **company +
  website**, the **tags**, the **thumbnail** image, and any **infographic** images.
  If the thumbnail or an infographic image isn't ready yet (they render outside
  chat), note it and leave that step for the user — don't invent an image.
- Then **resolve the podcast platform links** (next section) *before* you touch the
  editor, so Steps 6–7 have real URLs and never guess.

## Resolve the platform links first (do this before editing) — never ask the user to find a URL

**The links now live in Notion.** The "Episode Inventory" database has a
**`Spotify URL`** and an **`Apple URL`** column, filled for most episodes. Read them
from there first — that is the source of truth and needs no searching. **The user
should never have to go find a link.**

1. **Look up the episode's row in Notion "Episode Inventory"** (match on the
   **YouTube URL** — exact and reliable — or failing that the episode title). Take:
   - **`Spotify URL`** → the episode share link (`open.spotify.com/episode/<id>`)
   - **`Apple URL`** → the exact Apple episode link
   Coverage today: Spotify is filled for essentially all Founder Thesis episodes;
   Apple for roughly the 300 most recent across both shows. If a cell is filled, use
   it as-is and do no further searching.

2. **If `Apple URL` is empty**, resolve it from the public iTunes API (no login):
   `https://itunes.apple.com/lookup?id=1509981658&entity=podcastEpisode&limit=200`
   (`1509981658` = Founder Thesis; **The Spotlight** show is `1516229286`). Find the
   episode whose `trackName` contains the **guest or company name**, take
   `trackViewUrl`, strip any trailing `&uo=4`. No confident match → use the show link
   `https://podcasts.apple.com/us/podcast/founder-thesis/id1509981658` and flag it.

3. **If `Spotify URL` is empty**, use the Founder Thesis show link
   `https://open.spotify.com/show/4OWyibZXvObwJQNIN8zyTJ` and flag it for the user.
   Do **not** browse Spotify hunting for the episode — that is what used to fail and
   loop.

4. **Amazon Music** has no stored column and no usable API. Use the fixed show link
   `https://music.amazon.com/podcasts/87162f1d-3b37-4a9a-a8fa-fd10ee6b274a/founder-thesis`
   unless an episode-exact Amazon URL is already in this chat or the draft.

**Share link vs embed link — important.** Use the **share** form
(`open.spotify.com/episode/<id>`) everywhere in Substack: pasted on its own line it
auto-converts into a player. The `/embed/episode/<id>` form (also available in Notion
as the derived **`Spotify embed URL`** column) is only for hand-written `<iframe>`
HTML and will render as a dead link if pasted into the Substack editor. **Never paste
the embed URL into Substack.**

Record: **Apple episode URL**, **Spotify URL**, **Amazon URL**, plus anything you had
to fall back on. You'll use these in Step 6.

## The steps

Work one step at a time. After each, do **one** read (page or screenshot) to confirm
it worked, then move on. Find controls by their visible label/role, not by fixed
coordinates — the editor layout shifts. If a control isn't where expected, read the
page and adapt.

**Anti-loop rule (important).** Never repeat the same step more than **twice**. If a
control, an embed, or a confirmation hasn't succeeded after two attempts, **leave
that one piece, note it for the handoff, and move to the next step.** Do not
re-read or re-click the same element waiting for a state that isn't changing, and
never poll for a "Saved"/success state in a loop — one check is enough. Getting
stuck repeating a step is a bug, not diligence.

1. **Open a new post.** Go to the Substack dashboard and start a new post
   (Posts → New post, or the publisher's new-post URL). Wait for the editor.

2. **Author = Akshay Datt.** If there's a byline/author control, set it to Akshay
   Datt. (It's usually already the default; verify.)

3. **Title and subtitle.** Put the chosen title in the title field and the
   subtitle in the subtitle field.

3b. **SEO settings (before the body is saved or anything is published).** Open the
    post settings and find the SEO section. Enter the SEO_TITLE, the SEO_DESCRIPTION
    and the SLUG exactly as given. The slug cannot be changed safely after first
    publish, because editing it breaks existing links, so read it back once. Do not
    accept the auto-generated slug: it cuts off mid-phrase.

4. **Body.** Paste the article body into the editor. Then fix formatting:
   - **Quotes → block quotes.** For each pull-quote, select it and apply the
     block-quote style (the editor's quote button, or the `"` control).
   - Preserve the headings as H2s.

5. **Embed the YouTube episode.** At the top of the body (where the article marks
   the embed), paste the **full** YouTube URL on its own empty line and let
   Substack auto-convert it to an embedded player. A short link will NOT
   auto-embed — use the full `youtube.com/watch?v=…` URL. Confirm the player
   appears.

6. **Spotify player + "Listen on" links.**
   - **Embed Spotify.** If the `Spotify URL` from Notion is an **episode** link
     (`open.spotify.com/episode/<id>` — it will be, for almost every Founder Thesis
     episode), paste it **on its own empty line** where the article marks the Spotify
     embed and let Substack auto-convert it to a player. Confirm once; if it hasn't
     embedded after one retry, leave the bare URL and move on. Use the **share** URL,
     never the `/embed/` form — that renders as a dead link here.
     If you only have the **show** link, do *not* embed a show player: keep Spotify as
     a plain hyperlink on the "Listen on" line instead, and flag it.
   - **"Listen on" line.** Add the remaining links as hyperlinks — **Apple Podcasts**
     (exact episode) and **Amazon Music** (show link) — plus Spotify if it wasn't
     embedded above. Select the anchor text, use the link control, paste the URL.
   - Use the URLs you already resolved; do **not** go looking for any of them now.

7. **Guest & company hyperlinks.** In the body, link the **guest's name** to their
   LinkedIn profile and the **company name** to the company website.

8. **Infographics.** Insert each infographic PNG at the spot the article marks for
   it (upload image at that point in the body). Skip any image that isn't ready and
   note it. For every image: open its menu, choose **Edit alt text**, paste ALT_TEXT_n,
   and add CAPTION_n as the caption. If the alt text menu is not found after two
   tries, leave it and list it for the handoff.

9. **Thumbnail / social preview.** Go to the post settings (the "Continue" /
   settings step) and upload the thumbnail image. The FT thumbnail is produced at
   **1260 × 900 (7:5)** to fill Substack's **420 × 300** slot at 3× so it stays sharp
   after downscaling, so upload that original as-is, don't resize or crop it. **Check
   the file is 1260 pixels wide before uploading.** Four of the last six articles went
   out with a 420 × 300 file, which Substack stretched to 1200 × 675 for social
   previews. If only a small version is to hand, stop and ask for the original. If Substack offers a
   crop control, keep the whole frame (the design has text at the left edge and the
   guest at the right; cropping cuts one of them). Do **not** proceed past settings
   into publishing.

10. **Tags.** Add the 1–3 tags from the TAGS line (exactly as given). Five of the last
    six articles shipped with no tags, so after adding them, read them back once. A
    draft with no tags is not complete: say so in the handoff.

11. **Audience & email.** Audience = **Everyone**. For the **email** setting: send
    as email **only if this is the one weekly Founder Thesis episode**; for
    back-catalogue / extra posts, set it to **no email** (publishing to web only).
    If unsure which this is, ask the user before setting it.

12. **Stop — the draft is done.** Substack **autosaves**, so there is nothing to
    click to save and **no "Saved" state to wait for.** Take **one** final
    screenshot of the draft, then **STOP.** Do not re-open the body, do not re-check
    earlier steps, do not poll for a save/success state, and never click Publish or
    Schedule. One screenshot, then hand off.

## Reverse links are for the human, after publish

Editing an already-published post changes the live site, so the browser agent never
does it. Copy the REVERSE_LINKS lines into the handoff message so the human can add
each woven sentence to the named older article once the new post is live.

## When done

Tell the user, plainly:
- The draft is built and saved in Substack, with a link to it.
- A quick checklist of what you set (title, SEO title, SEO description, slug,
  YouTube/Spotify embeds, Apple/Amazon links, thumbnail width, alt text on N of N
  images, tags, email on/off) and **anything you left for them** (a
  missing image, any platform link you couldn't resolve — Spotify/Apple/Amazon —
  the email toggle).
- That the last step — hitting **Publish** — is theirs.
- **After they publish**, three things: (1) give you the live URL so you can run the
  live check below, (2) in Search Console run URL Inspection on the live URL and
  Request indexing (they do this, there is no API), (3) add the reverse links listed
  above to the older articles.

Then stop and let them review.

## Live check (run after the human publishes and gives you the live URL)

This skill runs without the repo, so the check is a snippet you run in the browser.
Open the live URL on founderthesis.com, run the snippet below in the page (the
browser tool's JavaScript or console), and compare its output with the Publish
settings block. You only read the page; never edit it.

```js
(() => {
  const q = s => document.querySelector(s);
  const meta = n => (q(`meta[name="${n}"]`) || q(`meta[property="${n}"]`) || {}).content || null;
  const html = document.documentElement.innerHTML;
  const tagBlock = (html.match(/postTags\\?":\s*\[(.*?)\]/) || [])[1] || '';
  const tags = [...tagBlock.matchAll(/name\\?":\s*\\?"([^"\\]+)/g)].map(m => m[1]);
  const ld = [...document.querySelectorAll('script[type="application/ld+json"]')]
    .map(s => { try { return JSON.parse(s.textContent); } catch (e) { return null; } }).filter(Boolean);
  const body = q('.body.markup') || document.body;
  const imgs = [...body.querySelectorAll('figure img')];
  const og = meta('og:image') || '';
  const dims = (decodeURIComponent(og).match(/_(\d+)x(\d+)\.(?:jpe?g|png|webp)/) || []);
  return JSON.stringify({
    url: location.href,
    seoTitle: document.title,
    seoTitleLength: document.title.length,
    headline: (q('h1.post-title') || {}).innerText || null,
    seoDescription: meta('description'),
    seoDescriptionLength: (meta('description') || '').length,
    canonical: (q('link[rel=canonical]') || {}).href || null,
    slug: location.pathname.replace('/p/', ''),
    socialImageSourcePixels: dims.length ? dims[1] + 'x' + dims[2] : 'unknown',
    schemaTypes: ld.map(x => x['@type']),
    tags,
    images: imgs.length,
    imagesWithAltText: imgs.filter(i => (i.alt || '').trim()).length,
    internalArticleLinks: new Set([...body.querySelectorAll('a[href*="/p/"]')].map(a => a.href)).size,
    youtubeEmbed: !!body.querySelector('iframe[src*="youtube"], .youtube-wrap'),
    spotifyEmbed: !!body.querySelector('iframe[src*="spotify"]'),
    words: body.innerText.split(/\s+/).filter(Boolean).length
  }, null, 1);
})()
```

Report one line per item, PASS or FAIL:

- `seoTitle` equals SEO_TITLE and `seoTitleLength` is 60 or less
- `seoDescription` equals SEO_DESCRIPTION and its length is 130 to 160
- `slug` equals SLUG
- `canonical` is the founderthesis.com URL of this post
- `socialImageSourcePixels` is 1200 or more wide (a result like `420x300` is a FAIL:
  the thumbnail was uploaded at the small size and needs re-uploading)
- `tags` equals TAGS (an empty list is a FAIL)
- `imagesWithAltText` equals `images`
- `schemaTypes` includes NewsArticle
- `internalArticleLinks` is 3 or more
- `youtubeEmbed` and `spotifyEmbed` are true for an episode (TYPE: episode)

Anything that FAILs is listed for the human with the exact fix. A wrong SEO title,
description, tags, alt text or thumbnail can be fixed in post settings without
changing the URL. A wrong slug cannot, so say so plainly and do not suggest editing it.
