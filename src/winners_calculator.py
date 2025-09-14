from dataclasses import dataclass

import pandas as pd


@dataclass
class Winner:
    rank: int
    name: str
    percent: float
    latest: float


class WinnersCalculator:
    def __init__(self) -> None:
        pass

    def calculate_daily_winners(
        self, df: pd.DataFrame
    ) -> list[Winner]:
        if df.empty:
            return []

        target_date = df["Date"].max()
        df["date_str"] = df["Date"].dt.strftime("%Y-%m-%d")
        target_date_str = target_date.strftime("%Y-%m-%d")

        target_day_df = df[df["date_str"] == target_date_str]
        if target_day_df.empty:
            return []

        target_latest = target_day_df.loc[target_day_df.groupby("Kod")["Date"].idxmax()]

        previous_day_df = df[df["date_str"] < target_date_str]
        if previous_day_df.empty:
            return []

        previous_latest = previous_day_df.loc[
            previous_day_df.groupby("Kod")["Date"].idxmax()
        ]

        performance_df = target_latest.merge(
            previous_latest[["Kod", "Kurs"]],
            on="Kod",
            suffixes=("_target", "_previous"),
        )

        performance_df["percent"] = (
            (performance_df["Kurs_target"] - performance_df["Kurs_previous"])
            / performance_df["Kurs_previous"]
            * 100
        )

        winners_only = performance_df[performance_df["percent"] >= 0.0]

        top_performers = winners_only.nlargest(3, "percent")

        winners = []
        for rank, (_, row) in enumerate(top_performers.iterrows(), 1):
            winners.append(
                Winner(
                    rank=rank,
                    name=row["Kod"],
                    percent=round(row["percent"], 2),
                    latest=int(row["Kurs_target"]),
                )
            )

        return winners
