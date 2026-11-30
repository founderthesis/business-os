#!/usr/bin/env python3
"""Lint a Founder Thesis Substack article before hand-over.

Usage: python3 scripts/lint_article.py article.md

The file starts with the Publish settings block (KEY: value lines, then a line
containing only ---), followed by the article body in Markdown. See
"Output format" in SKILL.md for the exact block.

Prints PASS, WARN or FAIL per check. Exit code 1 if any FAIL.
Standard library only.
"""
import re
import sys

TAXONOMY = {
    "Fintech", "D2C", "SaaS", "Deeptech", "Healthtech", "Edtech",
    "Consumer Internet", "Mobility & EV", "ClimateTech", "VC & Investing",
}
BANNED = ["delve", "leverage", "unlock", "robust", "seamless"]
# a slug must not end on one of these (it means the slug was cut off mid-phrase)
DANGLING = {
    "the", "a", "an", "of", "to", "and", "or", "that", "why", "how", "for", "in",
    "on", "with", "became", "by", "from", "is", "at", "as", "what", "who", "when",
    "smaller", "bigger",
}
WORDS = {  # TYPE -> (min, max) body words
    "episode": (1200, 2500),
    "feature": (600, 900),
    "newsjack": (900, 1500),
}
MIN_INTERNAL = {"episode": 3, "feature": 2, "newsjack": 3}
MAX_QUOTES = {"episode": 5, "feature": 3, "newsjack": 4}

results = []


def rec(level, msg):
    results.append((level, msg))


def slugify(text):
    return re.sub(r"[^a-z0-9]+", "-", text.lower()).strip("-")


def parse(path):
    raw = open(path, encoding="utf-8").read()
    if "\n---" not in raw:
        sys.exit("FAIL: no settings block. Expected KEY: value lines, then a line with only ---")
    head, body = re.split(r"\n---[ \t]*\n", raw, maxsplit=1)
    settings, current = {}, None
    for line in head.splitlines():
        m = re.match(r"^([A-Z_0-9]+):\s*(.*)$", line)
        if m:
            current = m.group(1)
            settings[current] = m.group(2).strip()
        elif current and line.strip().startswith("- "):
            settings[current] = (settings[current] + "\n" + line.strip()).strip()
    return settings, body


def split_sources(body):
    m = re.search(r"^#{1,4}\s*Sources?\s*$", body, re.M | re.I)
    if not m:
        return body, ""
    return body[: m.start()], body[m.start():]


def words(text):
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"https?://\S+", " ", text)
    return re.findall(r"[A-Za-z0-9₹$%][\w.,'’%$₹-]*", text)


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    s, body = parse(sys.argv[1])
    main_body, sources = split_sources(body)
    typ = s.get("TYPE", "episode").strip().lower()
    founder, company = s.get("FOUNDER", ""), s.get("COMPANY", "")

    # required fields
    for k in ["FOUNDER", "COMPANY", "TYPE", "SLUG", "SEO_TITLE", "SEO_DESCRIPTION", "TAGS"]:
        if not s.get(k):
            rec("FAIL", f"settings: {k} is missing")
    if typ not in WORDS:
        rec("FAIL", f"settings: TYPE must be episode, feature or newsjack (got '{typ}')")
        typ = "episode"
    surname = founder.split()[-1].lower() if founder else ""

    # slug
    slug = s.get("SLUG", "")
    if slug:
        if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", slug):
            rec("FAIL", "slug: use lowercase letters, digits and hyphens only")
        elif slug.split("-")[-1] in DANGLING:
            rec("FAIL", f"slug: ends mid-phrase on '{slug.split('-')[-1]}'")
        else:
            rec("PASS", "slug: well formed")
        if len(slug) > 75:
            rec("WARN", f"slug: {len(slug)} characters, aim for 75 or fewer")
        if surname and surname not in slug:
            rec("FAIL", f"slug: does not contain the founder surname '{surname}'")
        if company and slugify(company).split("-")[0] not in slug:
            rec("FAIL", f"slug: does not contain the company '{company}'")
        body_words = set(re.findall(r"[a-z]+", body.lower()))
        fused = [t for t in slug.split("-")
                 if t.endswith("s") and t[:-1] in body_words and t not in body_words]
        if fused:
            rec("WARN", f"slug: possessive fused into a word: {', '.join(fused)}")

    # SEO title
    t = s.get("SEO_TITLE", "")
    if t:
        if len(t) > 60:
            rec("FAIL", f"SEO title: {len(t)} characters, limit 60")
        else:
            rec("PASS", f"SEO title: {len(t)} characters")
        if surname and surname not in t.lower():
            rec("FAIL", "SEO title: founder surname missing")
        if company and company.lower() not in t.lower():
            rec("FAIL", "SEO title: company name missing")
        if "|" in t:
            rec("FAIL", "SEO title: do not use the old 'Title | Company' pipe format")

    # SEO description
    d = s.get("SEO_DESCRIPTION", "")
    if d:
        n = len(d)
        if n > 160 or n < 130:
            rec("FAIL", f"SEO description: {n} characters, need 150 to 160 (130 absolute minimum)")
        elif n < 150:
            rec("WARN", f"SEO description: {n} characters, aim for 150 to 160")
        else:
            rec("PASS", f"SEO description: {n} characters")
        if not re.search(r"\d", d):
            rec("WARN", "SEO description: no number in it")

    # tags
    tags = [x.strip() for x in s.get("TAGS", "").split(",") if x.strip()]
    if not 1 <= len(tags) <= 3:
        rec("FAIL", f"tags: need 1 to 3, found {len(tags)}")
    bad = [x for x in tags if x not in TAXONOMY]
    if bad:
        rec("FAIL", f"tags: not in the fixed taxonomy: {', '.join(bad)}")
    elif tags:
        rec("PASS", f"tags: {', '.join(tags)}")

    # length
    n = len(words(main_body))
    lo, hi = WORDS[typ]
    if n < lo or n > hi:
        rec("FAIL", f"length: {n} words, {typ} range is {lo} to {hi}")
    else:
        rec("PASS", f"length: {n} words")

    # keyword placement
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", main_body)
    first100 = " ".join(plain.split()[:100]).lower()
    if surname and surname in first100 and company.lower() in first100:
        rec("PASS", "opening: founder and company are in the first 100 words")
    else:
        rec("FAIL", "opening: founder and company must both be in the first 100 words")
    first200 = " ".join(plain.split()[:200])
    if re.search(r"(₹|\$|Rs\.?\s?)\s?\d|\d[\d,.]*\s?(crore|lakh|million|billion|%|cr\b)", first200, re.I):
        rec("PASS", "opening: a hard number is in the first 200 words")
    else:
        rec("FAIL", "opening: no hard number in the first 200 words")
    h2 = re.findall(r"^##\s+(.+)$", main_body, re.M)
    if len(h2) < (3 if typ == "feature" else 4):
        rec("FAIL", f"headings: only {len(h2)} H2 headings")
    if not any((surname and surname in h.lower()) or (company and company.lower() in h.lower()) for h in h2):
        rec("FAIL", "headings: no H2 names the founder or the company")
    else:
        rec("PASS", f"headings: {len(h2)} H2s, at least one names the entity")
    if any(h.strip().endswith("?") for h in h2):
        rec("WARN", "headings: a question heading is present (house rule is plain editorial headings)")

    # links
    links = re.findall(r"\[[^\]]*\]\((https?://[^)\s]+)", body)
    internal = {u for u in links if "founderthesis.com/p/" in u}
    need = MIN_INTERNAL[typ]
    if len(internal) < need:
        rec("FAIL", f"internal links: {len(internal)}, need {need}")
    else:
        rec("PASS", f"internal links: {len(internal)}")
    ext_main = [u for u in re.findall(r"\[[^\]]*\]\((https?://[^)\s]+)", main_body) if "founderthesis.com" not in u]
    if not any("linkedin.com" in u for u in ext_main):
        rec("WARN", "links: no LinkedIn link to the founder on first mention")

    # sources
    if not sources:
        rec("FAIL", "sources: no Sources section")
    else:
        src_links = re.findall(r"\]\((https?://[^)\s]+)", sources)
        lines = [l for l in sources.splitlines()[1:] if l.strip()]
        if len(src_links) < 3:
            rec("FAIL", f"sources: only {len(src_links)} linked sources, need 3 or more")
        unlinked = [l for l in lines if "http" not in l and not l.lstrip().startswith("#")]
        if unlinked:
            rec("WARN", f"sources: {len(unlinked)} line(s) have no link, e.g. '{unlinked[0][:70]}'")
        if re.search(r"dossier|internal|transcript only", sources, re.I):
            rec("FAIL", "sources: cites an internal document (dossier or transcript); cite the episode instead")

    # quotes
    quotes = len(re.findall(r"^>\s+\S", main_body, re.M))
    lo_q = 2 if typ == "episode" else 0
    if quotes < lo_q or quotes > MAX_QUOTES[typ]:
        rec("FAIL", f"quotes: {quotes} block quotes, expected {lo_q} to {MAX_QUOTES[typ]}")
    else:
        rec("PASS", f"quotes: {quotes}")

    # images
    imgs = re.findall(r"!\[([^\]]*)\]\([^)]*\)", body)
    if any(not a.strip() for a in imgs):
        rec("FAIL", "images: an image has empty alt text")
    elif imgs:
        rec("PASS", f"images: {len(imgs)} with alt text")
    alts = [k for k in s if k.startswith("ALT_TEXT_")]
    if typ == "episode" and not imgs and not alts:
        rec("WARN", "images: no infographic (fine if the data did not warrant one)")

    # fact gaps stated
    low = main_body.lower()
    for label, pat in [
        ("revenue", r"revenue|turnover|sales"),
        ("funding", r"raised|funding|bootstrapped|funded|investors?"),
        ("valuation", r"valuation|valued|market cap"),
    ]:
        if not re.search(pat, low) and not re.search(r"undisclosed|not disclosed|hasn.t (disclosed|shared)", low):
            rec("WARN", f"gaps: nothing on {label}; give a sourced figure or say it is undisclosed")

    # reverse links
    rl = [l for l in s.get("REVERSE_LINKS", "").splitlines() if l.strip().startswith("-") and "|" in l]
    if len(rl) < 2:
        rec("FAIL", f"reverse links: {len(rl)} named, need 2 (older-slug | exact sentence)")
    else:
        rec("PASS", f"reverse links: {len(rl)} named")

    # house style
    if "—" in body or "—" in "".join(s.values()):
        rec("FAIL", "style: em dash found")
    for w in BANNED:
        if re.search(r"\b%s" % w, low):
            rec("FAIL", f"style: banned word '{w}'")
    if re.search(r"\bit['’]s not [^.]{3,60}, it['’]s\b", low):
        rec("FAIL", "style: 'it's not X, it's Y' construction")

    order = {"FAIL": 0, "WARN": 1, "PASS": 2}
    for lvl, msg in sorted(results, key=lambda r: order[r[0]]):
        print(f"{lvl:4}  {msg}")
    fails = sum(1 for r in results if r[0] == "FAIL")
    warns = sum(1 for r in results if r[0] == "WARN")
    print(f"\n{fails} FAIL, {warns} WARN, {len(results) - fails - warns} PASS")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
