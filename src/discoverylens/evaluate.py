from .analyze import analyze,to_dict
from .ingest import Refusal,load_text
from .sample import SAMPLE
import json
def run_eval():
    checks=[]
    def check(name,ok): checks.append((name,bool(ok)))
    interviews=load_text(json.dumps(SAMPLE))
    result=analyze(interviews); d=to_dict(result)
    check("eight participants",d["participants"]==8)
    check("reporting ranks first",d["themes"][0]["name"]=="reporting")
    check("reporting reach at least six",len(d["themes"][0]["participants"])>=6)
    check("jobs extracted",len(d["jobs"])>=3)
    check("pay signals extracted",len(d["pay_signals"])>=4)
    check("pay median computed",d["pay_monthly_median"] is not None)
    check("workarounds found",len(d["workarounds"])>=4)
    check("contradiction flagged",any(c["theme"] in ("search","onboarding") for c in d["contradictions"]))
    check("redaction removes email","example.com" not in json.dumps(d))
    check("saturation tracked",len(d["saturation"])==8 and d["saturation"][-1]["cumulative"]>=8)
    check("segments split",len(d["segments"])==3)
    check("quotes carry participant",all(q["participant"] for t in d["themes"] for q in t["quotes"]))
    csv_text="participant,segment,transcript\nP1,ops,Reporting is painful\n"
    check("csv ingest",len(load_text(csv_text))==1)
    text="Participant: P1 | Segment: ops\nSearch is broken and confusing.\n"
    check("text ingest",len(load_text(text))==1)
    for bad in ["",json.dumps([{"participant":"P1"}]),
                json.dumps([{"participant":"P1","segment":"ops","turns":["x"]},
                            {"participant":"P1","segment":"ops","turns":["y"]}]),
                "{not json"]:
        try: load_text(bad); check("refusal",False)
        except Refusal: check("refusal",True)
    return checks
