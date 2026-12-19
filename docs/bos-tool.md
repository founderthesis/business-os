# tools/bos.py: Notion, mail and WhatsApp without connectors (decision 725)

Connector permissions reset every 2 to 3 days and a reset stalls any unattended run on a prompt nobody sees (decision 724). Zoya's unattended runs call the APIs through `python3 -I tools/bos.py` in Bash instead. The keys are network secrets on the Default environment; the proxy adds them, so no key ever appears in a command or its output. Chats with Akshay keep the connectors. Since 4 Dec every unattended run and every chat a wake starts uses bos.py for Notion, MCP Emails and Blueticks (decision 730).

Every command prints one JSON document. A failure prints `{"error": ...}` and exits 2: read the error, fix the call once, else carry the item.

## Notion

```
python3 -I tools/bos.py notion get <page id or URL>
python3 -I tools/bos.py notion body <page>
python3 -I tools/bos.py notion schema <data source id>
python3 -I tools/bos.py notion query <data source id> --filter '<JSON>' --sorts '<JSON>' --limit N
python3 -I tools/bos.py notion create <data source id> --props '<JSON>' --body '<text>'
python3 -I tools/bos.py notion update <page> --props '<JSON>'
python3 -I tools/bos.py notion append <page> --text '<text>'          (or --markdown @file)
python3 -I tools/bos.py notion page <parent page> --title '<title>' --markdown @file   a page inside a page (eval, dossier, note)
python3 -I tools/bos.py notion replace <page> --markdown @file        rewrite a page body in place, child pages kept
python3 -I tools/bos.py notion comment <page> --text '<text>'
python3 -I tools/bos.py notion search '<text>'
python3 -I tools/bos.py notion trash <page>
python3 -I tools/bos.py notion files <page>               every files property with name and signed URL (expires in about an hour on the API; download at once)
```

Data sources: Activities 290f715d-fd45-4203-ade6-3642c2326c6c, Engagements 5522ee21-d8e5-4ec0-bf3e-90bcf88d24c5, People e6c44319-7f81-4da6-8b80-8441a4875d7a, Episodes 5d250752-6db8-4ab6-8467-c68f5838278a, Decisions cfcc0ef3-3e83-4655-98ed-56ed950b02ec. Run `schema` once for the exact property names; `collection://` ids work as they are.

Properties are flat: text and title as strings, select and status as a name, multi_select as a list, dates as "YYYY-MM-DD" or an ISO datetime, relations as a list of page ids. `update` replaces a relation's whole list, so read it first and send the full list. Formula and rollup fields come back on read and can't be written.

Text has no 2,000-character limit: bos.py splits long rich text into chunks on write and joins them on read. Never trim a field like Claude note to fit; prepend the new line and write the whole value back (4 Dec: a run cut two notes to 2,000 and they were restored from page history).

Where a prompt gives a SQL query, write the same thing as a Notion filter:

| SQL | --filter |
|---|---|
| `"Source ID" = 'x'` | `{"property":"Source ID","rich_text":{"equals":"x"}}` |
| `"Source ID" LIKE 'run:inbox-capture:%'` | `{"property":"Source ID","rich_text":{"starts_with":"run:inbox-capture:"}}` |
| `LIKE '%abc%'` | `{"property":"Source ID","rich_text":{"contains":"abc"}}` |
| `"Source ID" IN ('a','b')` | `{"or":[{"property":"Source ID","rich_text":{"equals":"a"}},{"property":"Source ID","rich_text":{"equals":"b"}}]}` (up to 100 in one `or`) |
| `Kind = 'Note'` | `{"property":"Kind","select":{"equals":"Note"}}` |
| `Date >= '2026-12-01'` | `{"property":"Date","date":{"on_or_after":"2026-12-01"}}` |
| a relation holds page P | `{"property":"Engagement","relation":{"contains":"P"}}` |
| A AND B | `{"and":[A,B]}` |
| ORDER BY Date DESC | `--sorts '[{"property":"Date","direction":"descending"}]'` |

Title properties use `"title"` in place of `"rich_text"` (`{"property":"Summary","title":{"contains":"..."}}`). Check `has_more` in the result and raise `--limit` when you need every row.

Markdown for --markdown: `#` to `###`, `-` and `1.` lists (nest with two spaces), `- [ ]` to-dos, `>` quotes, `!> ✅ text` callouts, ``` code, `---`, `| tables |`, `![caption](https://image)`, **bold**, *italic*, `code`, [text](https://url). Any of --markdown, --body, --text, --props, --filter can be `@path` to read a file, which avoids shell quoting.

## Mail (MCP Emails)

```
python3 -I tools/bos.py mail <tool> '<JSON arguments>'
```

Same tool names and arguments as the MCP Emails connector: `inbox_list`, `email_read` (give `action`: list, search, read, original...), `draft`, `draft_list`, `draft_read`, `contact_search`, `signature_get`, `email_compose`. The result is the tool's JSON; extra notes from the server come under `_notes`. Delete, organize, move, folder and automation tools are refused by the tool and by the key. Composers still never send.

Inbox ids: Zoya c786413a-f604-4661-9312-e7226917028a, ad@ cd37e47e-89d8-4259-b907-9a243baf7048. The third inbox on the key is Mamatha's, for cold outreach only; nothing uses it until that build.

## WhatsApp (Blueticks)

```
python3 -I tools/bos.py wa ping
python3 -I tools/bos.py wa messages <chat id> --since <ISO> --limit N
python3 -I tools/bos.py wa chats --query '<name>'
python3 -I tools/bos.py wa participants <chat id>
python3 -I tools/bos.py wa send <chat id> --text '<text>'
python3 -I tools/bos.py wa get /v1/<path>
```

Sending keeps every WhatsApp rule in CLAUDE.md: Zoya's own voice only to the Zoya group, the team and the @zoya whitelist; anyone else only as Akshay, on his ask.

## Tests

`python3 -I tools/test_bos.py` runs offline. A live check: `wa ping`, `mail inbox_list '{}'`, `notion query <Decisions> --limit 1`.

Page edits without the connector (5 Dec):
- `notion insert <page> --after '<text of a block>' --markdown '<md>'` inserts blocks right after the first block containing that text (toggles searched too).
- `notion edit <page> --old '<text inside a block>' --text '<inline md>'` rewrites that block's whole text; pass the full new line.
- `notion ds-update <data source> --props '{"properties": {...}}'` is a raw schema PATCH. A select's option list replaces the old one, so list every option.
- `notion comments <page>` reads comments once the Zoya integration has the "Read comments" capability (Notion, Settings, Connections, Zoya, Capabilities). Until then it returns 403 and comments are read with the connector's notion-get-comments.
