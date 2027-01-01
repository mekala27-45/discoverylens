import re
from .themes import WORKAROUND,PAY
JOB_PATTERNS=[
 re.compile(r"when (.+?),? i (?:want|need) (?:to )?(.+?)(?: so (?:that )?(.+))?[.!?]?$",re.I),
 re.compile(r"i (?:want|need) (?:to )?(.+?) so (?:that )?(.+?)[.!?]?$",re.I),
 re.compile(r"my job is (?:to )?(.+?)[.!?]?$",re.I),
]
MONEY=re.compile(r"\$\s?([\d,]+(?:\.\d+)?)\s*(k|thousand)?\s*(?:/|per\s+)?(month|mo|year|yr|seat|user)?",re.I)
def extract_jobs(interviews):
    jobs=[]
    for iv in interviews:
        for turn in iv.turns:
            for pat in JOB_PATTERNS:
                m=pat.search(turn.strip())
                if m:
                    groups=[g.strip(" .") for g in m.groups() if g]
                    jobs.append({"participant":iv.participant,"segment":iv.segment,
                                 "job":" ".join(groups),"evidence":turn})
                    break
    return jobs
def extract_pay(interviews):
    out=[]
    for iv in interviews:
        for turn in iv.turns:
            low=turn.lower()
            if any(k in low for k in PAY) or MONEY.search(turn):
                amounts=[]
                for m in MONEY.finditer(turn):
                    value=float(m.group(1).replace(",",""))*(1000 if m.group(2) else 1)
                    period=(m.group(3) or "unspecified").lower()
                    monthly=value/12 if period in ("year","yr") else value
                    amounts.append({"amount":value,"period":period,"monthly_equivalent":round(monthly,2)})
                out.append({"participant":iv.participant,"segment":iv.segment,"evidence":turn,"amounts":amounts})
    return out
def extract_workarounds(interviews):
    out=[]
    for iv in interviews:
        for turn in iv.turns:
            if any(k in turn.lower() for k in WORKAROUND):
                out.append({"participant":iv.participant,"segment":iv.segment,"evidence":turn})
    return out
