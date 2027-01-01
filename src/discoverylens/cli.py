import argparse,json,os,sys
from .analyze import analyze,to_dict
from .evaluate import run_eval
from .ingest import Refusal,load_file,load_text
from .report import html_report,json_report,markdown
from .sample import SAMPLE
def main(argv=None):
    parser=argparse.ArgumentParser(prog="discoverylens",
        description="Turn discovery interview transcripts into ranked, evidence backed opportunities.")
    sub=parser.add_subparsers(dest="command",required=True)
    sub.add_parser("demo"); sub.add_parser("eval")
    a=sub.add_parser("analyze"); a.add_argument("path")
    a.add_argument("--format",choices=["markdown","html","json"],default="markdown")
    a.add_argument("--out")
    args=parser.parse_args(argv)
    try:
        if args.command=="eval":
            checks=run_eval(); failed=[n for n,ok in checks if not ok]
            for name,ok in checks: print(f"{'PASS' if ok else 'FAIL'} {name}")
            print(f"{len(checks)-len(failed)}/{len(checks)} gates passed")
            return 1 if failed else 0
        interviews=load_text(json.dumps(SAMPLE)) if args.command=="demo" else load_file(args.path)
        result=analyze(interviews)
        if args.command=="demo":
            d=to_dict(result); top=d["themes"][0]
            print(f"{d['participants']} participants, {len(d['segments'])} segments")
            print(f"Top opportunity: {top['name']} at {top['opportunity']} "
                  f"({len(top['participants'])}/{d['participants']} participants)")
            print(f"Jobs: {len(d['jobs'])}  Workarounds: {len(d['workarounds'])}  "
                  f"Pay signals: {len(d['pay_signals'])}  Median monthly: {d['pay_monthly_median']}")
            print(f"Contradictions: {', '.join(c['theme'] for c in d['contradictions']) or 'none'}")
            return 0
        text={"markdown":markdown,"html":html_report,"json":json_report}[args.format](result)
        if args.out:
            os.makedirs(args.out,exist_ok=True)
            ext={"markdown":"md","html":"html","json":"json"}[args.format]
            path=os.path.join(args.out,f"discovery-report.{ext}")
            with open(path,"w",encoding="utf-8") as f: f.write(text)
            print(path)
        else: print(text)
        return 0
    except Refusal as e:
        print("Refused input:",file=sys.stderr)
        for p in e.problems: print(f"- {p}",file=sys.stderr)
        return 2
if __name__=="__main__": raise SystemExit(main())
