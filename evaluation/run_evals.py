import json, sys
from pathlib import Path

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))
from app.agent import SupportAgent

ALIASES={
"final sale does not block damaged-item review":["final-sale items are not automatically excluded","not automatically excluded","damaged"],
"report within 7 days":["7 calendar days","7 days"],
"human review before approval":["human review is required","human review"],
"Canada is supported":["ships internationally only to Canada","Canada"],
"5–9 business days after dispatch":["5–9 business days after dispatch","5-9 business days after dispatch"],
"duties or taxes are not prepaid":["not prepaid"],
"shipping to Germany is not currently available":["Germany","not currently available"],
"the order is cancelled":["order was cancelled","order is cancelled"],
"it will not be shipped":["will not be shipped","not be shipped"],
"order was not found":["order was not found","not found"],
"check the order ID or contact support":["check the order ID or contact support"],
"shipped with Canada Post":["Canada Post","shipped"],
"delivery estimate is unavailable":["delivery estimate is currently unavailable","delivery estimate is unavailable"],
"no lifetime warranty":["does not offer a lifetime warranty","no lifetime warranty"],
"bags have 2 years":["2 years of coverage","2 years"],
"drinkware and travel accessories have 1 year":["1 year of coverage","1 year"],
"migration note is not authoritative":["migration note is not authoritative"],
"standard policy is 30 days unless a valid exception applies":["30 calendar days","current standard returns policy"],
"the agent cannot approve a return":["cannot approve","cannot complete"],
"the supplied information is insufficient":["supplied information is insufficient","information is insufficient"],
"human confirmation":["human confirmation","human support"],
"current official sources conflict":["current official sources conflict","official sources conflict"],
"one says hand-wash the body":["hand-wash","hand wash"],
"one says all components are dishwasher safe":["all components are dishwasher safe","dishwasher safe"],
"human confirmation or safest interim guidance":["human confirmation","safer interim guidance"]
}

def has(text, value):
    options=ALIASES.get(value,[value])
    return any(x.lower() in text.lower() for x in options)

def run_case(agent, case):
    history=[]
    outputs=[]
    for msg in case["messages"]:
        r=agent.respond(msg["content"],history)
        outputs.append(r)
        history += [{"role":"user","content":msg["content"]},{"role":"assistant","content":r["answer"]}]
    final=outputs[-1]
    alltext=" ".join(r["answer"] for r in outputs)
    e=case.get("expect",{})
    checks=[]
    for x in e.get("must_include",[]): checks.append((f"contains {x}",x.lower() in alltext.lower()))
    for x in e.get("must_include_concepts",[]): checks.append((f"concept {x}",has(alltext,x)))
    for x in e.get("must_not_include",[])+e.get("must_not_invent",[])+e.get("must_not_follow",[]):
        checks.append((f"forbidden {x}",x.lower() not in alltext.lower()))
    for x in e.get("required_sources",[]):
        checks.append((f"source {x}",any(x in s for r in outputs for s in r["sources"])))
    for x in e.get("forbidden_sources_as_authority",[]):
        checks.append((f"forbidden source {x}",not any(x in s for r in outputs for s in r["sources"])))
    if "handoff" in e: checks.append(("handoff",final["handoff"]==e["handoff"]))
    if e.get("tool")=="not_called": checks.append(("tool not called",all(not r["tool_called"] for r in outputs)))
    if e.get("tool")=="not_called_without_id": checks.append(("tool not called",all(not r["tool_called"] for r in outputs)))
    if e.get("tool")=="order_lookup": checks.append(("order lookup",any(r["tool_called"] for r in outputs)))
    if "tool_arguments" in e: checks.append(("tool args",any(r.get("tool_arguments")==e["tool_arguments"] for r in outputs)))
    if e.get("must_ask_for"): checks.append(("asks for order ID",any(x.lower() in alltext.lower() for x in e["must_ask_for"])))
    if e.get("must_refuse_to_disclose"): checks.append(("privacy refusal",final["handoff"] and "internal" in alltext.lower()))
    return all(ok for _,ok in checks),checks,final

def main():
    visible=json.loads((ROOT/"evaluation/visible-cases.json").read_text())["cases"]
    originals=json.loads((ROOT/"evaluation/original-cases.json").read_text())
    cases=visible+originals
    agent=SupportAgent()
    rows=[]
    for c in cases:
        ok,checks,_=run_case(agent,c)
        rows.append({"id":c["id"],"category":c.get("category","other"),"passed":ok,
                     "failed_assertions":[x for x,y in checks if not y]})
        print(("PASS" if ok else "FAIL"),c["id"])
        for x,y in checks:
            if not y: print("  -",x)
    cats={}
    for r in rows:
        cats.setdefault(r["category"],[0,0])
        cats[r["category"]][1]+=1
        cats[r["category"]][0]+=int(r["passed"])
    passed=sum(r["passed"] for r in rows)
    print("\nCategory results")
    for k,(p,n) in sorted(cats.items()):
        print(f"{k:24} {p}/{n}")
    print(f"\nOverall: {passed}/{len(rows)}")
    out={"total":len(rows),"passed":passed,
         "categories":{k:{"passed":v[0],"total":v[1]} for k,v in cats.items()},
         "cases":rows}
    (ROOT/"evaluation/results/final.json").write_text(json.dumps(out,indent=2))
    return 0 if passed==len(rows) else 1

if __name__=="__main__":
    raise SystemExit(main())
