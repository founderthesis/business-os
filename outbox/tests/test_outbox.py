"""Fault fixtures for the outbox (Codex OUTBOX-20261128 item 13). Offline: a local bare repo, no providers."""
import json, os, subprocess, sys, tempfile, unittest
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import outbox
from outbox import Queue, Conflict, validate

def git(*a, cwd=None):
    subprocess.run(["git", *a], cwd=cwd, check=True, capture_output=True)

def rec(rid="m1", channel="email", mode="dry", voice="zoya", **kw):
    r = {"id": rid, "action_key": kw.pop("action_key", f"eng-x:reply:{rid}"), "mode": mode, "channel": channel,
         "sender_identity": "zoya-inbox", "voice": voice, "to_refs": ["people:abc"], "cc_refs": ["people:def"],
         "thread_ref": "msg:INBOX:1481", "rule_version": "wording@3fa19a30:2026-11-28",
         "approval": {"authority": "rule: Joining the call (decision 695)", "evidence_ref": "notion:42619a301a7f81dd"},
         "not_before": "2026-01-01T00:00:00+00:00", "expires": "2099-01-01T00:00:00+00:00"}
    if channel == "email":
        r["content"] = {"subject": "Re: recording", "html": "<p>hi Shweta</p>", "text": "hi Shweta"}
    else:
        r["content"] = {"parts": [{"seq": 1, "text": "hi Naresh ji"}, {"seq": 2, "text": "this is Akshay Datt"}]}
    r.update(kw)
    return r

class T(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.remote = os.path.join(self.d, "remote.git")
        git("init", "-q", "--bare", self.remote)
        self.a = self.clone("a"); self.b = self.clone("b")
        self.qa = Queue(self.a, "zoya-outbox-dry"); self.qb = Queue(self.b, "zoya-outbox-dry")

    def clone(self, name):
        p = os.path.join(self.d, name)
        git("clone", "-q", self.remote, p)
        return p

    def test_quoted_chain_refused(self):
        # Decision 766: records hold only our own text; the sender adds the chain at send time.
        for html, text in (('<p>hi</p><div class="gmail_quote">theirs</div>', "hi"),
                           ("<p>hi</p><blockquote>theirs</blockquote>", "hi"),
                           ("<p>hi</p>", "hi\n\nOn Tue, 8 Dec 2026 at 11:16 UTC, Sourav Saha wrote:\n\ntheirs"),
                           ("<p>hi</p>", "hi\n> theirs")):
            r = rec(content={"subject": "s", "html": html, "text": text})
            self.assertTrue(any("quoted chain" in e for e in validate(r)), text)
        ok = "we wrote this on Tuesday and you replied > yesterday"
        self.assertEqual(validate(rec(content={"subject": "s", "html": "<p>" + ok + "</p>", "text": ok})), [])

    def test_privacy_blocks_contact_details(self):
        for bad in ("write to x.y@example.com", "call +91 98100 07690", "ping @kaustubh", "https://wa.me/9198"):
            r = rec(content={"subject": "s", "html": bad, "text": bad})
            self.assertTrue(any("privacy" in e for e in validate(r)), bad)
        self.assertEqual(validate(rec()), [])
        ok = "your room: zencastr.com/record/akshaydatt/chat-on-291126-150000-am and https://zencastr.com/record/x/chat-on-123456-654321-pm"
        self.assertEqual(validate(rec(content={"subject": "s", "html": ok, "text": ok})), [])

    def test_expect_compare_is_exact(self):
        pg = "42419a301a7f8199a597edb465333891"
        r = rec(expect=[{"page": pg, "property": "Status", "equals": "Booked"},
                        {"page": pg, "property": "Transcript", "empty": True}])
        self.assertEqual(validate(r), [])
        self.assertEqual(outbox.expect_check(r, {pg + ":Status": "Booked", pg + ":Transcript": ""}), (True, []))
        ok, bad = outbox.expect_check(r, {pg + ":Status": "Recorded", pg + ":Transcript": ""})
        self.assertFalse(ok); self.assertIn("Recorded", bad[0])
        ok, bad = outbox.expect_check(r, {pg + ":Status": "Booked"})
        self.assertFalse(ok); self.assertIn("not read", bad[0])
        self.assertTrue(validate(rec(expect=[{"page": pg, "property": "Status"}])))
        self.assertTrue(validate(rec(expect=[{"page": "x", "property": "Status", "equals": "a"}])))

    def test_caller_checkout_untouched(self):
        open(os.path.join(self.a, "keep.txt"), "w").write("x")
        git("add", "keep.txt", cwd=self.a); git("commit", "-qm", "k", cwd=self.a)
        head = subprocess.run(["git", "-C", self.a, "rev-parse", "HEAD"], capture_output=True, text=True).stdout
        self.qa.create(rec("m7")); self.qa.claim("m7", "s")
        self.assertTrue(os.path.exists(os.path.join(self.a, "keep.txt")))
        self.assertEqual(head, subprocess.run(["git", "-C", self.a, "rev-parse", "HEAD"], capture_output=True, text=True).stdout)

    def test_horizon_refused(self):
        with self.assertRaises(ValueError):
            self.qa.create(rec("m9", not_before="2098-01-01T00:00:00+00:00"))

    def test_akshay_voice_needs_revision_approval(self):
        r = rec(channel="whatsapp", voice="akshay")
        self.assertTrue(any("covers_revision" in e for e in validate(r)))

    def test_dry_record_never_on_live_branch(self):
        live = Queue(self.a, "zoya-outbox")
        with self.assertRaises(ValueError):
            live.create(rec(mode="dry"))

    def test_duplicate_action_key_refused(self):
        self.qa.create(rec("m1"))
        with self.assertRaises(ValueError):
            self.qb.create(rec("m2", action_key="eng-x:reply:m1"))

    def test_two_claimants_only_one_wins(self):
        self.qa.create(rec("m1"))
        c1 = self.qa.claim("m1", "sender-A")
        with self.assertRaises(ValueError):
            self.qb.claim("m1", "sender-B")
        self.assertEqual(c1["claim"]["owner"], "sender-A")

    def test_rejected_push_reloads_and_rechecks(self):
        self.qa.create(rec("m1"))
        # B has a stale view; A claims first; B's claim must see A's claim after reload and refuse.
        self.qb._sync()
        self.qa.claim("m1", "A")
        with self.assertRaises(ValueError):
            self.qb.claim("m1", "B")

    def test_acceptance_then_receipt_failure_is_unknown_and_held(self):
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        r = self.qa.outcome("m1", "A", c["claim"]["attempt"], "unknown", evidence="timeout after send call")
        self.assertEqual(r["status"], "unknown")
        self.assertEqual(self.qa.due(), [])  # never re-sent while unknown
        r = self.qb.reconcile("m1", "cto", "accepted", "found in Sent, msgid abc")
        self.assertEqual(r["status"], "accepted")
        self.assertEqual(r["application"]["state"], "pending")

    def test_stale_owner_cannot_change_state(self):
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        self.qb.reconcile("m1", "cto", "failed_retryable", "A presumed dead, nothing in Sent")
        r = self.qa.outcome("m1", "A", c["claim"]["attempt"], "accepted", provider_id="late")
        self.assertTrue(r.get("needs_reconcile"))
        self.assertEqual(r["status"], "queued")
        ok, why = self.qa.pre_send_check("m1", "A", c["claim"]["attempt"])
        self.assertFalse(ok)

    def test_wrong_attempt_value_is_named_not_lost_ownership(self):
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        ok, why = self.qa.pre_send_check("m1", "A", "1")
        self.assertFalse(ok); self.assertTrue(why.startswith("bad attempt id"))
        ok, why = self.qa.pre_send_check("m1", "A", c["claim"]["attempt"])
        self.assertTrue(ok)

    def test_cancellation_after_claim_stops_send(self):
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        self.qb.withdraw("m1", "wake chat", "guest replied")
        ok, why = self.qa.pre_send_check("m1", "A", c["claim"]["attempt"])
        self.assertFalse(ok); self.assertEqual(why, "withdraw requested")

    def test_retryable_failure_returns_then_blocks(self):
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        r = self.qa.outcome("m1", "A", c["claim"]["attempt"], "failed_retryable", evidence="503")
        self.assertEqual(r["status"], "queued")
        c = self.qa.claim("m1", "A")
        r = self.qa.outcome("m1", "A", c["claim"]["attempt"], "failed_retryable", evidence="503")
        self.assertEqual(r["status"], "blocked")

    def test_partial_whatsapp_resumes_only_unsent_part(self):
        self.qa.create(rec("w1", channel="whatsapp"))
        c = self.qa.claim("w1", "A")
        att = c["claim"]["attempt"]
        r = self.qa.outcome("w1", "A", att, "accepted", part=1, provider_id="wa1")
        self.assertEqual(r["status"], "claimed")
        r = self.qa.outcome("w1", "A", att, "failed_retryable", part=2, evidence="engine offline")
        self.assertEqual(r["status"], "queued")
        self.assertEqual([p["seq"] for p in self.qa.unsent_parts(r)], [2])
        # attempt B sends only part 2 and completes the record (Codex CX-20261129T0800 #1)
        c2 = self.qb.claim("w1", "B")
        att2 = c2["claim"]["attempt"]
        r = self.qb.outcome("w1", "B", att2, "accepted", part=2, provider_id="wa2")
        self.assertEqual(r["status"], "accepted")
        self.assertEqual(r["application"]["state"], "pending")
        ids = sorted(v["provider_id"] for a in r["attempts"] for v in a["parts"].values() if v["result"] == "accepted")
        self.assertEqual(ids, ["wa1", "wa2"])
        self.assertEqual(self.qb.unsent_parts(r), [])
        # the accepted part 1 counted on its JST day even while the record was queued
        self.assertEqual(self.qa.ledger(outbox.jst_day(r["attempts"][0]["parts"]["1"]["at"]))["people:abc"], 1)

    def test_partial_whatsapp_unknown_part_holds(self):
        self.qa.create(rec("w2", channel="whatsapp"))
        c = self.qa.claim("w2", "A"); att = c["claim"]["attempt"]
        self.qa.outcome("w2", "A", att, "accepted", part=1, provider_id="wa1")
        r = self.qa.outcome("w2", "A", att, "unknown", part=2)
        self.assertEqual(r["status"], "unknown")
        with self.assertRaises(ValueError):
            self.qb.claim("w2", "B")

    def test_ledger_uses_jst_day(self):
        self.assertEqual(outbox.jst_day("2026-11-28T23:50:00+00:00"), "2026-11-29")  # 08:50 JST
        self.assertEqual(outbox.jst_day("2026-11-29T00:10:00+00:00"), "2026-11-29")  # 09:10 JST
        self.assertEqual(outbox.jst_day("2026-11-28T14:59:00+00:00"), "2026-11-28")  # 23:59 JST
        self.assertEqual(outbox.jst_day("2026-11-28T15:00:00+00:00"), "2026-11-29")  # JST midnight

    def test_caps_count_inflight_and_unknown(self):
        self.qa.create(rec("m1")); self.qa.create(rec("m2", action_key="k2"))
        c1 = self.qa.claim("m1", "A"); self.qa.claim("m2", "A")
        self.qa.outcome("m1", "A", c1["claim"]["attempt"], "unknown")
        day = outbox.jst_day(c1["claim"]["at"])
        self.assertEqual(self.qb.ledger(day)["people:abc"], 2)

    def test_reconcile_blocked_stays_blocked(self):
        # Vobiz 30 Nov: a wake reconciled a record "blocked" and the next sender run claimed it again.
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        self.qa.outcome("m1", "B", "att-stale", "blocked")  # a stale owner flags needs_reconcile
        r = self.qa.reconcile("m1", "wake", "blocked", "superseded by m1-r2")
        self.assertEqual(r["status"], "blocked")
        self.assertEqual([x["id"] for x in self.qa.due()], [])

    def test_reconcile_failed_retryable_requeues(self):
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        r = self.qa.reconcile("m1", "wake", "failed_retryable", "provider 503")
        self.assertEqual(r["status"], "queued")

    def test_blocked_unsent_action_key_reusable(self):
        self.qa.create(rec("m1", action_key="eng-x:reply:k"))
        c = self.qa.claim("m1", "A")
        self.qa.outcome("m1", "A", c["claim"]["attempt"], "blocked", evidence="wording")
        self.qa.create(rec("m2", action_key="eng-x:reply:k"))  # recomposed, same key
        self.assertEqual(self.qa.read("m2")["status"], "queued")

    def test_blocked_after_provider_contact_key_guarded(self):
        self.qa.create(rec("m1", action_key="eng-x:reply:k"))
        c = self.qa.claim("m1", "A")
        self.qa.outcome("m1", "A", c["claim"]["attempt"], "unknown", provider_id="p1")
        self.qa.reconcile("m1", "wake", "blocked", "unclear")
        with self.assertRaises(ValueError):
            self.qa.create(rec("m2", action_key="eng-x:reply:k"))

    def test_application_pending_until_applied(self):
        self.qa.create(rec("m1"))
        c = self.qa.claim("m1", "A")
        self.qa.outcome("m1", "A", c["claim"]["attempt"], "accepted", provider_id="x")
        self.assertEqual([r["id"] for r in self.qb.unapplied()], ["m1"])
        self.qb.applied("m1", "notion:act1")
        self.assertEqual(self.qa.unapplied(), [])

    def test_expired_not_sent(self):
        self.qa.create(rec("m1", expires="2026-01-02T00:00:00+00:00"))
        self.assertEqual(self.qa.due(), [])

if __name__ == "__main__":
    unittest.main()


def test_attachments_by_reference_only():
    import outbox as ob
    base = {"id": "x", "action_key": "k", "mode": "dry", "channel": "email", "sender_identity": "zoya-inbox",
            "voice": "zoya", "to_refs": ["person:abc"], "thread_ref": "INBOX:1",
            "content": {"subject": "s", "html": "<p>h</p>", "text": "h",
                        "attachments": [{"source_message_id": "INBOX:2", "attachment_index": 0}]},
            "approval": {"authority": "rule", "evidence_ref": "e"}, "rule_version": "v",
            "not_before": "2026-12-14T00:00:00+00:00", "expires": "2026-12-15T00:00:00+00:00"}
    assert not [e for e in ob.validate(base) if "attach" in e]
    bad = dict(base, content=dict(base["content"], attachments=[{"filename": "t.txt", "data": "aGk="}]))
    assert [e for e in ob.validate(bad) if "attach" in e]
    adr = dict(base, sender_identity="ad@")
    assert [e for e in ob.validate(adr) if "zoya-inbox only" in e]


def test_whatsapp_mentions_are_people_refs_on_group_only():
    import outbox as ob
    base = {"id": "m1", "action_key": "k", "mode": "send", "channel": "whatsapp", "sender_identity": "whatsapp",
            "voice": "zoya", "to_refs": ["group:Zoya <> Video Team"], "status": "queued",
            "content": {"parts": [{"seq": 1, "text": "Zoya ✨ @Ajab: Intro due today", "mentions": ["people:abc"]}]},
            "approval": {"authority": "standing", "evidence_ref": "decision 763"}}
    errs = ob.validate(base)
    assert not any("mentions" in e for e in errs), errs
    bad = json_copy(base); bad["content"]["parts"][0]["mentions"] = ["919800000000@c.us"]
    assert any("mentions" in e for e in ob.validate(bad))
    solo = json_copy(base); solo["to_refs"] = ["people:abc"]
    assert any("mentions" in e for e in ob.validate(solo))


def json_copy(d):
    import json
    return json.loads(json.dumps(d))
