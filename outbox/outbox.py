#!/usr/bin/env python3
"""Zoya outbox: a git-backed send queue (decision 697 design, Codex OUTBOX-20261128 changes).

One JSON record per logical message on a dedicated branch (live: zoya-outbox,
dry run: zoya-outbox-dry). Ownership is decided by compare-and-swap: a writer
rebuilds its change on the current remote tip and pushes without force; a
rejected push means someone else moved first, so it reloads and re-checks
before doing anything. A provider send and its git update are NOT atomic: an
attempt whose outcome is not proven is recorded as "unknown" and held until
reconciled. Exactly-once delivery is not promised.

Usage (all commands print JSON):
  outbox.py --repo DIR --branch B create FILE.json
  outbox.py --repo DIR --branch B due [--now ISO]
  outbox.py --repo DIR --branch B claim ID --owner O
  outbox.py --repo DIR --branch B outcome ID --owner O --attempt A --result accepted|unknown|failed_retryable|blocked|expired [--part N] [--provider-id X] [--evidence TEXT]
  outbox.py --repo DIR --branch B withdraw ID --by WHO --reason TEXT
  outbox.py --repo DIR --branch B reconcile ID --by WHO --result accepted|failed_retryable --evidence TEXT
  outbox.py --repo DIR --branch B unapplied
  outbox.py --repo DIR --branch B applied ID --activity NOTION_ID
  outbox.py --repo DIR --branch B ledger --day YYYY-MM-DD
  outbox.py --repo DIR --branch B expect ID --observed FILE.json
  outbox.py validate FILE.json

expect (Akshay, 28 Nov): a scheduled record may carry "expect", a list of exact
Notion property values as they were when it was queued:
  [{"page": "<32-hex id>", "property": "Status", "equals": "Booked"},
   {"page": "<32-hex id>", "property": "Transcript", "empty": true}]
The sender only reads those properties and passes them in; the comparison is
done here, in code, never judged by the model. Any difference blocks the send.
The wake chat owns withdrawing and rewriting records when a row changes; this
is the backstop. Records may not be queued more than MAX_HORIZON_DAYS ahead.
"""
import argparse, datetime as dt, json, os, re, secrets, subprocess, sys

STATES_OPEN = {"queued", "claimed", "unknown"}
TERMINAL = {"accepted", "blocked", "expired", "cancelled"}
MAX_ATTEMPTS = 2
MAX_HORIZON_DAYS = 8
RE_PAGE = re.compile(r"^[0-9a-f]{32}$")

# Privacy (CLAUDE.md): no email addresses, phone numbers or handles in committed files.
RE_EMAIL = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}")
RE_PHONE = re.compile(r"(?<![\w/])\+?\d[\d \-().]{8,}\d(?![\w/])")
RE_HANDLE = re.compile(r"(?<![\w.])@[A-Za-z][\w.]{1,30}")
RE_DATE = re.compile(r"\d{4}-\d{2}-\d{2}")
RE_URL = re.compile(r"(?:https?://|www\.)\S+|\b[\w-]+(?:\.[\w-]+)*\.(?:com|in|io|ai|co|app|link|fm|net|org)/\S*", re.I)
RE_WA = re.compile(r"wa\.me/|api\.whatsapp\.com", re.I)
# Decision 766: an email record holds only our own new text. The sender adds the
# quoted chain at send time (routines/zoya-sender.md step 4d), so another
# person's words (embargoed, confidential or just theirs) never enter git.
RE_QUOTE_HTML = re.compile(r"gmail_quote|<blockquote", re.I)
RE_QUOTE_TEXT = re.compile(r"^\s*(?:>|On .{3,200}wrote:\s*$)", re.M | re.I)

REQUIRED = ["id", "action_key", "mode", "channel", "sender_identity", "voice", "to_refs",
            "content", "approval", "rule_version", "not_before", "expires"]


class Conflict(Exception):
    pass


JST = dt.timezone(dt.timedelta(hours=9))


def jst_day(iso):
    """The Asia/Tokyo calendar day of an ISO timestamp."""
    return dt.datetime.fromisoformat(iso).astimezone(JST).date().isoformat()


def now_iso():
    return dt.datetime.now(dt.timezone.utc).replace(microsecond=0).isoformat()


def scan_privacy(obj, path="$"):
    """Return a list of privacy findings anywhere in the record (keys and values)."""
    hits = []
    if isinstance(obj, dict):
        for k, v in obj.items():
            hits += scan_privacy(v, f"{path}.{k}")
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits += scan_privacy(v, f"{path}[{i}]")
    elif isinstance(obj, str):
        for name, rx in (("email", RE_EMAIL), ("handle", RE_HANDLE), ("whatsapp-link", RE_WA)):
            m = rx.search(obj)
            if m:
                hits.append(f"{path}: {name} '{m.group(0)[:40]}'")
        # A long digit run inside a URL (a Zencastr room id, a Drive id) is not a phone number.
        bare = RE_URL.sub(" ", obj)
        for m in RE_PHONE.finditer(bare):
            cand = m.group(0)
            if sum(ch.isdigit() for ch in cand) >= 10 and not RE_DATE.fullmatch(cand.strip()):
                hits.append(f"{path}: phone '{cand[:40]}'")
                break
    return hits


def validate(rec):
    errs = [f"missing {k}" for k in REQUIRED if k not in rec]
    if rec.get("mode") not in ("live", "dry"):
        errs.append("mode must be live or dry")
    if rec.get("channel") not in ("email", "whatsapp"):
        errs.append("channel must be email or whatsapp")
    c = rec.get("content", {})
    if rec.get("channel") == "email" and c.get("forward"):
        # Forward (CTO, 18 Dec, CX-20261218-02): an ad@ mail forwarded as is, e.g. Gemini
        # notes to Saurabh (decision 574). thread_ref is the Gmail message to forward;
        # content.text is an optional one-line note; no subject or html.
        if rec.get("sender_identity") != "ad@":
            errs.append("forward is sent from ad@ only")
        if not str(rec.get("thread_ref", "")).startswith("msg:gmail:"):
            errs.append("forward needs thread_ref msg:gmail:<the message to forward>")
        if set(c) - {"forward", "text"}:
            errs.append("forward content takes only forward and text")
    elif rec.get("channel") == "email":
        for k in ("subject", "html", "text"):
            if not c.get(k):
                errs.append(f"email content needs {k}")
        if RE_QUOTE_HTML.search(c.get("html") or "") or RE_QUOTE_TEXT.search(c.get("text") or ""):
            errs.append("email content carries a quoted chain: store only the new text; the sender adds the chain at send time (decision 766)")
        if not rec.get("thread_ref") and not c.get("new_thread"):
            errs.append("email needs thread_ref (exact message to reply on) or content.new_thread true")
        # Attachments (CTO, 14 Dec): only by reference to a file already in Zoya's inbox,
        # so no file bytes enter git. [{source_message_id, attachment_index?, filename?}]
        att = c.get("attachments", [])
        if not isinstance(att, list):
            errs.append("content.attachments must be a list")
        else:
            if att and rec.get("sender_identity") != "zoya-inbox":
                errs.append("attachments are sent from zoya-inbox only")
            for i, a in enumerate(att):
                if not isinstance(a, dict) or not a.get("source_message_id") or set(a) - {"source_message_id", "attachment_index", "filename"}:
                    errs.append(f"attachments[{i}] needs source_message_id (a message in Zoya's inbox) and only attachment_index or filename besides")
    if rec.get("channel") == "whatsapp":
        parts = c.get("parts")
        if not parts or not all(isinstance(p, dict) and p.get("seq") and p.get("text") for p in parts):
            errs.append("whatsapp content needs ordered parts [{seq, text}]")
        for p in parts or []:
            m = p.get("mentions", []) if isinstance(p, dict) else []
            # People refs, never numbers: queue records are committed (CLAUDE.md data rule)
            if m and (not isinstance(m, list) or not all(isinstance(j, str) and j.startswith("people:") for j in m)
                      or not any(str(r).startswith("group:") for r in rec.get("to_refs", []))):
                errs.append(f"part {p.get('seq')}: mentions are People refs (people:<row id>) and only on a group send")
    ap = rec.get("approval", {})
    if not ap.get("authority") or not ap.get("evidence_ref"):
        errs.append("approval needs authority (rule, decision or Akshay) and evidence_ref")
    if rec.get("voice") == "akshay" and not ap.get("covers_revision"):
        errs.append("Akshay-voice message needs approval.covers_revision (the draft revision he approved)")
    exp = rec.get("expect", [])
    if not isinstance(exp, list):
        errs.append("expect must be a list")
        exp = []
    for i, e in enumerate(exp):
        if not isinstance(e, dict) or not RE_PAGE.match(str(e.get("page", "")).replace("-", "")) or not e.get("property"):
            errs.append(f"expect[{i}] needs page (32-hex Notion id) and property")
        elif ("equals" in e) == bool(e.get("empty")):
            errs.append(f"expect[{i}] needs exactly one of equals or empty: true")
    errs += [f"privacy: {h}" for h in scan_privacy(rec)]
    return errs


def norm(v):
    """Normalise an observed Notion value for an exact compare."""
    if v is None:
        return ""
    if isinstance(v, list):
        return "|".join(sorted(norm(x) for x in v))
    return str(v).strip()


def expect_check(rec, observed):
    """observed maps "<page>:<property>" to the value read just now. Returns (ok, mismatches)."""
    bad = []
    for e in rec.get("expect", []):
        key = f"{e['page'].replace('-', '')}:{e['property']}"
        if key not in observed:
            bad.append(f"{e['property']}: not read")
            continue
        got = norm(observed[key])
        want = "" if e.get("empty") else norm(e["equals"])
        if got != want:
            bad.append(f"{e['property']}: expected '{want}', now '{got}'")
    return (not bad), bad


class Queue:
    def __init__(self, repo, branch, remote="origin"):
        self.branch, self.remote = branch, remote
        # Never switch the caller's checkout (it holds the routines being followed):
        # the queue branch lives in its own small repo under .git/outbox-wt/<branch>.
        gd = subprocess.run(["git", "-C", repo, "rev-parse", "--absolute-git-dir"],
                            capture_output=True, text=True, check=True).stdout.strip()
        self.repo = os.path.join(gd, "outbox-wt", branch)
        if not os.path.isdir(self.repo):
            os.makedirs(os.path.dirname(self.repo), exist_ok=True)
            url = subprocess.run(["git", "-C", repo, "remote", "get-url", remote],
                                 capture_output=True, text=True, check=True).stdout.strip()
            subprocess.run(["git", "init", "-q", self.repo], capture_output=True, check=True)
            subprocess.run(["git", "-C", self.repo, "remote", "add", remote, url], capture_output=True, check=True)
            for k, v in (("user.name", "Zoya outbox"), ("user.email", "outbox@localhost")):
                cur = subprocess.run(["git", "-C", repo, "config", k], capture_output=True, text=True).stdout.strip()
                subprocess.run(["git", "-C", self.repo, "config", k, cur or v], capture_output=True)

    def git(self, *a, check=True):
        r = subprocess.run(["git", "-C", self.repo, *a], capture_output=True, text=True)
        if check and r.returncode:
            raise RuntimeError(f"git {' '.join(a)}: {r.stderr.strip()}")
        return r

    def mode(self):
        return "dry" if self.branch.endswith("-dry") else "live"

    def _sync(self):
        r = self.git("fetch", self.remote, self.branch, check=False)
        if r.returncode:  # branch not on remote yet: start it
            self.git("checkout", "--orphan", self.branch, check=False)
            self.git("rm", "-rf", "--cached", ".", check=False)
            return False
        self.git("checkout", "-B", self.branch, f"{self.remote}/{self.branch}")
        return True

    def _path(self, rid):
        return os.path.join(self.repo, "queue", f"{rid}.json")

    def read(self, rid):
        p = self._path(rid)
        if not os.path.exists(p):
            return None
        with open(p) as f:
            return json.load(f)

    def all(self):
        d = os.path.join(self.repo, "queue")
        if not os.path.isdir(d):
            return []
        out = []
        for n in sorted(os.listdir(d)):
            if n.endswith(".json"):
                with open(os.path.join(d, n)) as f:
                    out.append(json.load(f))
        return out

    def _write_commit_push(self, rec, msg):
        errs = scan_privacy(rec)
        if errs:
            raise ValueError("privacy: " + "; ".join(errs))
        os.makedirs(os.path.join(self.repo, "queue"), exist_ok=True)
        with open(self._path(rec["id"]), "w") as f:
            json.dump(rec, f, indent=1, sort_keys=True)
            f.write("\n")
        self.git("add", f"queue/{rec['id']}.json")
        self.git("-c", "user.name=zoya-outbox", "-c", "user.email=outbox@localhost", "commit", "-qm", msg)
        r = self.git("push", "-q", self.remote, f"HEAD:refs/heads/{self.branch}", check=False)
        if r.returncode:
            raise Conflict(r.stderr.strip())

    def cas(self, rid, mutate, msg, tries=4):
        """Apply mutate(rec)->rec on the current remote tip; retry on a moved tip, re-checking each time."""
        for _ in range(tries):
            self._sync()
            rec = self.read(rid)
            new = mutate(rec)  # may raise to refuse
            try:
                self._write_commit_push(new, msg)
                return new
            except Conflict:
                continue
        raise Conflict(f"{rid}: remote kept moving")

    @staticmethod
    def event(rec, kind, **kw):
        rec.setdefault("history", []).append({"at": now_iso(), "event": kind, **kw})

    # --- producer side ---
    def create(self, rec):
        if rec.get("mode") != self.mode():
            raise ValueError(f"record mode {rec.get('mode')} does not match branch {self.branch}")
        errs = validate(rec)
        horizon = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(days=MAX_HORIZON_DAYS)).isoformat()
        if rec.get("not_before", "") > horizon:
            errs.append(f"not_before is more than {MAX_HORIZON_DAYS} days ahead: queue it closer to its send time")
        if errs:
            raise ValueError("; ".join(errs))

        def m(cur):
            if cur is not None:
                raise ValueError(f"{rec['id']} already exists (status {cur['status']}): same action_key, no second copy")
            for other in self.all():
                if other["action_key"] != rec["action_key"]:
                    continue
                if other["status"] in ("cancelled", "expired"):
                    continue
                # A blocked record that never reached a provider is closed: its action may be recomposed
                # under the same key (no ':r2' suffixes). One that reached a provider stays guarded.
                reached = any(a.get("provider_id") or a.get("result") in ("accepted", "unknown")
                              or any(v.get("provider_id") or v.get("result") in ("accepted", "unknown")
                                     for v in a.get("parts", {}).values())
                              for a in other.get("attempts", []))
                if other["status"] == "blocked" and not reached:
                    continue
                raise ValueError(f"action_key {rec['action_key']} already open as {other['id']}")
            new = dict(rec, status="queued", attempts=[], application={"state": "not_applicable_yet"})
            self.event(new, "queued")
            return new
        return self.cas(rec["id"], m, f"queue {rec['id']}")

    def withdraw(self, rid, by, reason):
        def m(rec):
            if rec is None:
                raise ValueError("no such record")
            if rec["status"] == "queued":
                rec["status"] = "cancelled"
                self.event(rec, "cancelled", by=by, reason=reason)
            elif rec["status"] in ("claimed", "unknown"):
                rec["withdraw_requested"] = {"by": by, "reason": reason, "at": now_iso()}
                self.event(rec, "withdraw_requested", by=by, reason=reason)
            else:
                raise ValueError(f"cannot withdraw a {rec['status']} record")
            return rec
        return self.cas(rid, m, f"withdraw {rid}")

    # --- sender side ---
    def due(self, now=None):
        now = now or now_iso()
        out = []
        for r in self.all():
            if r["status"] == "queued" and r["not_before"] <= now and r["mode"] == self.mode():
                if r["expires"] <= now:
                    continue
                out.append(r)
        return sorted(out, key=lambda r: r["not_before"])

    def claim(self, rid, owner):
        attempt = "att-" + "".join(secrets.choice("abcdefghjkmnpqrstuvwxyz") for _ in range(10))

        def m(rec):
            if rec is None or rec["status"] != "queued":
                raise ValueError(f"not claimable: {rec and rec['status']}")
            if rec["mode"] != self.mode():
                raise ValueError("mode mismatch: a dry record can never be sent live")
            if rec["expires"] <= now_iso():
                rec["status"] = "expired"
                self.event(rec, "expired")
                return rec
            rec["status"] = "claimed"
            rec["claim"] = {"owner": owner, "attempt": attempt, "at": now_iso()}
            rec["attempts"].append({"attempt": attempt, "owner": owner, "at": now_iso(), "parts": {}})
            self.event(rec, "claimed", owner=owner, attempt=attempt)
            return rec
        rec = self.cas(rid, m, f"claim {rid}")
        return rec

    def pre_send_check(self, rid, owner, attempt):
        """Call immediately before each provider call: still mine, not withdrawn, not expired."""
        self._sync()
        rec = self.read(rid)
        if rec and rec["status"] == "claimed" and not str(attempt).startswith("att-"):
            # 8 Dec 14:50 JST: a sender passed "--attempt 1" and read the refusal as lost ownership.
            return False, "bad attempt id: pass the claim.attempt value your claim printed (att-...)"
        if not rec or rec.get("claim", {}).get("attempt") != attempt or rec["status"] != "claimed":
            return False, "lost ownership"
        if rec.get("withdraw_requested"):
            return False, "withdraw requested"
        if rec["expires"] <= now_iso():
            return False, "expired"
        return True, "ok"

    def outcome(self, rid, owner, attempt, result, part=None, provider_id=None, evidence=None):
        def m(rec):
            if rec.get("claim", {}).get("attempt") != attempt:
                # A stale owner: record what it saw, change nothing else.
                self.event(rec, "late_outcome_from_stale_owner", owner=owner, attempt=attempt, result=result,
                           provider_id=provider_id)
                rec["needs_reconcile"] = True
                return rec
            att = next(a for a in rec["attempts"] if a["attempt"] == attempt)
            if part is not None:  # one WhatsApp part
                att["parts"][str(part)] = {"result": result, "provider_id": provider_id, "at": now_iso()}
                total = len(rec["content"]["parts"])
                # Completion counts accepted parts across ALL attempts (same set unsent_parts uses):
                # a resumed attempt that sends only the missing part completes the record.
                done = {p for a in rec["attempts"] for p, v in a.get("parts", {}).items() if v["result"] == "accepted"}
                if result == "unknown":
                    rec["status"] = "unknown"
                elif result in ("failed_retryable", "blocked"):
                    rec["status"] = result if result == "blocked" else self._retry_or_block(rec)
                elif len(done) == total:
                    rec["status"] = "accepted"
                self.event(rec, "part_outcome", part=part, result=result, provider_id=provider_id)
            else:
                if result == "failed_retryable":
                    rec["status"] = self._retry_or_block(rec)
                else:
                    rec["status"] = result
                att.update(result=result, provider_id=provider_id, evidence=evidence)
                self.event(rec, "outcome", result=result, provider_id=provider_id, evidence=evidence)
            if rec["status"] == "accepted":
                rec["application"] = {"state": "pending"}
            if rec["status"] != "claimed":
                rec.pop("claim", None)  # attempts keep owner and attempt id as evidence
            return rec
        return self.cas(rid, m, f"outcome {rid} {result}")

    def _retry_or_block(self, rec):
        if len(rec["attempts"]) >= MAX_ATTEMPTS:
            return "blocked"
        return "queued"  # eligible again next run; attempt history kept

    def unsent_parts(self, rec):
        sent = set()
        for a in rec.get("attempts", []):
            for p, v in a.get("parts", {}).items():
                if v["result"] == "accepted":
                    sent.add(int(p))
        return [p for p in rec["content"].get("parts", []) if int(p["seq"]) not in sent]

    def reconcile(self, rid, by, result, evidence):
        def m(rec):
            if rec["status"] not in ("unknown", "claimed") and not rec.get("needs_reconcile"):
                raise ValueError(f"nothing to reconcile ({rec['status']})")
            # A human or wake reconcile states the final truth: accepted, blocked and cancelled stick.
            # Only failed_retryable goes back to the queue (and blocks after MAX_ATTEMPTS).
            if result in ("accepted", "blocked", "cancelled"):
                rec["status"] = result
            elif result == "failed_retryable":
                rec["status"] = self._retry_or_block(rec)
            else:
                raise ValueError(f"reconcile result must be accepted, blocked, cancelled or failed_retryable, not {result}")
            rec.pop("claim", None)
            rec.pop("needs_reconcile", None)
            if rec["status"] == "accepted":
                rec["application"] = {"state": "pending"}
            self.event(rec, "reconciled", by=by, result=result, evidence=evidence)
            return rec
        return self.cas(rid, m, f"reconcile {rid}")

    # --- application (Notion logging) side ---
    def unapplied(self):
        self._sync()
        return [r for r in self.all() if r.get("application", {}).get("state") == "pending"]

    def applied(self, rid, activity):
        def m(rec):
            if rec.get("application", {}).get("state") != "pending":
                raise ValueError("not pending application")
            rec["application"] = {"state": "applied", "activity": activity, "at": now_iso()}
            self.event(rec, "applied", activity=activity)
            return rec
        return self.cas(rid, m, f"applied {rid}")

    def ledger(self, day):
        """Sends that count against the daily caps, by recipient ref, for one JST day (YYYY-MM-DD, Asia/Tokyo).

        Unit (CTO, 29 Nov): one logical record is one send, as Cadences counts it; a WhatsApp set
        of several parts counts once, like one mail. A record counts on the JST day of its first
        accepted or uncertain provider event, or of its live claim while in flight. Accepted parts
        count even if the record later went back to queued or to blocked.
        """
        self._sync()
        counts = {}
        for r in self.all():
            days = set()
            for a in r.get("attempts", []):
                parts = a.get("parts", {})
                for v in parts.values():
                    if v.get("result") in ("accepted", "unknown"):
                        days.add(jst_day(v["at"]))
                if not parts and a.get("result") in ("accepted", "unknown"):
                    days.add(jst_day(a["at"]))
            if r["status"] == "claimed" and r.get("claim"):
                days.add(jst_day(r["claim"]["at"]))
            if r["status"] == "unknown" and not days and r.get("attempts"):
                days.add(jst_day(r["attempts"][-1]["at"]))
            if day in days:
                for ref in r["to_refs"]:
                    counts[ref] = counts.get(ref, 0) + 1
        return counts


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--repo")
    ap.add_argument("--branch")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("create", "validate"):
        s = sub.add_parser(name); s.add_argument("file")
    s = sub.add_parser("due"); s.add_argument("--now")
    # --owner defaults to this chat's own session id, so a sender never invents one
    # (3 Dec 20:50 JST: an invented owner tripped the phone scan, the next was refused).
    own = os.environ.get("CLAUDE_CODE_REMOTE_SESSION_ID") or None
    s = sub.add_parser("claim"); s.add_argument("id"); s.add_argument("--owner", default=own, required=own is None)
    s = sub.add_parser("check"); s.add_argument("id"); s.add_argument("--owner", default=own, required=own is None); s.add_argument("--attempt", required=True)
    s = sub.add_parser("outcome"); s.add_argument("id"); s.add_argument("--owner", default=own, required=own is None)
    s.add_argument("--attempt", required=True); s.add_argument("--result", required=True)
    s.add_argument("--part", type=int); s.add_argument("--provider-id"); s.add_argument("--evidence")
    s = sub.add_parser("withdraw"); s.add_argument("id"); s.add_argument("--by", required=True); s.add_argument("--reason", required=True)
    s = sub.add_parser("reconcile"); s.add_argument("id"); s.add_argument("--by", required=True)
    s.add_argument("--result", required=True); s.add_argument("--evidence", required=True)
    sub.add_parser("unapplied")
    s = sub.add_parser("applied"); s.add_argument("id"); s.add_argument("--activity", required=True)
    s = sub.add_parser("expect"); s.add_argument("id"); s.add_argument("--observed", required=True)
    s = sub.add_parser("ledger"); s.add_argument("--day", required=True)
    a = ap.parse_args(argv)
    if a.cmd == "validate":
        print(json.dumps({"errors": validate(json.load(open(a.file)))}))
        return
    q = Queue(a.repo, a.branch)
    try:
        if a.cmd == "create": out = q.create(json.load(open(a.file)))
        elif a.cmd == "due":
            q._sync(); out = q.due(a.now)
        elif a.cmd == "claim": out = q.claim(a.id, a.owner)
        elif a.cmd == "check": out = dict(zip(("ok", "why"), q.pre_send_check(a.id, a.owner, a.attempt)))
        elif a.cmd == "outcome": out = q.outcome(a.id, a.owner, a.attempt, a.result, a.part, a.provider_id, a.evidence)
        elif a.cmd == "withdraw": out = q.withdraw(a.id, a.by, a.reason)
        elif a.cmd == "reconcile": out = q.reconcile(a.id, a.by, a.result, a.evidence)
        elif a.cmd == "unapplied": out = q.unapplied()
        elif a.cmd == "applied": out = q.applied(a.id, a.activity)
        elif a.cmd == "ledger": out = q.ledger(a.day)
        elif a.cmd == "expect":
            q._sync(); r = q.read(a.id)
            if r is None:
                raise ValueError("no such record")
            ok, bad = expect_check(r, json.load(open(a.observed)))
            out = {"ok": ok, "mismatches": bad}
        print(json.dumps(out, indent=1))
    except (ValueError, Conflict) as e:
        print(json.dumps({"error": str(e)})); sys.exit(2)


if __name__ == "__main__":
    main()
