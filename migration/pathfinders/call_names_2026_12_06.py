"""Names Divir gave verbally on the 6 Dec call (Gemini transcript, Divir/ Akshay 14:30 JST).

Most map to list v1 rows already. This fills the partial "Shashi" row (Divir: "this
another 22nd person ... Sashi Ranjan ... managing director of Tenon [Danone]") and adds
the two names that are not on the list. Re-runnable: skips rows whose Source ID exists.
"""
import json, subprocess, sys

PEOPLE = "e6c44319-7f81-4da6-8b80-8441a4875d7a"
ENG = "5522ee21-d8e5-4ec0-bf3e-90bcf88d24c5"
SHOW = "41d19a301a7f810aad39f01621459709"
TODAY = "2026-12-06"
BATCH = "pathfinders-call-names-2026-12-06"
CALL = "https://docs.google.com/document/d/1PXw_CcZM-6mod1Jb3O4w9n2CbVZMkb6kE8TGJe7dIZ0/edit"


def bos(*a):
    out = json.loads(subprocess.run([sys.executable, "-I", "tools/bos.py", *a], capture_output=True, text=True).stdout or "{}")
    if isinstance(out, dict) and out.get("error"):
        raise SystemExit(f"bos error {a[:3]}: {out['error']}")
    return out


def exists(sid):
    f = {"property": "Source ID", "rich_text": {"equals": sid}}
    return bos("notion", "query", ENG, "--filter", json.dumps(f), "--limit", "2")["rows"]


# 1. Fill the partial Shashi row (list v1, India 22)
shashi = exists("pathfinders-list-v1:IN:22")[0]
if "Needs research" in shashi["properties"]["Tags"]:
    bos("notion", "update", shashi["properties"]["Guest"][0], "--props", json.dumps({
        "Name": "Shashi Ranjan", "Role": "Managing Director, Danone India (since May 2024); ex-President and Country Head, Sebamed India",
        "City": "India"}))
    bos("notion", "update", shashi["id"], "--props", json.dumps({
        "Name": "Shashi Ranjan @ Danone India, Pathfinders",
        "Tags": ["Consumer"],
        "Next action": "Divir: invite direct (\"I can also get him. I've met him\", call 6 Dec)",
        "Claude note": f"{TODAY}: full name from the 6 Dec call (Divir: \"another 22nd person that I have written ... Sashi Ranjan ... managing director of Tenon\"; Gemini mishears Danone); MD Danone India since 10 May 2024 (Danone press release)"}))
    bos("notion", "append", shashi["id"], "--markdown",
        "## From the 6 Dec call\n- Divir: \"I can also get him. I've met him.\" Took on the soap category on pH: \"put a scale to say ... soap is actually PH neutral\" (transcript, garbled). \"Ballsy guy and very softspoken guy.\"\n- [Call notes and transcript](" + CALL + ")")
    print("updated Shashi Ranjan")

NEW = [
    dict(sid="pathfinders-call-2026-12-06:dheeraj-arora", name="Dheeraj Arora", company="Hygienic Research Institute (Streax)",
         role="MD and CEO, Hygienic Research Institute (Streax, Vasmol); Mumbai", city="Mumbai", track="A",
         angle="Taking a hair-colour brand (Streax) beyond its home markets: south India expansion, salons and retail.",
         said="Named by Divir on the 6 Dec call (\"Dhira Jara ... CEO of HR hygienic research streaks\"); may attend the CII CPG summit ("23rd", month not said) where FieldAssist is innovation sponsor.",
         tags=["Consumer"]),
    dict(sid="pathfinders-call-2026-12-06:nitin-agarwal", name="Nitin Agarwal", company="Ex-GlobalBees",
         role="Co-founder and former CEO, GlobalBees (stepped down 2025); founder, Espouse Capital (per MarketScreener, verify)", city="Delhi NCR", track="B",
         angle="Enabler track: influencer marketing as half of brand spend, and how to tie an influencer video to search, interest and conversion.",
         said="Named by Divir on the 6 Dec call as an example for the new enabler track (\"Nitan ... founded a company called global bees\"); Divir cites a brand he took from 2 crore to 6.5 crore in six months.",
         tags=["Consumer", "D2C"]),
]
for n in NEW:
    if exists(n["sid"]):
        print("exists", n["name"]); continue
    p = bos("notion", "create", PEOPLE, "--props", json.dumps({
        "Name": n["name"], "Role": n["role"], "City": n["city"], "Source": "Agent",
        "Source ID": n["sid"], "Captured": TODAY, "Migration batch": BATCH}))
    body = "\n".join([
        "## From the 6 Dec call (not on list v1)",
        f"- **Role:** {n['role']}",
        f"- **Track:** {n['track']} ({'FMCG insider' if n['track']=='A' else 'shapes FMCG from outside: enabler'})",
        f"- **Episode angle:** {n['angle']}",
        f"- **How the name came in:** {n['said']}",
        f"- [Call notes and transcript]({CALL})"])
    e = bos("notion", "create", ENG, "--props", json.dumps({
        "Name": f"{n['name']} @ {n['company']}, Pathfinders", "Kind": "Guest", "Show": [SHOW], "Guest": [p["id"]],
        "Direction": "Outbound", "Status": "New", "Host approval": "Maybe", "Tags": n["tags"] + ["Needs research"],
        "Source": "Agent", "Source ID": n["sid"], "Captured": TODAY, "Migration batch": BATCH,
        "Next action": "Divir: invite (named on the 6 Dec call; route not given) | Akshay: confirm current role before outreach",
        "Claude note": f"{TODAY}: added from the 6 Dec Divir/Akshay call, not on list v1; track {n['track']}"}), "--markdown", body)
    print("created", n["name"], e["url"])
