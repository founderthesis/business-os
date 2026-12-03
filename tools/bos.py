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
  notion create <data_source> --props JSON [--body TEXT]
  notion update <page> --props JSON
  notion append <page> --text TEXT
  notion search <text> [--limit N]
  notion trash <page>                    move a row to Trash (restorable)

  mail <tool> [JSON]       the MCP Emails tool, same arguments as the connector
                           (inbox_list, email_read, email_compose, draft, ...)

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


def notion(method, path, body=None):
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
        if a.body:
            body["children"] = text_blocks(a.body)[:100]
        return flat_page(notion("POST", "/pages", body))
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
        blocks = text_blocks(a.text)
        for i in range(0, len(blocks), 100):
            notion("PATCH", f"/blocks/{pid}/children", {"children": blocks[i:i + 100]})
        return {"id": pid, "appended_blocks": len(blocks)}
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


def cmd_wa(a):
    if a.op == "ping":
        return wa("GET", "/v1/ping")
    if a.op == "send":
        if not a.text:
            raise Fail("wa send needs --text")
        return wa("POST", f"/v1/messages/{chat(a.target)}", {"type": "text", "text": a.text})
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
    n.add_argument("op", choices=["get", "body", "schema", "query", "create", "update", "append", "search", "trash"])
    n.add_argument("target")
    n.add_argument("--filter")
    n.add_argument("--sorts")
    n.add_argument("--limit", type=int)
    n.add_argument("--props")
    n.add_argument("--body")
    n.add_argument("--text")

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

    a = p.parse_args(argv)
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
