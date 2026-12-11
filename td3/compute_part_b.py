"""TD3 Pair B: offline, trace-backed outcome and decision replay.
Run from the root: python3 td3/compute_part_b.py
Part A's original tables are preserved. No model calls are made.
"""
import csv
import importlib.util
import json
import math
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
from compute_part_a import read_csv, latest, value, cost_call, withdraw, CASES, fmt, SMALL, LARGE, DAY, COHERE, QWEN, DOTS
from vote_td2 import vote_k_sur_n

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
ERROR, ABSTAIN = D("200"), D("2")  # lecture 3 illustrative customer-facing scenario, USD
FAMILIES = {
    "F1": "C01 C04 C05 C06 C07 C20",
    "F2": "C02 C08 C09 C11",
    "F2b": "C10 C18",
    "F3": "C03 C12 C13 C14",
    "combinations": "C15 C16 C17 C19",
}
FAMILY = {c: f for f, cases in FAMILIES.items() for c in cases.split()}
ROUTE = "routing_td2"
CONFIGS = [
    ("gpt_oss_20b", [SMALL], 1),
    ("gpt_oss_120b", [LARGE], 1),
    ("day_model", [DAY], 1),
    ("quorum_td2_2_of_3", [LARGE, COHERE, QWEN], 2),
    ("quorum_day_2_of_3", [LARGE, SMALL, DAY], 2),
    (ROUTE, None, 1),
    ("quorum_td2_3_of_5_optional", [LARGE, SMALL, COHERE, QWEN, DOTS], 3),
    ("routing_proposed_td3", None, 1),
]
MODELS = [SMALL, LARGE, COHERE, QWEN, DOTS, DAY]
def write(name, rows):
    with (HERE/name).open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)

def load_route():
    spec = importlib.util.spec_from_file_location("routing_td2_original", ROOT/"td2"/"C-routing"/"atelier-routage-person3.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

def verify_sources():
    import ast
    def function(path):
        tree=ast.parse(path.read_text())
        node=next(n for n in ast.walk(tree) if isinstance(n,ast.FunctionDef) and n.name=="vote_k_sur_n")
        node.body=node.body[1:] if ast.get_docstring(node) is not None else node.body
        return ast.dump(node, include_attributes=False)
    assert function(ROOT/"td1"/"skeleton-multi-llm-en.py")==function(HERE/"vote_td2.py"), "Vote extraction differs"

def evaluate(rows, refs, prices, modified):
    cells = defaultdict(list)
    for r in rows:
        cells[(r["model_requested"],r["case_id"])].append(r)
    route = load_route()
    resources = route.load_models()
    for r in resources:
        r.update(allocation=20, available=True)
    by_config, decisions, route_audit = {}, [], []
    for name,panel,k in CONFIGS:
        counts=Counter()
        selected=[]
        for c in CASES:
            family=FAMILY[c]
            check=""
            initial=""
            if name==ROUTE:
                action,ident,check,_=route.choose(resources,family,"customer",0)
                assert action=="run"
                initial=ident.split(":",1)[1]
                attempted=[initial]
                if modified and initial==LARGE:
                    # Per the day scenario, count the refused primary call, then
                    # invoke the existing routing policy with 120b unavailable.
                    fallback=[dict(r,available=r["id"]!=route.MODEL_120) for r in resources]
                    action,ident,check,_=route.choose(fallback,family,"customer",0)
                    if action=="run":
                        attempted.append(ident.split(":",1)[1])
                chosen=[latest(cells[(attempted[-1],c)])]
                for i,m in enumerate(attempted):
                    for row in cells[(m,c)]:
                        costs=cost_call(row,prices)
                        p=costs["price"] or {}
                        selected.append((row,costs))
                        route_audit.append(dict(case_id=c,family=family,role="primary" if i==0 else "fallback",model=m,
                            attempt=row["attempts"],http_status=row["http_status"],scenario_override=bool(row.get("_scenario")),
                            input_tokens=row["tokens_prompt"],output_tokens=row["tokens_completion"],
                            input_price=p.get("input_usd_per_million","N/A"),output_price=p.get("output_usd_per_million","N/A"),
                            price_date=p.get("price_date","N/A"),price_source=p.get("price_source","N/A"),
                            api_equivalent_usd=fmt(costs["api"]),actual_spend_usd=fmt(costs["native"]),
                            source=f"{row['_source']} lines {row['_lines']}",check=check))
                case_panel=[attempted[-1]]
            elif name=="routing_proposed_td3":
                from compute_part_a import routed_model
                case_panel=[routed_model(c)]
                chosen=[latest(cells[(case_panel[0],c)])]
            else:
                case_panel=panel
                chosen=[latest(cells[(m,c)]) for m in panel]
            ballots=[dict(provider=r["provider"],model_requested=r["model_requested"],
                          value=value(r),verdict="executed" if value(r) is not None else "error") for r in chosen]
            # Do not expose references to the vote.
            res=vote_k_sur_n(None,ballots,k)
            ans=res["value"]
            outcome="abstentions" if ans is None else "correct" if ans==refs[c] else "incorrect"
            counts[outcome]+=1
            decisions.append(dict(configuration=name,case_id=c,family=family,reference=refs[c],
                                  value="" if ans is None else ans,outcome=outcome,votes=res["votes"],threshold=k,
                                  panel_size=len(case_panel),initial_model=initial,check=check,
                                  ballots=json.dumps(ballots,separators=(",",":")),
                                  evidence="; ".join(f"{r['_source']} lines {r['_lines']}" for r in chosen)))
        assert sum(counts.values())==20
        by_config[name]=counts
        if name==ROUTE:
            costs=[c for _,c in selected]
            known=sum(c["known"] for c in costs); costed=sum(c["costed"] for c in costs)
            api=sum((c["api"] for c in costs if c["api"] is not None),D(0))
            native=None if any(c["native"] is None for c in costs) else sum((c["native"] for c in costs),D(0))
            assert all(c["api"] is not None for c in costs)
            route_row=dict(configuration=ROUTE,panel="TD2 family policy: 20b / 120b; Qwen fallback",
                threshold="1-of-1 per question",nature="real",
                attempts=len(selected),access_failures=sum(c["refused"] for c in costs),known_usage_attempts=known,
                costed_attempts=costed,coverage=f"{costed}/{known} ({100*costed/known:.2f}%)",
                input_tokens=int(sum((c["tin"] or 0 for c in costs))),output_tokens=int(sum((c["tout"] or 0 for c in costs))),
                api_equivalent_usd_ex_tax=fmt(api),known_subtotal_usd_ex_tax="N/A",
                api_equivalent_per_question_usd_ex_tax=fmt(api/20),actual_spend_usd_ex_tax=fmt(native),
                actual_spend_evidence="No native cost or dated free-plan proof for successful Groq calls; refused calls zero",
                correct=counts["correct"],incorrect=counts["incorrect"],abstentions=counts["abstentions"],
                price_date="2026-12-02",price_source="td3/day-prices.csv lines 2-4 (Groq Developer)",
                trace_file="td3/traces-td1.csv",
                limitations="TD2 choose() unchanged; assumed all eligible free resources have capacity; replay of recorded values; verification required but not executed; scenario 404 then Qwen fallback" if modified else "TD2 choose() unchanged; assumed all eligible free resources have capacity; replay of recorded values; verification required but not executed",
                status="computed - original TD2 family routing with explicit quota assumptions")
    source=HERE/("modified-case-table.csv" if modified else "configuration-comparison-en.csv")
    part_a={r["configuration"]:r for r in read_csv(source)}
    table=[]
    for name,_,_ in CONFIGS:
        if name==ROUTE:
            r=route_row
        else:
            r={k:v for k,v in part_a[name].items() if not k.startswith("_")}
            for key in ["correct","incorrect","abstentions"]:
                assert int(r[key])==by_config[name][key], (name,key,r[key],by_config[name][key])
        r["case_ids"]=" ".join(CASES)
        r["questions_submitted"]=20
        r["elapsed_seconds"]="N/A (not measured for a configuration replay)"
        table.append(r)
    suffix="-modified" if modified else ""
    write("part-b-configuration"+suffix+".csv",table)
    write("part-b-decisions"+suffix+".csv",decisions)
    write("td2-routing-calls"+suffix+".csv",route_audit)
    return table,decisions

def decision_table(table, suffix):
    out=[]
    for r in table:
        err=D(str(r["incorrect"]))/20*ERROR
        ab=D(str(r["abstentions"]))/20*ABSTAIN
        calls=r["api_equivalent_per_question_usd_ex_tax"]
        total=None if calls=="N/A" else D(calls)+err+ab
        out.append(dict(configuration=r["configuration"],correct=r["correct"],incorrect=r["incorrect"],abstentions=r["abstentions"],
                        api_equivalent_calls_per_question_usd=calls,actual_spend_batch_usd=r["actual_spend_usd_ex_tax"],
                        error_component_usd=fmt(err),abstention_component_usd=fmt(ab),
                        total_api_equivalent_per_question_usd=fmt(total)))
    write("decision-costs"+suffix+".csv",out)
    return {r["configuration"]:r for r in out}

def wilson(k,n=20,z=1.96):
    p=k/n
    centre=(p+z*z/(2*n))/(1+z*z/n)
    half=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n)
    return max(0,centre-half),min(1,centre+half)

def main():
    verify_sources()
    refs={r["case_id"]:int(r["revenue_cents"]) for r in read_csv(ROOT/"td1"/"reference-td1.csv")}
    assert set(refs)==set(CASES)==set(FAMILY)
    rows=read_csv(HERE/"traces-td1.csv")+read_csv(HERE/"traces-day-model.csv")
    assert len(rows)==122
    prices={(r["provider"],r["model_id"]):r for r in read_csv(HERE/"day-prices.csv")}
    prompts=defaultdict(set)
    cells=defaultdict(list)
    for r in rows:
        assert int(r["reference"])==refs[r["case_id"]]
        prompts[r["case_id"]].add(r["prompt_sha256"])
        cells[(r["model_requested"],r["case_id"])].append(r)
    assert len(cells)==120 and all(len(x)==1 for x in prompts.values())
    matrix=[]
    for c in CASES:
        line={"case_id":c,"family":FAMILY[c],"reference":refs[c]}
        for m in MODELS:
            r=latest(cells[(m,c)])
            v=value(r)
            line[m]="no answer" if v is None else str(v)+(" OK" if v==refs[c] else " WRONG")
        matrix.append(line)
    write("model-question-matrix.csv",matrix)
    before,dec=evaluate(rows,refs,prices,False)
    after,dec2=evaluate(withdraw(rows),refs,prices,True)
    base=decision_table(before,"")
    mod=decision_table(after,"-modified")
    b=base[ROUTE]; a=mod[ROUTE]; s=base["gpt_oss_20b"]
    delta=D(a["total_api_equivalent_per_question_usd"])-D(b["total_api_equivalent_per_question_usd"])
    tipping=(D(b["api_equivalent_calls_per_question_usd"])-D(s["api_equivalent_calls_per_question_usd"]))/(D(str(s["incorrect"]))/20-D(str(b["incorrect"]))/20)
    lo,hi=wilson(int(b["incorrect"]))
    metrics={"error_cost_usd":str(ERROR),"abstention_cost_usd":str(ABSTAIN),
             "baseline_recommendation":ROUTE,"modified_recommendation":ROUTE,
             "baseline_total_usd":b["total_api_equivalent_per_question_usd"],"modified_total_usd":a["total_api_equivalent_per_question_usd"],
             "withdrawal_increment_usd":str(delta),"error_tipping_point_vs_20b_usd":str(tipping),
             "wilson_95_lower":lo,"wilson_95_upper":hi,
             "upper_bound_error_component_usd":hi*float(ERROR),
             "upper_bound_total_usd":hi*float(ERROR)+float(b["api_equivalent_calls_per_question_usd"]),
             "assumptions":"Illustrative lecture business costs, not measured company losses; free capacity for each eligible resource; deterministic SQL check required, incremental verification cost not measured; no production guarantee."}
    (HERE/"decision-metrics.json").write_text(json.dumps(metrics,indent=2)+"\n")
    for x,y in zip(before,after):
        print(x["configuration"],f"{x['correct']}/{x['incorrect']}/{x['abstentions']} -> {y['correct']}/{y['incorrect']}/{y['abstentions']}",x["api_equivalent_per_question_usd_ex_tax"],"->",y["api_equivalent_per_question_usd_ex_tax"])
    print(json.dumps(metrics,indent=2))
    print("PASS: original vote, independent references, 120 model-question cells, all Part A outcomes, both scenarios.")
if __name__=="__main__":
    main()
