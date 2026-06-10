"""Calculate zodiac signs and wheel coordinates for Animal Crossing villagers."""

from __future__ import annotations

import hashlib
import math
from datetime import date
from pathlib import Path

import pandas as pd

# Western zodiac date ranges: (sign, start (month, day), end (month, day))
ZODIAC_RANGES: list[tuple[str, tuple[int, int], tuple[int, int]]] = [
    ("Capricorn", (12, 22), (1, 19)),
    ("Aquarius", (1, 20), (2, 18)),
    ("Pisces", (2, 19), (3, 20)),
    ("Aries", (3, 21), (4, 19)),
    ("Taurus", (4, 20), (5, 20)),
    ("Gemini", (5, 21), (6, 20)),
    ("Cancer", (6, 21), (7, 22)),
    ("Leo", (7, 23), (8, 22)),
    ("Virgo", (8, 23), (9, 22)),
    ("Libra", (9, 23), (10, 22)),
    ("Scorpio", (10, 23), (11, 21)),
    ("Sagittarius", (11, 22), (12, 21)),
]

MONTHS = {
    "Jan": 1,
    "Feb": 2,
    "Mar": 3,
    "Apr": 4,
    "May": 5,
    "Jun": 6,
    "Jul": 7,
    "Aug": 8,
    "Sep": 9,
    "Oct": 10,
    "Nov": 11,
    "Dec": 12,
}

INNER_RADIUS = 56.0
OUTER_RADIUS = 100.0
RADIUS_MARGIN = 6.0
ANGLE_JITTER_FRACTION = 0.4


def parse_birthday(birthday: str) -> tuple[int, int]:
    """Parse '15-Jun' style birthday into (day, month_number)."""
    day_str, month_str = birthday.split("-")
    return int(day_str), MONTHS[month_str]


def day_of_year(month: int, day: int, year: int = 2001) -> int:
    return date(year, month, day).timetuple().tm_yday


def get_zodiac(month: int, day: int) -> str:
    """Return the western zodiac sign for a calendar date."""
    for sign, (start_month, start_day), (end_month, end_day) in ZODIAC_RANGES:
        if start_month > end_month:
            in_sign = (
                (month == start_month and day >= start_day)
                or (month == end_month and day <= end_day)
                or month > start_month
                or month < end_month
            )
        else:
            after_start = month > start_month or (month == start_month and day >= start_day)
            before_end = month < end_month or (month == end_month and day <= end_day)
            in_sign = after_start and before_end

        if in_sign:
            return sign

    raise ValueError(f"No zodiac sign found for {day}-{month}")


def sign_day_fraction(month: int, day: int, sign: str) -> float:
    """Return 0.0 at sign start and 1.0 at sign end."""
    for zodiac_sign, (start_month, start_day), (end_month, end_day) in ZODIAC_RANGES:
        if zodiac_sign != sign:
            continue

        start_doy = day_of_year(start_month, start_day)
        end_doy = day_of_year(end_month, end_day)
        current_doy = day_of_year(month, day)

        if start_doy > end_doy:
            total_days = (366 - start_doy) + end_doy
            position = (
                current_doy - start_doy
                if current_doy >= start_doy
                else (366 - start_doy) + current_doy
            )
        else:
            total_days = end_doy - start_doy
            position = current_doy - start_doy

        return position / total_days if total_days else 0.5

    return 0.5


def load_angle_ranges(polygon_path: str | Path) -> dict[str, tuple[float, float]]:
    """Read min/max outer-ring angles for each zodiac wedge."""
    polygons = pd.read_excel(polygon_path, sheet_name="Zodiac_Polygons")
    outer = polygons[polygons["Ring"] == "Outer"]
    ranges: dict[str, tuple[float, float]] = {}
    for zodiac in outer["Zodiac"].unique():
        wedge = outer[outer["Zodiac"] == zodiac]
        ranges[zodiac] = (wedge["Angle_Deg"].min(), wedge["Angle_Deg"].max())
    return ranges


def polar_to_cartesian(angle_deg: float, radius: float) -> tuple[float, float]:
    """Convert wheel polar coordinates to Tableau X/Y."""
    angle_rad = math.radians(angle_deg)
    x = radius * math.cos(angle_rad)
    y = radius * math.sin(angle_rad)
    return round(x, 4), round(y, 4)


def stable_uniform(key: str, low: float, high: float) -> float:
    """Return a reproducible pseudo-random float in [low, high] for a given key."""
    digest = hashlib.md5(key.encode(), usedforsecurity=False).hexdigest()
    unit = int(digest[:12], 16) / 0xFFFFFFFFFFFF
    return low + unit * (high - low)


def assign_villager_coordinates(
    villagers: pd.DataFrame,
    angle_ranges: dict[str, tuple[float, float]],
    inner_radius: float = INNER_RADIUS,
    outer_radius: float = OUTER_RADIUS,
) -> pd.DataFrame:
    """Add zodiac sign and wheel coordinates for every villager."""
    records: list[dict] = []

    for _, row in villagers.iterrows():
        day, month = parse_birthday(row["Birthday"])
        zodiac = get_zodiac(month, day)
        fraction = sign_day_fraction(month, day, zodiac)
        angle_min, angle_max = angle_ranges[zodiac]
        angle_deg = angle_max - fraction * (angle_max - angle_min)

        records.append(
            {
                "Name": row["Name"],
                "Species": row["Species"],
                "Gender": row["Gender"],
                "Personality": row["Personality"],
                "Birthday": row["Birthday"],
                "Birthday_Day": day,
                "Birthday_Month": month,
                "Zodiac": zodiac,
                "Zodiac_Fraction": round(fraction, 4),
                "Angle_Deg": round(angle_deg, 4),
                "Filename": row["Filename"],
            }
        )

    result = pd.DataFrame(records)
    result["Twin_Index"] = result.groupby("Birthday").cumcount()

    radius_min = inner_radius + RADIUS_MARGIN
    radius_max = outer_radius - RADIUS_MARGIN
    placed_angles: list[float] = []
    placed_radii: list[float] = []

    for _, row in result.iterrows():
        angle_min, angle_max = angle_ranges[row["Zodiac"]]
        wedge_span = angle_max - angle_min
        seed_base = f"{row['Name']}|{row['Birthday']}|{row['Twin_Index']}"

        # Birthday sets the rough position along the wedge; jitter fills the sector.
        angle_jitter = stable_uniform(
            f"{seed_base}|angle",
            -ANGLE_JITTER_FRACTION,
            ANGLE_JITTER_FRACTION,
        ) * wedge_span
        angle_deg = row["Angle_Deg"] + angle_jitter
        angle_deg = max(angle_min + 1.0, min(angle_max - 1.0, angle_deg))

        radius = stable_uniform(f"{seed_base}|radius", radius_min, radius_max)
        placed_angles.append(round(angle_deg, 4))
        placed_radii.append(round(radius, 4))

    result["Angle_Deg"] = placed_angles
    result["Radius"] = placed_radii

    coords = result.apply(
        lambda row: polar_to_cartesian(row["Angle_Deg"], row["Radius"]),
        axis=1,
        result_type="expand",
    )
    result["X"] = coords[0]
    result["Y"] = coords[1]

    return result


def build_villager_dataset(
    villagers_path: str | Path,
    polygon_path: str | Path,
) -> pd.DataFrame:
    """Load raw villager data and return Tableau-ready coordinates."""
    villagers = pd.read_csv(villagers_path, sep=";")
    angle_ranges = load_angle_ranges(polygon_path)
    return assign_villager_coordinates(villagers, angle_ranges)


def add_zodiac_metadata(
    villagers_with_coords: pd.DataFrame,
    polygon_path: str | Path,
) -> pd.DataFrame:
    """Join zodiac order, symbol, and polygon id for Tableau."""
    labels = pd.read_excel(polygon_path, sheet_name="Zodiac_Labels")
    metadata = labels[["Zodiac", "Symbol", "Date_Range", "Zodiac_Order"]].copy()
    metadata["Polygon_ID"] = metadata["Zodiac_Order"].astype(str).str.zfill(2) + "_" + metadata["Zodiac"]

    return villagers_with_coords.merge(metadata, on="Zodiac", how="left")
