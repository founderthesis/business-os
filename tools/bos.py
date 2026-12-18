#!/usr/bin/env python3
"""bos.py: Zoya's direct line to Notion, MCP Emails and Blueticks (decision 725).

Unattended runs call these services through their APIs instead of the claude.ai
connectors, so a connector permission reset can't pause them. The keys are
network secrets on the Default cloud environment: the proxy adds them to each
request. This script never sees, prints or stores a key.

Every command prints one JSON document on stdout. A failure prints
{"error": ...} and exits 2.

  notion get <page>                      page with flat properties
  notion body <page>                     page text, one block per line
  notion schema <data_source>            property name -> type
  notion query <data_source> [--filter JSON] [--sorts JSON] [--limit N]
  notion create <data_source> --props JSON [--body TEXT | --markdown MD]
  notion update <page> --props JSON
  notion append <page> --text TEXT | --markdown MD
  notion page <parent_page> --title T --markdown MD   a page inside a page (evals, dossiers, notes)
  notion replace <page> --markdown MD               rewrite a page's body in place (child pages kept)
  notion comment <page> --text TEXT                 a page comment (inline markdown ok)
  Any of --markdown, --body, --text, --props, --filter may be @path to read a file.
  Markdown: # to ###, - / 1. lists (nest with two spaces), - [ ] to-dos, > quotes,
  ``` code, ---, | tables |, !> callout (optional emoji first: !> \u2705 text), ![caption](https://image),
  **bold**, *italic*, `code`, [text](https://url).
  notion search <text> [--limit N]
  notion trash <page>                    move a row to Trash (restorable)

  mail <tool> [JSON]       the MCP Emails tool, same arguments as the connector
                           (inbox_list, email_read, email_compose, draft, ...)

  notion upload <page> (--mail MSG[#i] [--inbox ADDR] | --file PATH) [--prop FILES] [--after TEXT] [--text CAPTION]
                                         put a file on a page (Notion file upload, 20 MB max)

  wa ping
  wa send <chat_id> --text TEXT
  wa messages <chat_id> [--since ISO] [--until ISO] [--limit N] [--query TEXT]
  wa chats [--query TEXT] [--limit N]
  wa participants <chat_id>
  wa get <path>                          any other read (GET /v1/...)

Flat property values (create, update and what get/query return):
  title, text: string; select, status: string or null; multi_select: list;
  number; checkbox: true/false; url, email, phone: string; date: "YYYY-MM-DD",
  an ISO datetime, or {"start": ..., "end": ...}; relation: list of page ids or
  URLs; people: list of user ids. Read-only types (formula, rollup, created_time,
  ...) come back flat on read and are refused on write.
"""
import argparse
import json
import os
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

NOTION = "https://api.notion.com/v1"
NOTION_VERSION = "2025-09-03"
MAIL = "https://mcpemails.com/api/mcp"
WA = "https://api.blueticks.co"

# Mail tools an unattended run may never call (the key refuses delete and
# organize too; this is the second lock). Akshay marks ad@ mail read himself
# (decision 199).
MAIL_BLOCKED = {"email_delete", "email_organize", "email_search_and_move",
                "folder", "automation", "card_automation", "bulk_execute",
                "approval_decide", "signature_set"}

READ_ONLY_TYPES = {"formula", "rollup", "created_time", "created_by",
                   "last_edited_time", "last_edited_by", "unique_id",
                   "verification", "button"}


class Fail(Exception):
    pass


def _ssl():
    ctx = ssl.create_default_context()
    bundle = "/root/.ccr/ca-bundle.crt"
    if os.path.exists(bundle):
        ctx.load_verify_locations(bundle)
    return ctx


_CTX = None


def http(method, url, body=None, headers=None, tries=4):
    global _CTX
    if _CTX is None:
        _CTX = _ssl()
    data = None if body is None else json.dumps(body).encode()
    h = {"Content-Type": "application/json"}
    h.update(headers or {})
    for attempt in range(tries):
        req = urllib.request.Request(url, data=data, method=method, headers=h)
        try:
            with urllib.request.urlopen(req, context=_CTX, timeout=90) as r:
                raw = r.read().decode()
                return r.status, raw
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < tries - 1:
                wait = float(e.headers.get("Retry-After") or 2 ** attempt)
                time.sleep(min(wait, 30))
                continue
            raise Fail(f"{method} {url_path(url)}: HTTP {e.code}: {raw[:400]}")
        except urllib.error.URLError as e:
            if attempt < tries - 1:
                time.sleep(2 ** attempt)
                continue
            raise Fail(f"{method} {url_path(url)}: {e.reason}")
    raise Fail("unreachable")


def url_path(url):
    p = urllib.parse.urlsplit(url)
    return p.netloc + p.path


# ---------------------------------------------------------------- Notion

def nid(s):
    """Page or data source id from an id, a dashed id or a Notion URL."""
    s = s.strip()
    s = s.replace("collection://", "")
    m = re.findall(r"[0-9a-fA-F]{8}-?[0-9a-fA-F]{4}-?[0-9a-fA-F]{4}-?[0-9a-fA-F]{4}-?[0-9a-fA-F]{12}", s)
    if not m:
        raise Fail(f"not a Notion id: {s}")
    h = m[-1].replace("-", "").lower()
    return f"{h[:8]}-{h[8:12]}-{h[12:16]}-{h[16:20]}-{h[20:]}"


# CLAUDE.md: never read or write the Credentials page from any routine.
BLOCKED_IDS = ("e5ccd27acb8b436e82692dcd4210b1a7",)


def notion(method, path, body=None):
    flat_path = path.replace("-", "").lower()
    if any(b in flat_path for b in BLOCKED_IDS):
        raise Fail("blocked: the Credentials data source is never read or written")
    _, raw = http(method, NOTION + path, body, {"Notion-Version": NOTION_VERSION})
    return json.loads(raw) if raw else {}


def plain(rich):
    return "".join(r.get("plain_text", "") for r in rich or [])


def flat(prop):
    """Notion property value -> flat value."""
    t = prop.get("type")
    v = prop.get(t)
    if t in ("title", "rich_text"):
        return plain(v)
    if t in ("select", "status"):
        return v["name"] if v else None
    if t == "multi_select":
        return [o["name"] for o in v]
    if t in ("number", "checkbox", "url", "email", "phone_number",
             "created_time", "last_edited_time"):
        return v
    if t == "date":
        if not v:
            return None
        return v["start"] if not v.get("end") else {"start": v["start"], "end": v["end"]}
    if t == "relation":
        return [r["id"] for r in v]
    if t in ("people",):
        return [p["id"] for p in v]
    if t in ("created_by", "last_edited_by"):
        return v.get("id") if v else None
    if t == "formula":
        return v.get(v.get("type")) if v else None
    if t == "rollup":
        if not v:
            return None
        rt = v.get("type")
        if rt == "array":
            return [flat(x) for x in v["array"]]
        return v.get(rt)
    if t == "unique_id":
        return f"{v.get('prefix') or ''}{'-' if v.get('prefix') else ''}{v.get('number')}" if v else None
    if t == "files":
        return [f.get("name") for f in v]
    return v


def chunks(text, n=1900):
    text = "" if text is None else str(text)
    return [{"type": "text", "text": {"content": text[i:i + n]}} for i in range(0, len(text), n)] or []


def unflat(name, typ, val):
    """Flat value -> Notion property value for a write."""
    if typ in READ_ONLY_TYPES:
        raise Fail(f"'{name}' is a {typ} property and can't be written")
    if typ in ("title", "rich_text"):
        return {typ: chunks(val)}
    if typ in ("select", "status"):
        return {typ: None if val in (None, "") else {"name": str(val)}}
    if typ == "multi_select":
        vals = val if isinstance(val, list) else ([] if val in (None, "") else [val])
        return {typ: [{"name": str(x)} for x in vals]}
    if typ == "number":
        return {typ: None if val in (None, "") else float(val) if "." in str(val) else int(val)}
    if typ == "checkbox":
        return {typ: val in (True, "true", "True", "__YES__", 1, "1", "yes")}
    if typ in ("url", "email", "phone_number"):
        return {typ: val or None}
    if typ == "date":
        if val in (None, ""):
            return {typ: None}
        if isinstance(val, dict):
            return {typ: {k: v for k, v in val.items() if k in ("start", "end", "time_zone") and v}}
        return {typ: {"start": str(val)}}
    if typ == "relation":
        vals = val if isinstance(val, list) else ([] if val in (None, "") else [val])
        return {typ: [{"id": nid(x)} for x in vals]}
    if typ == "people":
        vals = val if isinstance(val, list) else ([] if val in (None, "") else [val])
        return {typ: [{"object": "user", "id": nid(x)} for x in vals]}
    raise Fail(f"'{name}': writing a {typ} property isn't supported")


_SCHEMA = {}


def schema(ds):
    ds = nid(ds)
    if ds not in _SCHEMA:
        d = notion("GET", f"/data_sources/{ds}")
        _SCHEMA[ds] = {k: v["type"] for k, v in d.get("properties", {}).items()}
    return _SCHEMA[ds]


def to_props(ds, flat_props):
    sch = schema(ds)
    out = {}
    for k, v in flat_props.items():
        if k not in sch:
            raise Fail(f"no property '{k}' in data source {nid(ds)}; have: {', '.join(sorted(sch))}")
        out[k] = unflat(k, sch[k], v)
    return out


def flat_page(p):
    return {
        "id": p["id"],
        "url": p.get("url"),
        "last_edited_time": p.get("last_edited_time"),
        "in_trash": p.get("in_trash", p.get("archived", False)),
        "data_source": (p.get("parent") or {}).get("data_source_id"),
        "properties": {k: flat(v) for k, v in (p.get("properties") or {}).items()},
    }


def page_ds(page):
    par = page.get("parent") or {}
    ds = par.get("data_source_id")
    if not ds:
        raise Fail("this page isn't a database row; only its title can change")
    return ds


def text_blocks(text):
    out = []
    for line in (text or "").split("\n"):
        out.append({"object": "block", "type": "paragraph",
                    "paragraph": {"rich_text": chunks(line)}})
    return out


# ---------------------------------------------------------------- Markdown -> blocks

_INLINE = re.compile(r"(\*\*(?P<b>.+?)\*\*|`(?P<c>[^`]+)`|\[(?P<lt>[^\]]+)\]\((?P<lu>https?://[^)\s]+)\)|(?<![\w*])\*(?P<i>[^*\n]+)\*(?![\w*]))")


def rich(text):
    """Inline markdown (**bold**, *italic*, `code`, [text](url)) -> rich_text, 1,900-char chunks."""
    out, pos = [], 0
    def add(t, ann=None, link=None):
        for i in range(0, len(t), 1900):
            r = {"type": "text", "text": {"content": t[i:i + 1900]}}
            if link:
                r["text"]["link"] = {"url": link}
            if ann:
                r["annotations"] = ann
            out.append(r)
    for m in _INLINE.finditer(text or ""):
        if m.start() > pos:
            add(text[pos:m.start()])
        if m.group("b") is not None:
            add(m.group("b"), {"bold": True})
        elif m.group("c") is not None:
            add(m.group("c"), {"code": True})
        elif m.group("lt") is not None:
            add(m.group("lt"), None, m.group("lu"))
        else:
            add(m.group("i"), {"italic": True})
        pos = m.end()
    if pos < len(text or ""):
        add(text[pos:])
    return out


def _cells(line):
    return [c.strip() for c in line.strip().strip("|").split("|")]


def md_blocks(text):
    """Markdown -> Notion blocks: # to ###, - and * lists, 1. lists, [ ] and [x] to-dos,
    > quotes, ``` code, --- dividers, | tables |, and nested list items by two-space indent."""
    lines = (text or "").split("\n")
    out, stack, i = [], [], 0      # stack: (indent, block) for nesting list children
    def put(block, indent=0):
        while stack and stack[-1][0] >= indent:
            stack.pop()
        if stack and indent > 0:
            parent = stack[-1][1]
            parent[parent["type"]].setdefault("children", []).append(block)
        else:
            out.append(block)
        if block["type"] in ("bulleted_list_item", "numbered_list_item", "to_do"):
            stack.append((indent, block))
    def blk(t, txt, **extra):
        return {"object": "block", "type": t, t: dict({"rich_text": rich(txt)}, **extra)}
    while i < len(lines):
        raw = lines[i]
        line = raw.rstrip()
        indent = len(raw) - len(raw.lstrip(" "))
        s = line.strip()
        if s.startswith("```"):
            lang = s[3:].strip() or "plain text"
            body = []
            i += 1
            while i < len(lines) and not lines[i].strip().startswith("```"):
                body.append(lines[i])
                i += 1
            put({"object": "block", "type": "code", "code": {"rich_text": chunks("\n".join(body)), "language": lang}})
            stack.clear()
            i += 1
            continue
        if s.startswith("|") and i + 1 < len(lines) and re.match(r"^\s*\|?\s*:?-{2,}", lines[i + 1]):
            head = _cells(s)
            rows = [head]
            i += 2
            while i < len(lines) and lines[i].strip().startswith("|"):
                rows.append(_cells(lines[i]))
                i += 1
            w = len(head)
            kids = [{"object": "block", "type": "table_row",
                     "table_row": {"cells": [rich(r[k]) if k < len(r) else [] for k in range(w)]}} for r in rows]
            put({"object": "block", "type": "table",
                 "table": {"table_width": w, "has_column_header": True, "has_row_header": False, "children": kids}})
            stack.clear()
            continue
        if not s:
            stack.clear()
            i += 1
            continue
        m = re.match(r"^(#{1,3})\s+(.*)$", s)
        if m:
            put(blk(f"heading_{len(m.group(1))}", m.group(2)))
        elif re.match(r"^(-{3,}|\*{3,})$", s):
            put({"object": "block", "type": "divider", "divider": {}})
        elif re.match(r"^[-*]\s+\[( |x|X)\]\s+", s):
            mm = re.match(r"^[-*]\s+\[( |x|X)\]\s+(.*)$", s)
            put(blk("to_do", mm.group(2), checked=mm.group(1).lower() == "x"), indent)
        elif re.match(r"^[-*]\s+", s):
            put(blk("bulleted_list_item", re.sub(r"^[-*]\s+", "", s)), indent)
        elif re.match(r"^\d+[.)]\s+", s):
            put(blk("numbered_list_item", re.sub(r"^\d+[.)]\s+", "", s)), indent)
        elif s.startswith("!>"):
            mm = re.match(r"^!>\s*(\S+)?\s+(.*)$", s) if re.match(r"^!>\s*[^\w\s*`\[]", s) else None
            icon, txt = (mm.group(1), mm.group(2)) if mm else ("\U0001F4A1", s[2:].strip())
            put(blk("callout", txt, icon={"type": "emoji", "emoji": icon}))
        elif re.match(r"^!\[[^\]]*\]\(https?://[^)\s]+\)$", s):
            mm = re.match(r"^!\[([^\]]*)\]\((https?://[^)\s]+)\)$", s)
            put({"object": "block", "type": "image",
                 "image": {"type": "external", "external": {"url": mm.group(2)}, "caption": rich(mm.group(1))}})
        elif s.startswith(">"):
            put(blk("quote", s.lstrip(">").strip()))
        else:
            put(blk("paragraph", s))
            stack.clear()
        i += 1
    return out


def append_blocks(pid, blocks):
    for k in range(0, len(blocks), 100):
        notion("PATCH", f"/blocks/{pid}/children", {"children": blocks[k:k + 100]})


def block_text(b):
    t = b.get("type")
    v = b.get(t) or {}
    txt = plain(v.get("rich_text"))
    prefix = {"heading_1": "# ", "heading_2": "## ", "heading_3": "### ",
              "bulleted_list_item": "- ", "numbered_list_item": "1. ",
              "to_do": "[x] " if v.get("checked") else "[ ] ", "quote": "> "}.get(t, "")
    if t == "child_page":
        return f"<page {b['id']}: {v.get('title', '')}>"
    if t == "child_database":
        return f"<database {b['id']}: {v.get('title', '')}>"
    if t == "code":
        return "```\n" + txt + "\n```"
    if t == "table_row":
        return "| " + " | ".join(plain(c) for c in v.get("cells", [])) + " |"
    if t == "divider":
        return "---"
    return prefix + txt


def body_lines(block_id, depth=0, limit=2000):
    lines, cursor = [], None
    while True:
        q = "?page_size=100" + (f"&start_cursor={cursor}" if cursor else "")
        d = notion("GET", f"/blocks/{block_id}/children{q}")
        for b in d.get("results", []):
            lines.append("  " * depth + block_text(b))
            if b.get("has_children") and b["type"] not in ("child_page", "child_database") and depth < 3:
                lines.extend(body_lines(b["id"], depth + 1, limit))
            if len(lines) >= limit:
                return lines
        if not d.get("has_more"):
            return lines
        cursor = d["next_cursor"]


def find_block(block_id, needle, depth=0):
    """First block under block_id (depth-first, toggles included) whose text contains needle."""
    cursor = None
    while True:
        q = "?page_size=100" + (f"&start_cursor={cursor}" if cursor else "")
        d = notion("GET", f"/blocks/{block_id}/children{q}")
        for b in d.get("results", []):
            if needle in block_text(b):
                return b, block_id
            if b.get("has_children") and b["type"] not in ("child_page", "child_database") and depth < 3:
                hit = find_block(b["id"], needle, depth + 1)
                if hit:
                    return hit
        if not d.get("has_more"):
            return None
        cursor = d["next_cursor"]


def upload_file(name, mime, data):
    """Notion file upload (single part, up to 20 MB) -> file_upload id."""
    global _CTX
    if _CTX is None:
        _CTX = _ssl()
    if len(data) > 20 * 1024 * 1024:
        raise Fail(f"upload: {name} is {len(data)} bytes, over the 20 MB single-part limit")
    fu = notion("POST", "/file_uploads", {"mode": "single_part", "filename": name, "content_type": mime})
    b = "bosupload" + os.urandom(8).hex()
    safe = name.replace('"', "'").replace("\r", " ").replace("\n", " ")
    body = (f"--{b}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"{safe}\"\r\n"
            f"Content-Type: {mime}\r\n\r\n").encode() + data + f"\r\n--{b}--\r\n".encode()
    h = {"Content-Type": f"multipart/form-data; boundary={b}", "Notion-Version": NOTION_VERSION}
    for attempt in range(4):
        req = urllib.request.Request(f"{NOTION}/file_uploads/{fu['id']}/send", data=body, method="POST", headers=h)
        try:
            with urllib.request.urlopen(req, context=_CTX, timeout=180) as r:
                d = json.loads(r.read().decode())
                break
        except urllib.error.HTTPError as e:
            raw = e.read().decode(errors="replace")
            if e.code in (429, 500, 502, 503, 504) and attempt < 3:
                time.sleep(2 ** attempt)
                continue
            raise Fail(f"upload send {name}: HTTP {e.code}: {raw[:300]}")
    if d.get("status") != "uploaded":
        raise Fail(f"upload {name}: status {d.get('status')}")
    return fu["id"]


def attachment_bytes(spec, inbox):
    """--mail INBOX:2036 or INBOX:2036#1 -> (filename, mime, bytes) via MCP Emails."""
    import base64
    mid, _, idx = spec.partition("#")
    d = mail_call("email_read", {"inbox": inbox, "action": "attachment", "message_id": mid, "attachment_index": int(idx or 0)})
    if not d.get("data"):
        raise Fail(f"no attachment data for {spec}")
    return d["filename"], d.get("mime_type") or "application/octet-stream", base64.b64decode(d["data"])


def cmd_notion(a):
    if a.op == "get":
        return flat_page(notion("GET", f"/pages/{nid(a.target)}"))
    if a.op == "body":
        return {"id": nid(a.target), "lines": body_lines(nid(a.target))}
    if a.op == "schema":
        return schema(a.target)
    if a.op == "query":
        ds = nid(a.target)
        body, rows, limit = {}, [], a.limit or 100
        if a.filter:
            body["filter"] = json.loads(a.filter)
        if a.sorts:
            body["sorts"] = json.loads(a.sorts)
        while True:
            body["page_size"] = min(100, limit - len(rows))
            d = notion("POST", f"/data_sources/{ds}/query", body)
            rows += [flat_page(p) for p in d.get("results", [])]
            if not d.get("has_more") or len(rows) >= limit:
                return {"count": len(rows), "has_more": bool(d.get("has_more")), "rows": rows}
            body["start_cursor"] = d["next_cursor"]
    if a.op == "create":
        ds = nid(a.target)
        body = {"parent": {"type": "data_source_id", "data_source_id": ds},
                "properties": to_props(ds, json.loads(a.props or "{}"))}
        blocks = md_blocks(a.markdown) if a.markdown else text_blocks(a.body) if a.body else []
        body["children"] = blocks[:100]
        page = notion("POST", "/pages", body)
        append_blocks(page["id"], blocks[100:])
        return flat_page(page)
    if a.op == "page":
        body = {"parent": {"type": "page_id", "page_id": nid(a.target)},
                "properties": {"title": {"title": chunks(a.title or "Untitled")}}}
        blocks = md_blocks(a.markdown) if a.markdown else text_blocks(a.body) if a.body else []
        body["children"] = blocks[:100]
        page = notion("POST", "/pages", body)
        append_blocks(page["id"], blocks[100:])
        return {"id": page["id"], "url": page.get("url"), "blocks": len(blocks)}
    if a.op == "update":
        pid = nid(a.target)
        props = json.loads(a.props or "{}")
        page = notion("GET", f"/pages/{pid}")
        if set(props) == {"title"} and not (page.get("parent") or {}).get("data_source_id"):
            out = {"title": {"title": chunks(props["title"])}}
        else:
            out = to_props(page_ds(page), props)
        return flat_page(notion("PATCH", f"/pages/{pid}", {"properties": out}))
    if a.op == "append":
        pid = nid(a.target)
        blocks = md_blocks(a.markdown) if a.markdown else text_blocks(a.text)
        append_blocks(pid, blocks)
        return {"id": pid, "appended_blocks": len(blocks)}
    if a.op == "replace":
        pid = nid(a.target)
        old_ids, cursor = [], None
        while True:
            q = "?page_size=100" + (f"&start_cursor={cursor}" if cursor else "")
            d = notion("GET", f"/blocks/{pid}/children{q}")
            old_ids += [b["id"] for b in d.get("results", []) if b["type"] not in ("child_page", "child_database")]
            if not d.get("has_more"):
                break
            cursor = d["next_cursor"]
        blocks = md_blocks(a.markdown or a.text or "")
        if not blocks:
            raise Fail("replace needs --markdown; refusing to empty a page")
        append_blocks(pid, blocks)
        for bid in old_ids:
            notion("DELETE", f"/blocks/{bid}")
        return {"id": pid, "removed_blocks": len(old_ids), "appended_blocks": len(blocks)}
    if a.op == "comment":
        return notion("POST", "/comments", {"parent": {"page_id": nid(a.target)}, "rich_text": rich(a.text or "")})
    if a.op == "upload":
        # upload one file onto a page: --mail <msg>[#index] (Zoya's inbox unless --inbox) or --file <path>;
        # --prop <Files property> adds it to that property, else a file block (after --after text, or at the end)
        import mimetypes
        pid = nid(a.target)
        if a.mail:
            name, mime, data = attachment_bytes(a.mail, a.inbox or "zoya@myunnati.com")
        elif a.file:
            name = os.path.basename(a.file)
            mime = mimetypes.guess_type(name)[0] or "application/octet-stream"
            data = open(a.file, "rb").read()
        else:
            raise Fail("upload: give --mail or --file")
        if a.name:
            name = a.name
        fid = upload_file(name, mime, data)
        ref = {"type": "file_upload", "file_upload": {"id": fid}}
        if a.prop:
            cur = notion("GET", f"/pages/{pid}")["properties"][a.prop]["files"]
            keep = [{"name": f["name"], "type": "external", "external": {"url": f["external"]["url"]}} for f in cur if f.get("type") == "external"]
            keep += [{"name": f["name"], "type": "file_upload", "file_upload": {"id": f["file_upload"]["id"]}} for f in cur if f.get("type") == "file_upload"]
            notion("PATCH", f"/pages/{pid}", {"properties": {a.prop: {"files": keep + [dict(ref, name=name)]}}})
            back = notion("GET", f"/pages/{pid}")["properties"][a.prop]["files"]
            return {"id": pid, "file": name, "bytes": len(data), "prop": a.prop, "files_now": [f["name"] for f in back]}
        blk = {"type": "file", "file": dict(ref, caption=rich(a.text) if a.text else [], name=name)}
        if a.after:
            hit = find_block(pid, a.after)
            if not hit:
                raise Fail("upload: --after text not found on the page")
            anchor, parent = hit
            d = notion("PATCH", f"/blocks/{parent}/children", {"children": [blk], "position": {"type": "after_block", "after_block": {"id": anchor["id"]}}})
        else:
            d = notion("PATCH", f"/blocks/{pid}/children", {"children": [blk]})
        return {"id": pid, "file": name, "bytes": len(data), "block": d["results"][0]["id"]}
    if a.op == "insert":
        # insert --markdown after the block containing --after (searched depth-first)
        pid = nid(a.target)
        hit = find_block(pid, a.after or "")
        if not a.after or not hit:
            raise Fail("insert: --after text not found on the page")
        anchor, parent = hit
        blocks = md_blocks(a.markdown or a.text or "")
        after = anchor["id"]
        for k in range(0, len(blocks), 100):
            d = notion("PATCH", f"/blocks/{parent}/children", {"children": blocks[k:k + 100], "position": {"type": "after_block", "after_block": {"id": after}}})
            after = d["results"][-1]["id"] if d.get("results") else after
        return {"id": pid, "after_block": anchor["id"], "inserted_blocks": len(blocks)}
    if a.op == "edit":
        # replace the whole text of the block containing --old with --text (inline markdown)
        pid = nid(a.target)
        hit = find_block(pid, a.old or "")
        if not a.old or not hit:
            raise Fail("edit: --old text not found on the page")
        b, _ = hit
        t = b["type"]
        notion("PATCH", f"/blocks/{b['id']}", {t: {"rich_text": rich(a.text or "")}})
        return {"id": pid, "block": b["id"], "type": t}
    if a.op == "comments":
        d = notion("GET", f"/comments?block_id={nid(a.target)}&page_size=100")
        return {"comments": [{"id": c["id"], "discussion": c.get("discussion_id"), "created": c.get("created_time"),
                              "text": plain(c.get("rich_text"))} for c in d.get("results", [])]}
    if a.op == "ds-update":
        # raw data source PATCH: --props '{"properties": {...}}' (schema changes, option lists)
        return notion("PATCH", f"/data_sources/{nid(a.target)}", json.loads(a.props or "{}"))
    if a.op == "files":
        page = notion("GET", f"/pages/{nid(a.target)}")
        out = {}
        for name, v in (page.get("properties") or {}).items():
            if v.get("type") == "files":
                out[name] = [{"name": f.get("name"), "url": (f.get(f.get("type")) or {}).get("url")} for f in v.get("files", [])]
        return out
    if a.op == "trash":
        return flat_page(notion("PATCH", f"/pages/{nid(a.target)}", {"in_trash": True}))
    if a.op == "search":
        d = notion("POST", "/search", {"query": a.target, "page_size": min(a.limit or 20, 100)})
        out = []
        for r in d.get("results", []):
            title = ""
            if r["object"] == "page":
                for v in (r.get("properties") or {}).values():
                    if v.get("type") == "title":
                        title = plain(v["title"])
            else:
                title = plain(r.get("title"))
            out.append({"object": r["object"], "id": r["id"], "title": title, "url": r.get("url")})
        return {"results": out}
    raise Fail(f"unknown notion op {a.op}")


# ---------------------------------------------------------------- MCP Emails

def mail_call(tool, args):
    if tool in MAIL_BLOCKED:
        raise Fail(f"mail tool '{tool}' is blocked for unattended runs")
    body = {"jsonrpc": "2.0", "id": 1, "method": "tools/call",
            "params": {"name": tool, "arguments": args}}
    _, raw = http("POST", MAIL, body, {"Accept": "application/json, text/event-stream"})
    msgs = re.findall(r"^data: (.*)$", raw, re.M)
    d = json.loads(msgs[-1] if msgs else raw)
    if d.get("error"):
        raise Fail(f"mail {tool}: {d['error'].get('message')}")
    res = d.get("result", {})
    texts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
    if res.get("isError"):
        raise Fail(f"mail {tool}: {' '.join(texts)[:400]}")
    # The server sends the result as JSON in the first text part, sometimes
    # followed by plain-text notes.
    try:
        out = json.loads(texts[0]) if texts else {}
        notes = texts[1:]
    except ValueError:
        out, notes = {"text": "\n".join(texts)}, []
    if notes and isinstance(out, dict):
        out["_notes"] = notes
    return out


# ---------------------------------------------------------------- Blueticks

def wa(method, path, body=None, params=None):
    q = ""
    if params:
        q = "?" + urllib.parse.urlencode({k: v for k, v in params.items() if v not in (None, "")})
    _, raw = http(method, WA + path + q, body)
    d = json.loads(raw) if raw else {}
    if isinstance(d, dict) and d.get("success") is False:
        raise Fail(f"wa {path}: {d.get('error') or d}")
    return d.get("data", d) if isinstance(d, dict) else d


def chat(c):
    return urllib.parse.quote(c, safe="@.")


def wa_engine():
    """Blueticks answers api ok with no WhatsApp engine; reads then return [] (17 Dec, Mac mini down
    all afternoon while wakes logged 'nothing new'). Every wa op except get fails loudly instead."""
    d = wa("GET", "/v1/ping")
    if isinstance(d, dict) and "whatsappConnections" in d and not d["whatsappConnections"]:
        raise Fail("wa: no WhatsApp engine connected (Blueticks ping: "
                   + str(d.get("message") or "whatsappConnections empty")
                   + "); WhatsApp reads are not real and sends won't go. Ask Akshay to check the Mac mini")
    return d


def cmd_wa(a):
    if a.op == "ping":
        return wa_engine()
    if a.op in ("send", "messages", "chats", "participants"):
        wa_engine()
    if a.op == "send":
        if not a.text:
            raise Fail("wa send needs --text")
        # never send a file path as a message (18 Dec: message 5 of two FT Community invites went out as "@/tmp/.../kit_list.txt")
        t = a.text.strip()
        if t.startswith(("/", "@/", "@.", "~/")) or "/tmp/" in t or "scratchpad" in t:
            raise Fail("wa send refused: the text looks like a file path, not a message; pass the text itself or a readable @file")
        body = {"type": "text", "text": a.text}
        if a.mentions:
            # group @tags (Akshay, 14 Dec: "tag people there when allocating tasks"); the visible @name stays in --text
            jids = [m.strip() for m in a.mentions.split(",") if m.strip()]
            if not a.target.endswith("@g.us") or not all(j.endswith("@c.us") for j in jids):
                raise Fail("wa send --mentions: group chats only, ids ending @c.us")
            body["mentions"] = jids
        return wa("POST", f"/v1/messages/{chat(a.target)}", body)
    if a.op == "messages":
        return wa("GET", "/v1/messages", params={"chatId": a.target, "since": a.since, "until": a.until,
                                                  "limit": a.limit or 50, "queryAny": a.query})
    if a.op == "chats":
        return wa("GET", "/v1/chats", params={"searchToken": a.query or a.target, "limit": a.limit or 50})
    if a.op == "participants":
        return wa("GET", f"/v1/chats/{chat(a.target)}/participants")
    if a.op == "get":
        path = a.target if a.target.startswith("/") else "/" + a.target
        if not path.startswith("/v1/"):
            raise Fail("wa get takes a /v1/... path")
        return wa("GET", path)
    raise Fail(f"unknown wa op {a.op}")


# ---------------------------------------------------------------- CLI

def main(argv=None):
    p = argparse.ArgumentParser(prog="bos.py", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="svc", required=True)

    n = sub.add_parser("notion")
    n.add_argument("op", choices=["get", "body", "schema", "query", "create", "page", "update", "append", "replace", "comment", "search", "trash", "files", "insert", "edit", "comments", "ds-update", "upload"])
    n.add_argument("target")
    n.add_argument("--filter")
    n.add_argument("--sorts")
    n.add_argument("--limit", type=int)
    n.add_argument("--props")
    n.add_argument("--body")
    n.add_argument("--text")
    n.add_argument("--markdown", help="markdown text, or @file to read it from a file")
    n.add_argument("--title")
    n.add_argument("--after", help="insert: text of the block to insert after")
    n.add_argument("--old", help="edit: text inside the block to rewrite")
    n.add_argument("--mail", help="upload: mail attachment, <message_id>[#index]")
    n.add_argument("--inbox", help="upload: mailbox for --mail (default Zoya's)")
    n.add_argument("--file", help="upload: local file path")
    n.add_argument("--name", help="upload: file name to show")
    n.add_argument("--prop", help="upload: Files property to add it to, instead of a file block")

    m = sub.add_parser("mail")
    m.add_argument("tool")
    m.add_argument("args", nargs="?", default="{}")

    w = sub.add_parser("wa")
    w.add_argument("op", choices=["ping", "send", "messages", "chats", "participants", "get"])
    w.add_argument("target", nargs="?", default="")
    w.add_argument("--text")
    w.add_argument("--since")
    w.add_argument("--until")
    w.add_argument("--limit", type=int)
    w.add_argument("--query")
    w.add_argument("--mentions", help="send to a group: comma-separated participant ids (…@c.us) to @tag")

    a = p.parse_args(argv)
    for k in ("markdown", "body", "text", "props", "filter"):
        v = getattr(a, k, None)
        if isinstance(v, str) and v.startswith("@") and os.path.isfile(v[1:]):
            setattr(a, k, open(v[1:], encoding="utf-8").read())
        elif isinstance(v, str) and v.startswith("@") and not any(c.isspace() for c in v) and ("." in v or "/" in v):
            # an @path that isn't a file would otherwise be written as literal text (7 Dec: 17 Row change bodies read "@rc_s05.txt")
            print(json.dumps({"error": f"--{k} {v}: no such file (cwd {os.getcwd()}); pass an absolute path"}))
            return 2
    try:
        if a.svc == "notion":
            out = cmd_notion(a)
        elif a.svc == "mail":
            out = mail_call(a.tool, json.loads(a.args))
        else:
            out = cmd_wa(a)
    except (Fail, ValueError, KeyError) as e:
        print(json.dumps({"error": str(e)}))
        return 2
    print(json.dumps(out, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
