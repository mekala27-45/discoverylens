THEMES={
 "onboarding":["onboard","setup","getting started","first week","training new","ramp"],
 "reporting":["report","dashboard","export","spreadsheet","metrics","chart"],
 "collaboration":["share","comment","handoff","approval","assign","notify","team"],
 "performance":["slow","lag","timeout","loading","crash","freeze"],
 "pricing":["price","pricing","cost","expensive","budget","invoice","billing"],
 "integrations":["integrat","sync","api","import","connect","salesforce","slack"],
 "search":["search","find","filter","locate","discover"],
 "support":["support","help desk","ticket","response time","documentation"],
 "automation":["manual","automate","repetitive","copy paste","reminder","workflow"],
 "trust":["permission","audit","security","compliance","access control","privacy"],
}
PAIN=["frustrat","painful","annoying","hate","broken","waste","hours","every day","blocker","nightmare","struggle","difficult","confusing","missing","cannot","can't","never works"]
POSITIVE=["love","works well","easy","smooth","happy","great","fast enough","no problem","fine"]
WORKAROUND=["spreadsheet","workaround","manually","copy paste","email myself","sticky note","side doc","shadow","we built","script"]
PAY=["would pay","willing to pay","budget","pay extra","worth paying","paid for","spend"]
def match_themes(text):
    low=text.lower(); return [name for name,keys in THEMES.items() if any(k in low for k in keys)]
def intensity(text):
    low=text.lower(); hits=sum(1 for w in PAIN if w in low)
    return min(1.0,0.35+0.22*hits) if hits else 0.3
def sentiment(text):
    low=text.lower(); neg=sum(1 for w in PAIN if w in low); pos=sum(1 for w in POSITIVE if w in low)
    return "negative" if neg>pos else ("positive" if pos>neg else "neutral")
