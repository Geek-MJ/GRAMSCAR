"""Rebuild TD3 Part A from recorded traces only (Python 3.10+, standard library)."""
import csv
import hashlib
import json
from collections import Counter, defaultdict
from decimal import Decimal
from pathlib import Path

from vote_td2 import vote_k_sur_n

HERE = Path(__file__).resolve().parent
CASES = [f"C{i:02}" for i in range(1, 21)]
SMALL = "openai/gpt-oss-20b"
LARGE = "openai/gpt-oss-120b"
DAY = "inclusionai/ling-3.0-flash-sante:free"
COHERE = "cohere/north-mini-code:free"
QWEN = "qwen/qwen3.8-27b"
DOTS = "dots-studio/dots-3-note-preview:free"
# New proposal for TD3, not an existing TD2 policy: classify by question content.
AGE_CASES = {"C02", "C08", "C09", "C10", "C11", "C15", "C16", "C17", "C18", "C19"}


def routed_model(case):
    return LARGE if case in AGE_CASES else SMALL


CONFIGS = [
    ("gpt_oss_20b", [SMALL], 1),
    ("gpt_oss_120b", [LARGE], 1),
    ("day_model", [DAY], 1),
    ("quorum_td2_2_of_3", [LARGE, COHERE, QWEN], 2),
    ("quorum_day_2_of_3", [LARGE, SMALL, DAY], 2),
    ("routing_proposed_td3", [SMALL, LARGE], 1),
    ("quorum_td2_3_of_5_optional", [LARGE, SMALL, COHERE, QWEN, DOTS], 3),
]
FIELDS = "configuration panel threshold nature attempts access_failures known_usage_attempts costed_attempts coverage input_tokens output_tokens api_equivalent_usd_ex_tax known_subtotal_usd_ex_tax api_equivalent_per_question_usd_ex_tax actual_spend_usd_ex_tax actual_spend_evidence correct incorrect abstentions price_date price_source trace_file limitations status".split()


def read_csv(path):
    # Keep physical line ranges: quoted SQL fields span several lines in CSV.
    rows = []
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        reader.fieldnames
        end = reader.line_num
        for index, row in enumerate(reader, 1):
            row["_source"] = f"td3/{path.name}"
            row["_record"] = index
            row["_lines"] = f"{end + 1}-{reader.line_num}"
            end = reader.line_num
            rows.append(row)
    return rows


def number(value):
    if value is None or str(value).strip() in ("", "N/A"):
        return None
    result = Decimal(str(value))
    if not result.is_finite():
        raise ValueError(f"Non-finite number: {value}")
    return result


def fmt(value):
    return "N/A" if value is None else format(value, "f")


def write_csv(name, rows, fields=None):
    with (HERE / name).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields or list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def value(row):
    if row["verdict"] not in ("correct", "incorrect", "executed"):
        return None
    raw = number(row["value"])
    if raw is None:
        return None
    if raw != int(raw):
        raise ValueError("Answers must be integer cents")
    return int(raw)


def latest(rows):
    return max(rows, key=lambda r: (r["date_utc"], int(r["attempts"] or 1), r["_record"]))


def cost_call(row, prices):
    tin, tout = number(row["tokens_prompt"]), number(row["tokens_completion"])
    http = row["http_status"]
    refused = (http.isdigit() and int(http) >= 400 and tin is None and tout is None
               and not row["sql"] and not row["value"])
    known = tin is not None and tout is not None
    price = prices.get((row["provider"], row["model_requested"]))
    pin = number(price["input_usd_per_million"]) if price else None
    pout = number(price["output_usd_per_million"]) if price else None
    dated = bool(price and price["price_date"] and price["price_source"])
    costed = known and dated and pin is not None and pout is not None
    if refused:
        api = Decimal(0)
        reason = f"HTTP {http}, no answer and no usage"
    elif costed:
        # tokens_reasoning is already included in tokens_completion: never add it.
        api = (tin * pin + tout * pout) / Decimal(1_000_000)
        reason = "Exact provider/model price and token counters"
    else:
        api = None
        reason = "No dated paid price for this exact model" if known else "Missing token counters"
    native = Decimal(0) if refused else number(row["cost_native"])
    native_reason = f"HTTP {http}, refused" if refused else (
        "Recorded cost_native" if native is not None else "No native cost or dated free-plan proof supplied")
    return dict(refused=refused, known=known, costed=costed, tin=tin, tout=tout,
                api=api, native=native, reason=reason, native_reason=native_reason, price=price)


def withdraw(rows):
    # Scenario rule: one refused call per question sent to the withdrawn model.
    kept = [dict(r) for r in rows if r["model_requested"] != LARGE]
    for case in CASES:
        origin = latest([r for r in rows if r["model_requested"] == LARGE and r["case_id"] == case])
        r = dict(origin)
        for key in ["sql", "value", "tokens_prompt", "tokens_completion", "tokens_reasoning", "model_returned"]:
            r[key] = ""
        r.update(http_status="404", attempts="1", cost_native="0", verdict="not_executed",
                 error="Scenario: withdrawn model", _scenario=True)
        kept.append(r)
    return kept


def build(rows, prices, refs, modified=False):
    table, audit, decisions = [], [], []
    by_cell = defaultdict(list)
    for r in rows:
        by_cell[r["model_requested"], r["case_id"]].append(r)
    for name, panel, threshold in CONFIGS:
        routing = name == "routing_proposed_td3"
        selected = [r for r in rows if r["model_requested"] in panel
                    and (not routing or r["model_requested"] == routed_model(r["case_id"]))]
        for case in CASES:
            for model in ([routed_model(case)] if routing else panel):
                assert any(r["case_id"] == case and r["model_requested"] == model for r in selected)
        costs = [cost_call(r, prices) for r in selected]
        for r, c in zip(selected, costs):
            p = c["price"] or {}
            audit.append(dict(configuration=name, case_id=r["case_id"], provider=r["provider"],
                              model=r["model_requested"], source_file=r["_source"],
                              source_record=r["_record"], source_lines=r["_lines"],
                              attempt_number=r["attempts"], http_status=r["http_status"],
                              nature=r["nature"], scenario_override=bool(r.get("_scenario")),
                              input_tokens=r["tokens_prompt"], output_tokens=r["tokens_completion"],
                              input_price=p.get("input_usd_per_million", "N/A"),
                              output_price=p.get("output_usd_per_million", "N/A"),
                              price_date=p.get("price_date", "N/A"), price_source=p.get("price_source", "N/A"),
                              api_equivalent_usd_ex_tax=fmt(c["api"]), actual_spend_usd_ex_tax=fmt(c["native"]),
                              cost_reason=c["reason"], actual_spend_evidence=c["native_reason"]))
        counts = Counter()
        for case in CASES:
            case_panel = [routed_model(case)] if routing else panel
            chosen = [latest(by_cell[model, case]) for model in case_panel]
            # Only execution and the value are passed to the existing TD2 vote.
            ballots = [dict(provider=r["provider"], model_requested=r["model_requested"],
                            value=value(r), verdict="executed" if value(r) is not None else "error") for r in chosen]
            result = vote_k_sur_n(None, ballots, threshold)
            answer = result["value"]
            outcome = "abstentions" if answer is None else ("correct" if answer == refs[case] else "incorrect")
            counts[outcome] += 1
            decisions.append(dict(configuration=name, case_id=case, panel_size=len(case_panel), threshold=threshold,
                                  value="" if answer is None else answer, votes=result["votes"],
                                  reference=refs[case], outcome=outcome,
                                  ballots=json.dumps(ballots, separators=(",", ":")),
                                  evidence="; ".join(f"{r['_source']} record {r['_record']} lines {r['_lines']}" for r in chosen)))
        assert sum(counts.values()) == 20
        total = sum((c["api"] for c in costs), Decimal(0)) if all(c["api"] is not None for c in costs) else None
        native = sum((c["native"] for c in costs), Decimal(0)) if all(c["native"] is not None for c in costs) else None
        known = sum(c["known"] for c in costs)
        costed = sum(c["costed"] for c in costs)
        subtotal = sum((c["api"] for c in costs if c["api"] is not None), Decimal(0))
        nature = " + ".join(sorted({r["nature"] for r in selected}))
        used_prices = {r["model_requested"]: c["price"] for r, c in zip(selected, costs) if c["price"]}
        limits = ["20 fixed questions; no new API calls; reference column checked for consistency, database not rerun"]
        if total is None:
            limits.append("Known subtotal is not the configuration total; do not annualise it")
        if native is None:
            limits.append("Missing native cost/free-plan proof on Groq: actual spend N/A")
        if "replay" in nature:
            limits.append("Replay usage belongs to its original run, not new consumption today")
        if modified:
            limits.append("Counterfactual from modified-case-en.md; 120b calls replaced by HTTP 404 where applicable")
        if routing:
            limits.append("NEW TD3 proposal, not a pre-existing TD2 rule; age questions -> 120b, others -> 20b; unavailable -> abstain; see routing-rule-proposed.md")
        row = dict(configuration=name, panel=" | ".join(panel), threshold="1-of-1 per question" if routing else f"{threshold}-of-{len(panel)}",
                   nature=nature, attempts=len(selected), access_failures=sum(c["refused"] for c in costs),
                   known_usage_attempts=known, costed_attempts=costed,
                   coverage=f"{costed}/{known} ({100 * costed / known:.2f}%)" if known else "N/A (0/0)",
                   input_tokens=int(sum((c["tin"] for c in costs if c["tin"] is not None), Decimal(0))),
                   output_tokens=int(sum((c["tout"] for c in costs if c["tout"] is not None), Decimal(0))),
                   api_equivalent_usd_ex_tax=fmt(total), known_subtotal_usd_ex_tax=fmt(subtotal) if total is None else "N/A",
                   api_equivalent_per_question_usd_ex_tax=fmt(total / 20) if total is not None else "N/A",
                   actual_spend_usd_ex_tax=fmt(native),
                   actual_spend_evidence="; ".join(sorted({c["native_reason"] for c in costs})) + "; see call-costs" + ("-modified" if modified else "") + ".csv",
                   correct=counts["correct"], incorrect=counts["incorrect"], abstentions=counts["abstentions"],
                   price_date="; ".join(f"{m}: {p['price_date']}" for m, p in used_prices.items()),
                   price_source="; ".join(f"{m}: {p['price_source']} (day-prices.csv line {int(p['_record'])+1})" for m, p in used_prices.items()),
                   trace_file="; ".join(sorted({r["_source"] for r in selected})),
                   limitations="; ".join(limits), status="computed - NEW routing proposal (not TD2)" if routing else "computed")
        table.append(row)
    suffix = "-modified" if modified else ""
    write_csv("modified-case-table.csv" if modified else "configuration-comparison-en.csv", table, FIELDS)
    write_csv(f"call-costs{suffix}.csv", audit)
    write_csv(f"question-decisions{suffix}.csv", decisions)
    return table


def main():
    prices = {(r["provider"], r["model_id"]): r for r in read_csv(HERE / "day-prices.csv")}
    old = read_csv(HERE / "traces-td1.csv")
    day = read_csv(HERE / "traces-day-model.csv")
    jsonl = [json.loads(line) for line in (HERE / "traces-day-model.jsonl").read_text().splitlines() if line.strip()]
    assert len(day) == len(jsonl) == 20
    for csvrow, jsonrow in zip(day, jsonl):
        assert all(str(jsonrow[key]) == val for key, val in csvrow.items() if not key.startswith("_")), csvrow["case_id"]
    rows = old + day  # JSONL is a copy, not a second set of calls.
    refs = {}
    prompts = defaultdict(set)
    for r in rows:
        v = int(r["reference"])
        if r["case_id"] in refs:
            assert refs[r["case_id"]] == v, "Conflicting references"
        refs[r["case_id"]] = v
        prompts[r["case_id"]].add(r["prompt_sha256"])
    assert set(refs) == set(CASES)
    assert all(len(hashes) == 1 for hashes in prompts.values()), "Different prompts across compared runs"
    # Verify the stated content-based partition against the actual question text.
    assert {r['case_id'] for r in day if '25 years old' in r['question']} == AGE_CASES
    before = build(rows, prices, refs)
    after = build(withdraw(rows), prices, refs, modified=True)
    differences = []
    for base, changed in zip(before, after):
        delta = dict(configuration=base["configuration"])
        for field in ["attempts", "access_failures", "known_usage_attempts", "costed_attempts", "input_tokens", "output_tokens", "api_equivalent_usd_ex_tax", "known_subtotal_usd_ex_tax", "correct", "incorrect", "abstentions"]:
            a, b = number(base[field]), number(changed[field])
            delta[field + "_change"] = fmt(b - a) if a is not None and b is not None else "N/A"
        differences.append(delta)
    write_csv("modified-case-differences.csv", differences)
    inputs = ["traces-td1.csv", "traces-day-model.csv", "traces-day-model.jsonl", "day-prices.csv", "modified-case-en.md", "vote_td2.py"]
    manifest = {name: hashlib.sha256((HERE / name).read_bytes()).hexdigest() for name in inputs}
    (HERE / "evidence/input-sha256.json").write_text(json.dumps(manifest, indent=2) + "\n")
    print("Baseline / modified case:")
    for first, second in zip(before, after):
        print(first["configuration"], "calls", first["attempts"], "API", first["api_equivalent_usd_ex_tax"],
              "outcomes", (first["correct"], first["incorrect"], first["abstentions"]), "->",
              (second["correct"], second["incorrect"], second["abstentions"]))
    print("Routing is a NEW TD3 proposal. No adapted TD2 routing rule existed; see routing-rule-proposed.md.")


if __name__ == "__main__":
    main()
