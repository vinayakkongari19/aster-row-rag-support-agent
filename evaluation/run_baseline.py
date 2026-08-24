import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from app.retrieval.loader import load_chunks
from app.retrieval.retriever import Retriever

def main():
    cases=json.loads((ROOT/"evaluation/visible-cases.json").read_text())["cases"]
    retriever=Retriever(load_chunks(ROOT/"knowledge-base"))
    passed=0
    rows=[]
    for c in cases:
        query=" ".join(m["content"] for m in c["messages"])
        top=retriever.search(query,1)
        names=[r.chunk.filename for r in top]
        expected=c.get("expect",{}).get("required_sources",[])
        ok=bool(expected and any(x in names for x in expected))
        passed+=ok
        rows.append({"id":c["id"],"source_selected":names,"passed":ok})
    out={"passed":passed,"total":len(cases),"cases":rows}
    print(f"Baseline retrieval-only source-selection: {passed}/{len(cases)}")
    (ROOT/"evaluation/results/baseline.json").write_text(json.dumps(out,indent=2))
    return 0
if __name__=="__main__": raise SystemExit(main())
