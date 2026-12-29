"""Chicago food inspections: which kinds of places fail most often, and is it getting better?

Run:  python3 inspections.py
Needs pandas, matplotlib and inspections.csv in this folder (README.md says how to get it).
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")  # save charts to files instead of opening windows
import matplotlib.pyplot as plt
import pandas as pd

HERE = Path(__file__).parent
REAL_RESULTS = ["Pass", "Pass w/ Conditions", "Fail"]
MIN_INSPECTIONS = 1000

BLUE, ORANGE, GRAY = "#257de0", "#f47230", "#c4c4c4"
INK, MUTED, GRID = "#191919", "#666666", "#e6e6e6"


def load():
    return pd.read_csv(HERE / "inspections.csv")


def clean(raw):
    """Keep visits where an inspection really happened, and add year and failed columns."""
    df = raw[raw["results"].isin(REAL_RESULTS)].copy()
    df["year"] = pd.to_datetime(df["inspection_date"]).dt.year
    df["failed"] = df["results"] == "Fail"
    return df


def failure_rates(df, column):
    """Number of inspections and percent failed for each value in a column."""
    table = df.groupby(column)["failed"].agg(inspections="size", fail_pct="mean")
    table["fail_pct"] = table["fail_pct"] * 100
    return table


def style(ax, title, subtitle):
    ax.set_title(title, loc="left", fontsize=14, fontweight="bold", color=INK, pad=30)
    ax.text(0, 1.03, subtitle, transform=ax.transAxes, fontsize=10, color=MUTED)
    ax.tick_params(length=0, colors=MUTED)
    for side in ("top", "right", "left", "bottom"):
        ax.spines[side].set_visible(False)


def chart_by_type(table, average):
    table = table.sort_values("fail_pct")
    fig, ax = plt.subplots(figsize=(9, 5.4))
    colors = [BLUE if name == "Restaurant" else GRAY for name in table.index]
    ax.barh(table.index, table["fail_pct"], color=colors, height=0.6)
    for i, pct in enumerate(table["fail_pct"]):
        ax.text(pct + 0.5, i, f"{pct:.0f}%", va="center", color=INK, fontsize=10)
    ax.set_xticks([])
    style(ax, f"{table.index[-1]} businesses fail most often",
          f"Share of inspections failed, for types with at least {MIN_INSPECTIONS:,} inspections. All places: {average:.0f}%")
    fig.savefig(HERE / "fail_rate_by_type.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def chart_by_year(every, routine):
    fig, ax = plt.subplots(figsize=(9, 5))
    for table, color, name in [(routine, BLUE, "Routine visits"), (every, ORANGE, "All inspections")]:
        ax.plot(table.index, table["fail_pct"], color=color, linewidth=2, label=name)
        for year in (table.index[0], table.index[-1]):
            pct = table.loc[year, "fail_pct"]
            ax.plot(year, pct, "o", color=color, markersize=7, markeredgecolor="white", markeredgewidth=1.5)
            left = year == table.index[0]
            ax.annotate(f"{pct:.0f}%", (year, pct), xytext=(-9 if left else 9, 0), textcoords="offset points",
                        ha="right" if left else "left", va="center", color=INK, fontsize=10)
    ax.axvline(2018, color=MUTED, linewidth=1, linestyle=(0, (4, 3)))
    ax.text(2018.15, 1.2, "City changed its inspection\nprocedures, July 2018", color=MUTED, fontsize=9)
    ax.set_xlim(2008.9, every.index[-1] + 1)
    ax.set_ylim(0, 35)
    ax.set_yticks([0, 10, 20, 30], ["0%", "10%", "20%", "30%"])
    ax.set_xticks(range(2010, every.index[-1] + 1, 2))
    ax.grid(axis="y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.legend(loc="upper left", frameon=False, ncols=2, labelcolor=INK)
    style(ax, "Restaurants aren't clearly getting better", "Share of Chicago restaurant inspections failed each year")
    fig.savefig(HERE / "restaurant_fail_rate_by_year.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main():
    raw = load()
    print(f"Loaded {len(raw):,} rows, {raw['inspection_date'].min()[:10]} to {raw['inspection_date'].max()[:10]}")
    print("\nResults in the raw data:\n" + raw["results"].value_counts().to_string())

    df = clean(raw)
    average = df["failed"].mean() * 100
    print(f"\nKept {len(df):,} real inspections. {average:.1f}% failed.")

    by_type = failure_rates(df, "facility_type")
    by_type = by_type[by_type["inspections"] >= MIN_INSPECTIONS].sort_values("fail_pct", ascending=False)
    print("\nFailure rate by type of place:\n" + by_type.round(1).to_string())

    restaurants = df[df["facility_type"] == "Restaurant"]
    every = failure_rates(restaurants, "year")
    routine = failure_rates(restaurants[restaurants["inspection_type"] == "Canvass"], "year")
    by_year = every.merge(routine, left_index=True, right_index=True, suffixes=("_all", "_routine"))
    print("\nRestaurants by year:\n" + by_year.round(1).to_string())

    by_visit = failure_rates(restaurants, "inspection_type")
    by_visit = by_visit[by_visit["inspections"] >= MIN_INSPECTIONS].sort_values("fail_pct", ascending=False)
    print("\nRestaurants by reason for the visit:\n" + by_visit.round(1).to_string())

    chart_by_type(by_type, average)
    chart_by_year(every, routine)
    print("\nSaved fail_rate_by_type.png and restaurant_fail_rate_by_year.png")


if __name__ == "__main__":
    main()
