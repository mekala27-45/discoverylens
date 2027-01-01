from collections import Counter,defaultdict
from .extract import extract_jobs,extract_pay,extract_workarounds
from .models import Quote,ThemeResult
from .themes import THEMES,intensity,match_themes,sentiment,WORKAROUND,PAY
def analyze(interviews):
    total=len(interviews); segments=sorted({i.segment for i in interviews})
    acc={}
    for name in THEMES:
        acc[name]={"mentions":0,"participants":set(),"segments":Counter(),"intensity":[],
                   "quotes":[],"workarounds":0,"pay":0,"positive":0,"negative":0}
    saturation=[]; seen=set()
    for iv in interviews:
        new=[]
        for turn in iv.turns:
            for name in match_themes(turn):
                a=acc[name]; a["mentions"]+=1; a["participants"].add(iv.participant)
                a["segments"][iv.segment]+=1; inten=intensity(turn); a["intensity"].append(inten)
                s=sentiment(turn)
                if s=="positive": a["positive"]+=1
                if s=="negative": a["negative"]+=1
                if any(k in turn.lower() for k in WORKAROUND): a["workarounds"]+=1
                if any(k in turn.lower() for k in PAY): a["pay"]+=1
                a["quotes"].append(Quote(iv.participant,iv.segment,name,turn,inten,s))
                if name not in seen: seen.add(name); new.append(name)
        saturation.append({"participant":iv.participant,"new_themes":sorted(new),"cumulative":len(seen)})
    themes=[]
    for name,a in acc.items():
        if not a["mentions"]: continue
        reach=len(a["participants"])/total
        avg=sum(a["intensity"])/len(a["intensity"])
        spread=len(a["segments"])/max(1,len(segments))
        workaround=min(1.0,a["workarounds"]/max(1,len(a["participants"])))
        pay=min(1.0,a["pay"]/max(1,len(a["participants"])))
        # Opportunity weights reach most, then pain, then paid and workaround proof.
        score=round(100*(0.34*reach+0.28*avg+0.14*spread+0.12*workaround+0.12*pay),1)
        quotes=sorted(a["quotes"],key=lambda q:-q.intensity)[:3]
        themes.append(ThemeResult(name,a["mentions"],sorted(a["participants"]),dict(a["segments"]),
            round(avg,3),score,quotes,a["workarounds"],a["pay"],a["positive"],a["negative"]))
    themes.sort(key=lambda t:(-t.opportunity,t.name))
    contradictions=[]
    for t in themes:
        if t.positive and t.negative:
            contradictions.append({"theme":t.name,"positive":t.positive,"negative":t.negative,
                "note":"participants disagree on this theme; check segment split before acting"})
    seg_rows=[]
    for seg in segments:
        members=[i for i in interviews if i.segment==seg]
        counts=Counter()
        for iv in members:
            for turn in iv.turns: counts.update(match_themes(turn))
        seg_rows.append({"segment":seg,"participants":len(members),
                         "top_themes":[{"theme":k,"mentions":v} for k,v in counts.most_common(3)]})
    pay=extract_pay(interviews)
    monthly=[a["monthly_equivalent"] for p in pay for a in p["amounts"]]
    return {"participants":total,"segments":seg_rows,"themes":themes,"jobs":extract_jobs(interviews),
            "workarounds":extract_workarounds(interviews),"pay_signals":pay,
            "pay_monthly_median":_median(monthly),"contradictions":contradictions,
            "saturation":saturation,
            "saturated": bool(saturation and not saturation[-1]["new_themes"] and total>=5)}
def _median(values):
    if not values: return None
    s=sorted(values); n=len(s)
    return s[n//2] if n%2 else round((s[n//2-1]+s[n//2])/2,2)
def to_dict(result):
    return {"participants":result["participants"],"segments":result["segments"],
      "themes":[{"name":t.name,"mentions":t.mentions,"participants":t.participants,
        "participant_share":round(len(t.participants)/result["participants"],3),
        "segments":t.segments,"intensity":t.intensity,"opportunity":t.opportunity,
        "workarounds":t.workarounds,"pay_signals":t.pay_signals,
        "positive":t.positive,"negative":t.negative,
        "quotes":[{"participant":q.participant,"segment":q.segment,"text":q.text,
                   "intensity":q.intensity,"sentiment":q.sentiment} for q in t.quotes]}
        for t in result["themes"]],
      "jobs":result["jobs"],"workarounds":result["workarounds"],
      "pay_signals":result["pay_signals"],"pay_monthly_median":result["pay_monthly_median"],
      "contradictions":result["contradictions"],"saturation":result["saturation"],
      "saturated":result["saturated"]}
