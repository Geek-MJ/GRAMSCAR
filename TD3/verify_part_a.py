"""Independent checks of the delivered tables against this supplied batch."""
import csv
from decimal import Decimal as D
from pathlib import Path

HERE = Path(__file__).resolve().parent


def rows(name):
    with (HERE / name).open(newline="", encoding="utf-8-sig") as handle:
        return list(csv.DictReader(handle))


def main():
    original = rows("traces-td1.csv")
    day = rows("traces-day-model.csv")
    before = {r["configuration"]: r for r in rows("configuration-comparison-en.csv")}
    after = {r["configuration"]: r for r in rows("modified-case-table.csv")}
    # These are actual trace records, not the sum of their attempt sequence numbers.
    assert len(original) == 102
    assert sum(int(r["attempts"]) for r in original) == 104
    assert before["quorum_td2_2_of_3"]["attempts"] == "62"
    assert before["quorum_td2_2_of_3"]["access_failures"] == "2"
    for model, config, pin, pout in [
        ("openai/gpt-oss-20b", "gpt_oss_20b", D("0.17"), D("0.36")),
        ("openai/gpt-oss-120b", "gpt_oss_120b", D("0.33"), D("0.71")),
    ]:
        source = [r for r in original if r["model_requested"] == model]
        tin = sum(int(r["tokens_prompt"]) for r in source)
        tout = sum(int(r["tokens_completion"]) for r in source)
        cost = (D(tin) * pin + D(tout) * pout) / D(1_000_000)
        assert D(before[config]["api_equivalent_usd_ex_tax"]) == cost
        assert D(before[config]["api_equivalent_per_question_usd_ex_tax"]) == cost / 20
        assert before[config]["actual_spend_usd_ex_tax"] == "N/A"
    assert sum(int(r["tokens_prompt"]) for r in day) == 12958
    assert sum(int(r["tokens_completion"]) for r in day) == 2527
    assert [r["case_id"] for r in day if r["value"] != r["reference"]] == ["C18", "C19"]
    assert before["day_model"]["api_equivalent_usd_ex_tax"] == "N/A"
    assert before["day_model"]["coverage"] == "0/20 (0.00%)"
    assert D(before["day_model"]["actual_spend_usd_ex_tax"]) == 0
    # The manual example in README: C11, 120b, 632 input and 418 output tokens.
    r = next(r for r in original if r["case_id"] == "C11" and r["model_requested"] == "openai/gpt-oss-120b")
    assert r["tokens_prompt"] == "632" and r["tokens_completion"] == "418"
    assert (D(632) * D("0.33") + D(418) * D("0.71")) / D(1_000_000) == D("0.00050534")
    assert (before["quorum_td2_2_of_3"]["correct"], before["quorum_td2_2_of_3"]["incorrect"], before["quorum_td2_2_of_3"]["abstentions"]) == ("18", "0", "2")
    assert (before["quorum_td2_3_of_5_optional"]["correct"], before["quorum_td2_3_of_5_optional"]["incorrect"], before["quorum_td2_3_of_5_optional"]["abstentions"]) == ("17", "1", "2")
    assert after["gpt_oss_120b"]["attempts"] == after["gpt_oss_120b"]["access_failures"] == "20"
    assert after["gpt_oss_120b"]["known_usage_attempts"] == "0"
    assert after["gpt_oss_120b"]["coverage"] == "N/A (0/0)"
    assert after["gpt_oss_120b"]["abstentions"] == "20"
    assert D(after["gpt_oss_120b"]["api_equivalent_usd_ex_tax"]) == 0
    for config in ["gpt_oss_20b", "day_model"]:
        for field in ["attempts", "input_tokens", "output_tokens", "api_equivalent_usd_ex_tax", "actual_spend_usd_ex_tax", "correct", "incorrect", "abstentions"]:
            assert before[config][field] == after[config][field]
    for table in [before, after]:
        for config, r in table.items():
            assert sum(int(r[k]) for k in ["correct", "incorrect", "abstentions"]) == 20
    route = before["routing_proposed_td3"]
    assert route["attempts"] == "20" and "NEW" in route["status"]
    assert after["routing_proposed_td3"]["access_failures"] == "10"
    assert after["routing_proposed_td3"]["abstentions"] == "10"
    for filename in ["call-costs.csv", "call-costs-modified.csv"]:
        for r in rows(filename):
            if r["http_status"] in ("429", "404"):
                assert r["input_tokens"] == r["output_tokens"] == ""
                assert D(r["api_equivalent_usd_ex_tax"]) == 0
    print("PASS: costs, retry counting, manual example, replay, TD2 results, withdrawal and table invariants.")
    print("Limitations: routing is a NEW TD3 proposal; no free-plan evidence, independent database rerun or human cross-review.")


if __name__ == "__main__":
    main()
