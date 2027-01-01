import re
PATTERNS=[
 (re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+"),"[email]"),
 (re.compile(r"\b(?:\+?\d[\s-]?){7,}\d\b"),"[phone]"),
 (re.compile(r"https?://\S+"),"[link]"),
 (re.compile(r"\b(?:sk|pk|ghp|xox[baprs])[-_][A-Za-z0-9_-]{8,}\b"),"[secret]"),
 (re.compile(r"\b\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}\b"),"[card]"),
]
def redact(text):
    count=0
    for pat,repl in PATTERNS:
        text,n=pat.subn(repl,text); count+=n
    return text,count
