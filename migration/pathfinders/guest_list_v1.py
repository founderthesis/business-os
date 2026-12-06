"""Pathfinders guest list v1 (Divir, 3-6 Dec 2026) -> People + Engagements.

Re-runnable: reads data/pathfinders/Pathfinders_Guest_List_v1_2026-12-06.xlsx,
matches People by exact name (and existing Pathfinders Engagements by Source ID),
and prints a plan. `--write` creates only what is missing. Never overwrites.
"""
import json, subprocess, sys, re
import openpyxl

XLSX = "data/pathfinders/Pathfinders_Guest_List_v1_2026-12-06.xlsx"
PEOPLE = "e6c44319-7f81-4da6-8b80-8441a4875d7a"
ENG = "5522ee21-d8e5-4ec0-bf3e-90bcf88d24c5"
SHOW = "41d19a301a7f810aad39f01621459709"
TODAY = "2026-12-06"
BATCH = "pathfinders-guest-list-v1-2026-12-06"
# People rows checked by hand (6 Dec): only these name matches are the same person.
CONFIRMED = {"Kannan Sitaram": "3ed19a301a7f8183ae96feebc8ea4208"}
# Partial rows in list v1: company and role as far as the list gives them.
PARTIAL = {"Shashi": ("Danone", "MD, Danone (full name to confirm with Divir)"),
           "Andrea": ("Heineken", "Heineken (full name and role to confirm with Divir)"),
           "Venky": ("DP", "\"DP\" (company, full name and role to confirm with Divir)")}


def bos(*args):
    r = subprocess.run([sys.executable, "-I", "tools/bos.py", *args], capture_output=True, text=True)
    out = json.loads(r.stdout or "{}")
    if isinstance(out, dict) and out.get("error"):
        raise SystemExit(f"bos error {args[:3]}: {out['error']}")
    return out


def rows():
    wb = openpyxl.load_workbook(XLSX, read_only=True, data_only=True)
    out = []
    for sheet, pool in (("India (21)", "India"), ("Outside India (20)", "Outside India")):
        ws = wb[sheet]
        it = ws.iter_rows(values_only=True)
        head = next(it)
        for r in it:
            d = dict(zip(head, r))
            if not d.get("Name") or not isinstance(d.get("#"), int):
                continue
            d["Pool"] = pool
            d["Name"] = re.sub(r"\s+", " ", str(d["Name"])).strip()
            out.append(d)
    return out


def clean_flag(s):
    # drop revenue figures (MRR, Cr, L) from FieldAssist's CRM flags
    s = s or ""
    s = re.sub(r"\(?\s*~?Rs\s?[\d.,]+\s?(L|Cr)?\s*(MRR)?[^;,)]*\)?", "", s)
    s = re.sub(r",?\s*~?Rs\s?[\d.,]+\s?(L|Cr)\b[^;,)]*", "", s)
    return re.sub(r"\s{2,}", " ", s).replace("( ", "(").replace(" )", ")").replace("()", "").strip(" ,;")


def priority(score):
    if not isinstance(score, int):
        return None
    return "Priority A" if score >= 22 else "Priority B" if score >= 20 else "Priority C"


def find_person(name):
    if len(name.split()) < 2:
        return []
    f = {"property": "Name", "title": {"equals": name}}
    res = bos("notion", "query", PEOPLE, "--filter", json.dumps(f), "--limit", "5")
    return res if isinstance(res, list) else res.get("rows", [])


def find_eng(source_id):
    f = {"property": "Source ID", "rich_text": {"equals": source_id}}
    res = bos("notion", "query", ENG, "--filter", json.dumps(f), "--limit", "5")
    return res if isinstance(res, list) else res.get("rows", [])


def main(write):
    plan = []
    for d in rows():
        sid = f"pathfinders-list-v1:{'IN' if d['Pool']=='India' else 'OUT'}:{d['#']}"
        partial = not d.get("Company") or len(d["Name"].split()) < 2
        company = d.get("Company") or (PARTIAL.get(d["Name"], ("",))[0])
        people = find_person(d["Name"])
        eng = find_eng(sid)
        plan.append((d, sid, company, partial, people, eng))
        print(f"{sid:28} {d['Name'][:28]:28} {str(company)[:24]:24} score={d.get('Score /25')} people={len(people)} eng={len(eng)}" + (" PARTIAL" if partial else ""))
        for p in people:
            pp=p.get("properties",{}); print("    existing person:", p.get("url"), pp.get("Role"), "FT guest" if pp.get("FT guest") else "", len(pp.get("Engagements") or []), "engagements")
    if not write:
        return
    created = []
    for d, sid, company, partial, people, eng in plan:
        if eng:
            continue
        role = (d.get("Current role (verify where marked)") or "").strip()
        if d["Name"] in PARTIAL:
            role = PARTIAL[d["Name"]][1]
        if d["Name"] in CONFIRMED:
            pid = CONFIRMED[d["Name"]]  # existing People row reused
        else:
            pprops = {"Name": d["Name"], "Role": role or None, "City": d.get("Base") or None,
                      "Source": "Agent", "Source ID": sid, "Captured": TODAY,
                      "Migration batch": BATCH,
                      "Duplicate check": ("Same name as " + ", ".join(x["url"] for x in people) + ": a different person (checked 6 Dec)") if people else None}
            pprops = {k: v for k, v in pprops.items() if v}
            p = bos("notion", "create", PEOPLE, "--props", json.dumps(pprops))
            pid = p["id"]
        tags = ["Consumer"]
        pr = priority(d.get("Score /25"))
        if pr: tags.append(pr)
        if d.get("Warmth") == "Strong": tags.append("Warm intro")
        if d.get("Warmth") == "Stretch": tags.append("Hard to get")
        if partial: tags.append("Needs research")
        flag = clean_flag(d.get("FieldAssist commercial flag"))
        route = d.get("Route / who asks") or "not given"
        nxt = (f"Divir: invite via {re.sub(r'^[Vv]ia ', '', route)}" + (f" | FieldAssist flag: {flag}" if flag else "")) if not partial else \
              "Akshay: get the full name and role from Divir (list v1 has only a first name)"
        props = {"Name": f"{d['Name']} @ {company}, Pathfinders", "Kind": "Guest", "Show": [SHOW],
                 "Guest": [pid], "Direction": "Outbound", "Status": "New", "Host approval": "Maybe",
                 "Tags": tags, "Source": "Agent", "Source ID": sid, "Captured": TODAY,
                 "Migration batch": BATCH, "Next action": nxt[:1900],
                 "Claude note": f"{TODAY}: from Divir's Pathfinders_Guest_List_v1 ({d['Pool']} pool, row {d['#']}); Divir's score {d.get('Score /25')}/25, warmth {d.get('Warmth')}, theme {d.get('Theme')}"}
        body = "\n".join([
            "## From Divir's list v1 (6 Dec)",
            f"- **Role:** {role or 'not given'}" + (f" ({d.get('Base')})" if d.get('Base') else ""),
            f"- **Pool and theme:** {d['Pool']}, Theme {d.get('Theme') or '?'} ({'FMCG insider' if d.get('Theme')=='A' else 'outside FMCG, shapes FMCG' if d.get('Theme')=='B' else 'not given'})",
            f"- **Episode angle:** {d.get('Pathfinder angle (episode idea)') or 'not given'}",
            f"- **Relationship:** {d.get('Relationship evidence') or 'not given'} (warmth: {d.get('Warmth') or '?'})",
            f"- **Who asks:** {route}",
            f"- **FieldAssist flag:** {flag or 'none'}",
            f"- **Divir's score:** {d.get('Score /25')}/25 (depth {d.get('Depth')}, teach {d.get('Teach')}, fresh {d.get('Fresh')}, warmth {d.get('Warmth pts')}, fit {d.get('Fit')})",
        ])
        e = bos("notion", "create", ENG, "--props", json.dumps(props), "--markdown", body)
        created.append((sid, d["Name"], e.get("url") or e.get("id"), "reused person" if d["Name"] in CONFIRMED else "new person"))
    print(json.dumps(created, indent=1))
    print("created", len(created))


if __name__ == "__main__":
    main("--write" in sys.argv)
