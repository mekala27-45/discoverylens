import json,unittest
from discoverylens.analyze import analyze,to_dict
from discoverylens.evaluate import run_eval
from discoverylens.extract import extract_jobs,extract_pay
from discoverylens.ingest import Refusal,load_text
from discoverylens.redact import redact
from discoverylens.report import html_report,markdown
from discoverylens.sample import SAMPLE
class IngestTests(unittest.TestCase):
    def test_json_sample(self): self.assertEqual(len(load_text(json.dumps(SAMPLE))),8)
    def test_csv(self):
        rows=load_text("participant,segment,transcript\nP1,ops,Search is broken\n")
        self.assertEqual(rows[0].segment,"ops")
    def test_text_blocks(self):
        rows=load_text("Participant: P1 | Segment: ops\nReporting is painful.\nParticipant: P2 | Segment: sales\nPricing is expensive.\n")
        self.assertEqual(len(rows),2)
    def test_refusals_list_problems(self):
        with self.assertRaises(Refusal) as ctx: load_text(json.dumps([{"participant":""}]))
        self.assertGreaterEqual(len(ctx.exception.problems),2)
    def test_bad_date_refused(self):
        with self.assertRaises(Refusal):
            load_text(json.dumps([{"participant":"P1","segment":"ops","date":"Dec 1","turns":["x"]}]))
    def test_redaction(self):
        text,n=redact("mail a@b.com or https://x.example/y")
        self.assertNotIn("a@b.com",text); self.assertEqual(n,2)
class AnalysisTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.result=analyze(load_text(json.dumps(SAMPLE))); cls.d=to_dict(cls.result)
    def test_reporting_first(self): self.assertEqual(self.d["themes"][0]["name"],"reporting")
    def test_opportunity_range(self):
        self.assertTrue(all(0<=t["opportunity"]<=100 for t in self.d["themes"]))
    def test_sorted(self):
        scores=[t["opportunity"] for t in self.d["themes"]]
        self.assertEqual(scores,sorted(scores,reverse=True))
    def test_jobs(self): self.assertGreaterEqual(len(self.d["jobs"]),3)
    def test_pay_median(self): self.assertEqual(self.d["pay_monthly_median"],200.0)
    def test_contradictions(self):
        names={c["theme"] for c in self.d["contradictions"]}
        self.assertTrue({"search","onboarding"}<=names)
    def test_no_email_anywhere(self): self.assertNotIn("example.com",json.dumps(self.d))
    def test_saturation_monotonic(self):
        vals=[s["cumulative"] for s in self.d["saturation"]]
        self.assertEqual(vals,sorted(vals))
    def test_markdown(self): self.assertIn("Opportunity ranking",markdown(self.result))
    def test_html_escapes(self):
        rows=load_text(json.dumps([{"participant":"P1","segment":"ops",
            "turns":["<script>alert(1)</script> reporting is painful"]}]))
        self.assertNotIn("<script>alert",html_report(analyze(rows)))
    def test_eval_all_pass(self): self.assertTrue(all(ok for _,ok in run_eval()))
    def test_pay_yearly_normalized(self):
        rows=load_text(json.dumps([{"participant":"P1","segment":"ops",
            "turns":["We would pay $1,200 per year for reporting."]}]))
        self.assertEqual(extract_pay(rows)[0]["amounts"][0]["monthly_equivalent"],100.0)
if __name__=="__main__": unittest.main()
