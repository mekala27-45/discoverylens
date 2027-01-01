import html,json
from .analyze import to_dict
def markdown(result):
    d=to_dict(result); lines=["# Discovery report","",
      f"Participants: {d['participants']}  Segments: {len(d['segments'])}  "
      f"Saturated: {'yes' if d['saturated'] else 'not yet'}","",
      "## Opportunity ranking","",
      "| Theme | Opportunity | Participants | Mentions | Intensity | Workarounds | Pay signals |",
      "| --- | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for t in d["themes"]:
        lines.append(f"| {t['name']} | {t['opportunity']} | {len(t['participants'])}/{d['participants']} | "
                     f"{t['mentions']} | {t['intensity']} | {t['workarounds']} | {t['pay_signals']} |")
    lines+=["","## Evidence",""]
    for t in d["themes"][:5]:
        lines.append(f"### {t['name']}")
        for q in t["quotes"]: lines.append(f"- {q['participant']} ({q['segment']}): {q['text']}")
        lines.append("")
    lines+=["## Jobs to be done",""]
    lines+=[f"- {j['participant']} ({j['segment']}): {j['job']}" for j in d["jobs"]] or ["- none stated"]
    lines+=["","## Willingness to pay","",
      f"Median monthly equivalent stated: {d['pay_monthly_median'] if d['pay_monthly_median'] is not None else 'none stated'}",""]
    lines+=[f"- {p['participant']} ({p['segment']}): {p['evidence']}" for p in d["pay_signals"]]
    lines+=["","## Contradictions",""]
    lines+=[f"- {c['theme']}: {c['positive']} positive, {c['negative']} negative. {c['note']}"
            for c in d["contradictions"]] or ["- none"]
    lines+=["","## Saturation",""]
    lines+=[f"- {s['participant']}: new {', '.join(s['new_themes']) or 'none'}, cumulative {s['cumulative']}"
            for s in d["saturation"]]
    return "\n".join(lines)+"\n"
def html_report(result):
    d=to_dict(result)
    cards="".join(f"<article><h3>{html.escape(t['name'])}</h3><p>Opportunity {t['opportunity']} · "
      f"{len(t['participants'])}/{d['participants']} participants</p>"
      + "".join(f"<blockquote>{html.escape(q['text'])}<footer>{html.escape(q['participant'])}</footer></blockquote>"
                for q in t["quotes"]) + "</article>" for t in d["themes"])
    return ("<!doctype html><html lang='en'><head><meta charset='utf-8'>"
      "<title>Discovery report</title><style>body{font-family:system-ui;margin:2rem;max-width:60rem}"
      "article{border:1px solid #ccc;border-radius:12px;padding:1rem;margin:1rem 0}</style></head>"
      f"<body><h1>Discovery report</h1><p>{d['participants']} participants</p>{cards}</body></html>")
def json_report(result): return json.dumps(to_dict(result),indent=2)
