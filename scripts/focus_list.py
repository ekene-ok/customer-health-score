"""Which accounts should a small account team call this half? A focus list that weighs risk and room to grow.

The team can work about one account in five in the held-back July to December renewals (138 of 690).
Three ways to choose those 138:
  - Largest first: the biggest ARR, the usual default
  - Riskiest first: the lowest health score
  - Focus list: each account's expected value of a conversation, from rates learned on January to June renewals
      value = ARR x (chance of churn x save rate  +  chance of expanding x expansion size x lift from a call)
    chance of churn comes from the account's health band; chance of expanding from its band and whether it
    uses more than it pays for (over licence)

Each list is then scored on what actually happened in July to December: churned ARR the team could have
tried to save, and expanding ARR a call could have grown further. The save rate, the expansion size and the
lift from a call are not in the data, so the comparison runs at a low, middle and high setting.

Last, how many accounts a held-back group would need to show that calls cut churn, so the team knows how long
a fair test takes. Writes results/focus_list.csv and results/focus_list_comparison.csv.
Run after scripts/run_analysis.py.
"""
from pathlib import Path
import math
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
RES = ROOT / "results"
CAPACITY = 0.20                      # share of accounts the team can work in a half-year
EXPANSION_SIZE = 0.275               # midpoint of the 15% to 40% used in retention_metrics.py
SETTINGS = {"Low": (0.20, 0.10), "Middle": (0.30, 0.20), "High": (0.40, 0.30)}   # (save rate, lift from a call)


def load():
    scores = pd.read_csv(RES / "account_scores.csv")
    signals = pd.read_csv(ROOT / "data" / "signals.csv")[["account_id", "license_utilization"]]
    df = scores.merge(signals, on="account_id")
    df["over_licence"] = df.license_utilization > 1.0
    return df


def rates(train):
    churn = train.groupby("band").churned.mean()
    grow = train.groupby(["band", "over_licence"]).expanded.mean()
    return churn, grow, train.expanded.mean()


def expected_value(df, churn, grow, fallback, save, lift):
    p_churn = df.band.map(churn)
    p_grow = [grow.get((b, o), fallback) for b, o in zip(df.band, df.over_licence)]
    return df.arr * (p_churn * save), df.arr * (pd.Series(p_grow, index=df.index) * EXPANSION_SIZE * lift)


def realised(sel, save, lift):
    """Revenue a call could have moved, using what actually happened to the accounts on the list."""
    return sel.loc[sel.churned, "arr"].sum() * save + sel.loc[sel.expanded, "arr"].sum() * EXPANSION_SIZE * lift


def holdout_size(p_control, p_worked, alpha_z=1.96, power_z=0.84):
    """Accounts per group to tell two churn rates apart (two-sided 5% test, 80% power)."""
    var = p_control * (1 - p_control) + p_worked * (1 - p_worked)
    return math.ceil((alpha_z + power_z) ** 2 * var / (p_control - p_worked) ** 2)


def main():
    df = load()
    train, test = df[df.period == "train"], df[df.period == "test"].copy()
    churn, grow, fallback = rates(train)
    cap = round(len(test) * CAPACITY)

    rows = []
    for name, (save, lift) in SETTINGS.items():
        keep, expand = expected_value(test, churn, grow, fallback, save, lift)
        test["value"] = keep + expand
        lists = {"Focus list": test.nlargest(cap, "value"),
                 "Largest first": test.nlargest(cap, "arr"),
                 "Riskiest first": test.nsmallest(cap, "health_score")}
        for method, sel in lists.items():
            rows.append({"setting": name, "save_rate": save, "lift_from_call": lift, "method": method,
                         "accounts": len(sel), "churned_on_list": int(sel.churned.sum()),
                         "expanded_on_list": int(sel.expanded.sum()),
                         "revenue_in_play": round(realised(sel, save, lift))})
        if name == "Middle":
            out = test.copy()
            out["keep_value"], out["grow_value"] = keep.round(), expand.round()
            out["action"] = "Automate"
            worked = out.nlargest(cap, "value").index
            out.loc[worked, "action"] = (out.loc[worked, "keep_value"] >= out.loc[worked, "grow_value"]).map(
                {True: "Save", False: "Grow"})
            out.sort_values("value", ascending=False)[
                ["account_id", "segment", "arr", "band", "over_licence", "keep_value", "grow_value", "action"]
            ].to_csv(RES / "focus_list.csv", index=False)

    comp = pd.DataFrame(rows)
    focus = comp[comp.method == "Focus list"].set_index("setting").revenue_in_play
    for other in ["Largest first", "Riskiest first"]:
        base = comp[comp.method == other].set_index("setting").revenue_in_play
        comp.loc[comp.method == other, "focus_list_gain"] = comp.loc[comp.method == other, "setting"].map(
            (focus / base - 1).round(3))
    comp.to_csv(RES / "focus_list_comparison.csv", index=False)

    # How long a fair test takes: churn on the worked list, and that rate cut by the middle save rate
    listed = pd.read_csv(RES / "focus_list.csv")
    p = test.set_index("account_id").loc[listed[listed.action != "Automate"].account_id, "churned"].mean()
    n = holdout_size(p, p * (1 - SETTINGS["Middle"][0]))
    pd.DataFrame([{"list_churn_rate": round(p, 3), "churn_if_calls_work": round(p * 0.7, 3),
                   "accounts_per_group": n, "lists_needed_at_this_size": math.ceil(2 * n / cap)}]).to_csv(
        RES / "focus_list_test_size.csv", index=False)
    print(comp.to_string(index=False))
    print(f"held-back test needs {n} accounts per group")


if __name__ == "__main__":
    main()
