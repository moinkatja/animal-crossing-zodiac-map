#!/usr/bin/env python3
"""Build calendar-ordered birthday values for the Tableau Birthday Selector parameter."""

from __future__ import annotations

import sys
from calendar import month_name
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from zodiac_placement import MONTHS, get_zodiac  # noqa: E402

MONTH_ABBR = {v: k for k, v in MONTHS.items()}
DAYS_IN_MONTH = [31, 29, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]


def main() -> None:
    villagers_path = ROOT / "data/processed/villagers_zodiac_coordinates.csv"
    if not villagers_path.exists():
        villagers_path = ROOT / "data/raw/villagers.csv"
        villagers = pd.read_csv(villagers_path, sep=";")
        birthday_col = "Birthday"
    else:
        villagers = pd.read_csv(villagers_path)
        birthday_col = "Birthday"

    counts = villagers[birthday_col].value_counts().to_dict()
    rows: list[dict] = []
    order = 0

    for month in range(1, 13):
        abbr = MONTH_ABBR[month]
        for day in range(1, DAYS_IN_MONTH[month - 1] + 1):
            order += 1
            birthday = f"{day}-{abbr}"
            rows.append(
                {
                    "Birthday": birthday,
                    "Birthday_Day": day,
                    "Birthday_Month": month,
                    "Birthday_Sort": month * 100 + day,
                    "Display_Label": f"{day:02d} {month_name[month]}",
                    "Calendar_Order": order,
                    "Zodiac": get_zodiac(month, day),
                    "Villager_Count": counts.get(birthday, 0),
                }
            )

    out = pd.DataFrame(rows)
    out_path = ROOT / "data/processed/birthday_parameter_values.csv"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out.to_csv(out_path, index=False)
    print(f"Wrote {len(out)} rows to {out_path}")


if __name__ == "__main__":
    main()
