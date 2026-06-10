# Animal Crossing Zodiac Map

Interactive Tableau dashboard exploring **391 Animal Crossing villagers** through western zodiac signs, birthdays, and personality traits.

**[View live dashboard on Tableau Public →](https://public.tableau.com/app/profile/katja.blau/viz/AnimalCrossingZodiacMap/Dashboard)**

![Animal Crossing Zodiac Map dashboard](docs/dashboard.png)

## Features

- **Birthday picker** — select any calendar day and meet your birthday twin(s)
- **Zodiac wheel** — all villagers plotted inside their astrological wedge
- **Sign gallery** — browse every villager in the sign of your selected birthday
- **Stacked bar chart** — villager counts by zodiac, colored by personality or hobby

## Project structure

```
├── data/
│   ├── processed/          # Tableau-ready CSV exports (committed)
│   └── raw/                # Source data (not in repo — see data/raw/README.md)
├── docs/
│   └── dashboard.png       # Dashboard screenshot
├── notebooks/
│   └── zodiac_wheel.ipynb  # Data pipeline & wheel preview
├── scripts/
│   └── generate_birthday_parameter.py
├── src/
│   └── zodiac_placement.py # Zodiac logic & polar coordinates
└── requirements.txt
```

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Add raw data files to `data/raw/` (see [data/raw/README.md](data/raw/README.md)), then:

```bash
jupyter notebook notebooks/zodiac_wheel.ipynb
```

Regenerate the birthday parameter list:

```bash
python scripts/generate_birthday_parameter.py
```

## Tableau data sources

| File | Use |
|------|-----|
| `data/processed/villagers_zodiac_coordinates.csv` | Villager dots on the wheel |
| `data/processed/birthday_parameter_values.csv` | Birthday Selector parameter (sort by `Calendar_Order`) |
| `data/raw/animal_crossing_zodiac_wheel_tableau_coordinates.xlsx` | Wheel polygons & sign labels |

Connect these in Tableau Public. Villager portraits use **custom shapes** in your local Tableau shapes folder (not included here).

## How coordinates work

`src/zodiac_placement.py` assigns each villager:

1. A **zodiac sign** from their birthday
2. An **angle** along the wedge (birthday position within the sign)
3. A **stable random radius** so villagers spread naturally inside the wedge (not on a single ring)

## License & attribution

Animal Crossing is © Nintendo. This is a fan-made, non-commercial data visualization project.

Villager data sourced from community datasets. Images are not distributed in this repository.
