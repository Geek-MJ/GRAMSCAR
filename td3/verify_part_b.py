"""Independent outcome and arithmetic verification; no model calls."""
import csv, json, math
from collections import Counter, defaultdict
from decimal import Decimal as D
from pathlib import Path
H=Path(__file__).resolve().parent
def read(n):
    with (H/n).open(newline="",encoding="utf-8-sig") as f: return list(csv.DictReader(f))
def keyed(n): return {r["configuration"]:r for r in read(n)}
def main():
    refs={r["case_id"]:int(r["revenue_cents"]) for r in read("../td1/reference-td1.csv")}
    assert len(refs)==20
    trace=read("traces-td1.csv")+read("traces-day-model.csv")
    assert len(trace)==122
    assert (H/"traces-td1.csv").read_bytes()==(H.parent/"td1"/"traces-td1.csv").read_bytes()
    actual={}
    for r in trace:
        k=(r["model_requested"],r["case_id"])
        if k not in actual or (r["date_utc"],int(r["attempts"])) >= (actual[k]["date_utc"],int(actual[k]["attempts"])):
            actual[k]=r
        assert int(r["reference"])==refs[r["case_id"]]
    assert len(actual)==120
    counts_expected={
      "gpt_oss_20b":((18,2,0),(18,2,0)),
      "gpt_oss_120b":((19,1,0),(0,0,20)),
      "day_model":((18,2,0),(18,2,0)),
      "quorum_td2_2_of_3":((18,0,2),(10,0,10)),
      "quorum_day_2_of_3":((19,1,0),(16,0,4)),
      "routing_td2":((20,0,0),(20,0,0)),
      "quorum_td2_3_of_5_optional":((17,1,2),(11,1,8)),
      "routing_proposed_td3":((19,1,0),(10,0,10)),
    }
    for i,suf in enumerate(["","-modified"]):
        decisions=read("part-b-decisions"+suf+".csv")
        table=keyed("part-b-configuration"+suf+".csv")
        costs=keyed("decision-costs"+suf+".csv")
        grouped=defaultdict(Counter)
        cases=defaultdict(set)
        for r in decisions:
            ballots=json.loads(r["ballots"])
            assert len(ballots)==int(r["panel_size"]) and len({(b["provider"],b["model_requested"]) for b in ballots})==len(ballots)
            for b in ballots:
                model=b["model_requested"]
                src=actual[model,r["case_id"]]
                expected=int(src["value"]) if src["verdict"] in ("correct","incorrect") and src["value"]!="" else None
                if i and model=="openai/gpt-oss-120b": expected=None
                assert b["value"]==expected
            counts=Counter(b["value"] for b in ballots if b["verdict"]=="executed" and b["value"] is not None)
            v=next((v for v,n in counts.items() if n>=int(r["threshold"])),None)
            result="abstentions" if v is None else "correct" if v==refs[r["case_id"]] else "incorrect"
            assert result==r["outcome"] and (r["value"]=="" if v is None else int(r["value"])==v)
            grouped[r["configuration"]][result]+=1
            cases[r["configuration"]].add(r["case_id"])
        assert len(decisions)==160
        for name,expected in counts_expected.items():
            r=table[name]; cost=costs[name]
            assert cases[name]==set(refs)
            assert tuple(grouped[name][k] for k in ("correct","incorrect","abstentions"))==expected[i]
            assert tuple(int(r[k]) for k in ("correct","incorrect","abstentions"))==expected[i]
            assert sum(expected[i])==20
            error=D(r["incorrect"])*D(200)/20; abst=D(r["abstentions"])*D(2)/20
            assert D(cost["error_component_usd"])==error and D(cost["abstention_component_usd"])==abst
            call=r["api_equivalent_per_question_usd_ex_tax"]
            if call=="N/A": assert cost["total_api_equivalent_per_question_usd"]=="N/A"
            else: assert D(call)+error+abst==D(cost["total_api_equivalent_per_question_usd"])
        audit=read("td2-routing-calls"+suf+".csv")
        assert len(audit)==(24 if i else 20)
        assert Counter(r["http_status"] for r in audit)==({"200":20,"404":4} if i else {"200":20})
        assert {r["case_id"] for r in audit if r["http_status"]=="404"}==({"C02","C08","C09","C11"} if i else set())
        assert {r["model"] for r in audit if r["role"]=="fallback"}==({"qwen/qwen3.8-27b"} if i else set())
        prices={(r["provider"],r["model_id"]):r for r in read("day-prices.csv")}
        total=D(0)
        for a in audit:
            if a["http_status"]=="404":
                assert a["input_tokens"]==a["output_tokens"]=="" and D(a["api_equivalent_usd"])==0
                continue
            src=actual[a["model"],a["case_id"]]; p=prices[src["provider"],a["model"]]
            assert a["input_tokens"]==src["tokens_prompt"] and a["output_tokens"]==src["tokens_completion"]
            c=(D(src["tokens_prompt"])*D(p["input_usd_per_million"])+D(src["tokens_completion"])*D(p["output_usd_per_million"]))/D(1000000)
            assert c==D(a["api_equivalent_usd"]);total+=c
        assert total==D("0.00696286" if i else "0.00498843")
        assert total/20==D(table["routing_td2"]["api_equivalent_per_question_usd_ex_tax"])
        print("PASS:", "modified" if i else "baseline", "160 independent ballot decisions; eight configurations; costs and routing audit")
    m=json.loads((H/"decision-metrics.json").read_text())
    tipping=(D("0.00498843")/20-D("0.00396002")/20)/(D(2)/20)
    assert tipping==D(m["error_tipping_point_vs_20b_usd"])==D("0.000514205")
    hi=1.96**2/(20+1.96**2)
    assert math.isclose(hi,m["wilson_95_upper"])
    assert D(m["withdrawal_increment_usd"])==(D("0.00696286")-D("0.00498843"))/20
    assert math.isclose(m["upper_bound_total_usd"],hi*200+float(D("0.00498843")/20))
    print("PASS: tipping point, Wilson bound, withdrawal delta and conservative stress.")
    print("Automated verification is not a human cross-pair review.")
if __name__=="__main__":main()
