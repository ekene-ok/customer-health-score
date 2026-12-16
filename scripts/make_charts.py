"""Draw the README charts from the results files."""
from pathlib import Path
import pandas as pd
import brand_style as bs

ROOT = Path(__file__).resolve().parents[1]
RES, OUT = ROOT / "results", ROOT / "charts"
C = bs.PROJECT["customer-health-score"]
SRC = "Larkline synthetic customer data, 1,400 accounts renewing in 2026"


def pct(v):
    return f"{v:.0f}%"


def main():
    OUT.mkdir(exist_ok=True)
    s = pd.read_csv(RES / "summary.csv").set_index("metric")["value"]

    # 1. Head-to-head on held-back renewals
    new, old = s["new_score_churned_arr_share"] * 100, s["legacy_score_churned_arr_share"] * 100
    fig, ax = bs.chart(height=3.4, label_in=2.0)
    bs.titles(fig, f"The new score puts {new:.0f}% of churned ARR in front of CS, up from {old:.0f}%",
              "Share of churned ARR in the riskiest 20% of accounts, July to December renewals (held back)")
    bs.hbar(ax, ["Two-tier score", "Usage-only score"], [new, old], {0}, pct, C, xmax=100,
            sublabels=["new: works without telemetry", "today: no telemetry scores 50"])
    bs.credit(fig, SRC)
    bs.note_after(ax, pct(new), f"{round(new) / round(old):.1f} times today's score")
    bs.save(fig, OUT / "01_churned_arr_in_view.png")

    # 2. Telemetry gap
    t = pd.read_csv(RES / "telemetry_gap.csv")
    order = ["Self-managed, not shared", "SaaS (always shared)", "Self-managed, opted in"]
    t = t.set_index("telemetry_group").loc[order]
    fig, ax = bs.chart(height=3.8, label_in=2.0)
    bs.titles(fig, "Self-managed accounts that share no telemetry churn twice as often",
              "Churn rate at renewal, all 2026 renewals")
    bs.hbar(ax, ["No telemetry", "SaaS", "Opted in"], list(t.churn_rate * 100), {0}, pct, C, xmax=25,
            sublabels=[f"self-managed, {t.accounts.iloc[0]} accounts", f"always shared, {t.accounts.iloc[1]} accounts",
                       f"self-managed, {t.accounts.iloc[2]} accounts"])
    bs.credit(fig, SRC)
    bs.save(fig, OUT / "02_telemetry_gap.png")

    # 3. Bands on held-back renewals
    b = pd.read_csv(RES / "test_bands.csv")
    fig, ax = bs.chart(height=4.2, label_in=0.0, xaxis="ticks")
    ratio = b.churn_rate.iloc[0] / b.churn_rate.iloc[2]
    bs.titles(fig, f"At-risk accounts churned at {ratio:.0f} times the rate of healthy ones",
              "Churn rate by score band, July to December renewals (bands set on January to June)")
    bs.vbar(ax, list(b.band), list(b.churn_rate * 100), {0}, pct, C, ymax=40)
    bs.credit(fig, SRC)
    bs.save(fig, OUT / "03_churn_by_band.png")

    # 4. Expansion signal
    e = pd.read_csv(RES / "expansion_signal.csv")
    fig, ax = bs.chart(height=3.4, label_in=2.0)
    ratio = e.expansion_rate.iloc[0] / e.expansion_rate.iloc[1]
    bs.titles(fig, f"Accounts using more than their licence expanded {ratio:.0f} times as often",
              "Expansion rate at renewal, accounts that share telemetry")
    bs.hbar(ax, ["Over licence", "Within licence"], list(e.expansion_rate * 100), {0}, pct, C, xmax=100,
            sublabels=[f"{e.accounts.iloc[0]} accounts", f"{e.accounts.iloc[1]} accounts"])
    bs.credit(fig, SRC)
    bs.save(fig, OUT / "04_expansion_signal.png")

    # 5. What a 90% early-warning target costs
    w = pd.read_csv(RES / "early_warning.csv").query("score == 'health_score'").reset_index(drop=True)
    tgt = w.iloc[1]
    fig, ax = bs.chart(height=3.6, label_in=2.3)
    bs.titles(fig, f"Flagging 90% of churned accounts early would mean flagging {tgt.share_of_accounts_flagged:.0%} of all accounts",
              "Share of all accounts flagged, and of churned accounts caught, July to December renewals")
    bs.paired_hbar(ax, ["At-risk band", "Cutoff set to catch 90%"], list(w.share_of_accounts_flagged),
                   list(w.share_of_churned_flagged), {1}, lambda v: f"{v:.0%}", C,
                   names=("All accounts", "Churned"))
    bs.credit(fig, SRC)
    bs.save(fig, OUT / "05_early_warning_tradeoff.png")

    # 6. Which accounts the team should work
    f = pd.read_csv(RES / "focus_list_comparison.csv").query("setting == 'Middle'").set_index("method")
    order = ["Focus list", "Largest first", "Riskiest first"]
    f = f.loc[order]
    fig, ax = bs.chart(height=3.8, label_in=2.3)
    bs.titles(fig, "Weighing risk and room to grow puts the most revenue in front of the team",
              "Revenue a call could move with 138 accounts worked, July to December renewals (middle assumptions)")
    bs.hbar(ax, order, list(f.revenue_in_play / 1e6), {0}, lambda v: f"${v:.2f}M", C,
            xmax=f.revenue_in_play.max() / 1e6 * 1.15,
            sublabels=[f"{r.churned_on_list} leaving, {r.expanded_on_list} growing" for r in f.itertuples()])
    ax.set_xticks([])
    bs.credit(fig, SRC)
    bs.save(fig, OUT / "06_focus_list.png")
    print("charts saved")


if __name__ == "__main__":
    main()
