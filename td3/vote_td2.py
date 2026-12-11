# Exact method extracted from the supplied TD2 skeleton; no provider code is imported.
from collections import Counter

def vote_k_sur_n(self, traces_question: list, k: int):
    """TD 2 contract. `traces_question` holds the proposals of the panel for one
    question, as built by `atelier-vote.py`. Each proposal carries `provider`,
    `model_requested`, `value` (integer cents or None) and `verdict`
    (`executed` or `error`). No reference is passed in: the vote decides
    first, the comparison with your reference comes after.

      1. Only executed proposals that carry a value vote. An error or an
         unavailable member stays in n and casts no vote.
      2. k is a strict majority: n // 2 < k <= n, otherwise raise ValueError.
      3. Two proposals with the same (provider, model_requested) are refused
         with a ValueError: a duplicate is not a second vote.
      4. If a value reaches k votes, return
         {"consensus": True, "value": v, "votes": count, "models": [...]}
         where models lists "provider:model_requested" of the agreeing
         members.
      5. Otherwise return {"consensus": False, "value": None,
         "votes": largest count, "models": []}. Never invent a value.
    """
    n = len(traces_question)
    if not (n // 2 < k <= n):
        raise ValueError(f"Invalid k={k} for n={n}. Must satisfy n // 2 < k <= n.")

    seen_models = set()
    valid_votes = []  # list of (numeric_value, model_key)

    for t in traces_question:
        # Compatible à la fois avec un dictionnaire et un SimpleNamespace
        if isinstance(t, dict):
            provider = t.get("provider", "")
            model = t.get("model_requested", t.get("model", ""))
            verdict = t.get("verdict", "")
            val = t.get("value", "")
        else:
            provider = getattr(t, "provider", "")
            model = getattr(t, "model_requested", getattr(t, "model", ""))
            verdict = getattr(t, "verdict", "")
            val = getattr(t, "value", "")

        model_key = f"{provider}:{model}"

        if model_key in seen_models:
            raise ValueError(f"Duplicate vote from model: {model_key}")
        seen_models.add(model_key)

        # Un vote est valide si la valeur existe, n'est pas vide et le verdict n'est pas une erreur
        if val is not None and str(val).strip() != "" and verdict not in ("sql_invalid", "sql_rejected", "access_error", "not_executed", "error", ""):
            try:
                numeric_val = int(val)
                valid_votes.append((numeric_val, model_key))
            except (ValueError, TypeError):
                pass  # Valeur non convertible en entier

    if not valid_votes:
        return {"consensus": False, "value": None, "votes": 0, "models": []}

    # Comptage des votes par valeur
    value_counts = Counter([v[0] for v in valid_votes])
    top_val, max_count = value_counts.most_common(1)[0]

    if max_count >= k:
        agreeing_models = [model_key for val, model_key in valid_votes if val == top_val]
        return {
            "consensus": True,
            "value": top_val,
            "votes": max_count,
            "models": agreeing_models
        }
    else:
        return {
            "consensus": False,
            "value": None,
            "votes": max_count,
            "models": []
        }
