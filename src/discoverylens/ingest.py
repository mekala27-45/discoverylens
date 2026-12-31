import csv,io,json,re
from .models import Interview
from .redact import redact
class Refusal(Exception):
    def __init__(self,problems): self.problems=problems; super().__init__("; ".join(problems))
def _clean(v): return redact(str(v).strip())[0]
def _finish(rows):
    problems=[]; out=[]; seen=set()
    if not rows: problems.append("no interviews found")
    for i,r in enumerate(rows,1):
        p=str(r.get("participant","")).strip(); seg=str(r.get("segment","")).strip()
        turns=r.get("turns") or r.get("transcript") or ""
        if isinstance(turns,str): turns=[t.strip() for t in re.split(r"\n+|(?<=[.!?])\s+",turns) if t.strip()]
        turns=[_clean(t) for t in turns if str(t).strip()]
        if not p: problems.append(f"row {i}: participant is required")
        if p in seen: problems.append(f"row {i}: duplicate participant {p}")
        seen.add(p)
        if not seg: problems.append(f"row {i}: segment is required")
        if not turns: problems.append(f"row {i}: transcript is empty")
        date=str(r.get("date","")).strip()
        if date and not re.fullmatch(r"\d{4}-\d{2}-\d{2}",date): problems.append(f"row {i}: date must be YYYY-MM-DD")
        out.append(Interview(p,seg,date,turns,str(r.get("company_size","unknown")),str(r.get("role","unknown"))))
    if problems: raise Refusal(problems)
    return out
def load_text(text,fmt="auto"):
    text=text.strip()
    if not text: raise Refusal(["input is empty"])
    if "\x00" in text: raise Refusal(["input looks binary"])
    if fmt=="auto": fmt="json" if text[0] in "[{" else ("csv" if "," in text.splitlines()[0] and "participant" in text.splitlines()[0] else "text")
    if fmt=="json":
        try: data=json.loads(text)
        except json.JSONDecodeError as e: raise Refusal([f"invalid JSON: {e.msg} at line {e.lineno}"])
        rows=data.get("interviews",data) if isinstance(data,dict) else data
        if not isinstance(rows,list): raise Refusal(["JSON must be a list or an object with interviews"])
        return _finish(rows)
    if fmt=="csv":
        rows=list(csv.DictReader(io.StringIO(text)))
        if not rows or "participant" not in (rows[0] or {}): raise Refusal(["CSV needs participant, segment, transcript columns"])
        return _finish(rows)
    # plain text blocks: Participant: P1 | Segment: ops  then lines
    rows=[]; cur=None
    for line in text.splitlines():
        m=re.match(r"Participant:\s*([^|]+)(?:\|\s*Segment:\s*(.+))?$",line.strip(),re.I)
        if m:
            if cur: rows.append(cur)
            cur={"participant":m.group(1).strip(),"segment":(m.group(2) or "").strip(),"turns":[]}
        elif cur is not None and line.strip(): cur["turns"].append(line.strip())
        elif line.strip(): raise Refusal(["text blocks must start with Participant: name | Segment: name"])
    if cur: rows.append(cur)
    return _finish(rows)
def load_file(path):
    with open(path,encoding="utf-8") as f: return load_text(f.read())
