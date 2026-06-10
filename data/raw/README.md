# Raw data (not included in this repository)

Place the following files here before running the notebook:

| File | Description |
|------|-------------|
| `villagers.csv` | Villager roster with birthdays (`;` separator). Source: [ACNH API / community datasets](https://github.com/alexislours/ACNHAPI) or similar. |
| `animal_crossing_zodiac_wheel_tableau_coordinates.xlsx` | Zodiac wheel polygon coordinates (`Zodiac_Polygons`, `Zodiac_Labels` sheets). |

## Villager images

Villager PNG portraits are **not** stored in this repo (copyright / size). For the Tableau dashboard, copy shapes into your local Tableau repository:

`~/Documents/Eigenes Tableau-Repository/Formen/Villagers/`

Filename rule: spaces → underscores (e.g. `Agent S` → `Agent_S.png`).

Processed coordinates are exported to `data/processed/` by `notebooks/zodiac_wheel.ipynb`.
