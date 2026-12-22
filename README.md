# ECO346 Lab Exam — FA24-BED-028

## Student Information

- Registration Number: FA24-BED-028
- Course: Data Visualization Techniques for Economists
- Registration Number N: 28
- Focus Row k: 28
- World Variant: W2
- District Variant: D1
- Focus Country: Barbados (BRB)
- Focus District: Swabi (128)
- Software: Python

## W2 — Robinson versus Equal Earth

### Prediction

I predicted that Pakistan's projected area would remain approximately the same and Africa's share of the total projected area would decrease.

### Results

| Continent / Map Category | Robinson (%) | Equal Earth (%) |
|---|---:|---:|
| Africa | 19.249 | 22.178 |
| Asia | 21.913 | 23.144 |
| Europe | 20.692 | 17.081 |
| North America | 20.930 | 18.134 |
| Oceania | 5.684 | 6.299 |
| Seven seas (open ocean) | 0.009 | 0.009 |
| South America | 11.523 | 13.155 |

- Africa's Robinson area share: **19.2%**
- Europe's Robinson area share: **20.7%**
- Pakistan's Robinson to Equal Earth area ratio: **0.91**

Pakistan was used because Barbados has no map unit at this resolution. Antarctica was excluded from the area calculations.

### Comparison with Prediction

Africa's share fell from 22.2% to 19.2%, as I predicted, while Europe's rose from 17.1% to 20.7%. Pakistan's ratio was 0.91, meaning its projected area was about 9% smaller, broadly consistent with my prediction of a similar size. The Chapter 7 concept is projection distortion: Robinson is a compromise projection, whereas Equal Earth preserves relative areas.

### Visualization

![Robinson versus Equal Earth](figures/world_W2.svg)

## D1 — Domestic versus Foreign Remittances

### Prediction

I predicted that Swabi's domestic remittance share would be lower than its foreign remittance share and that fewer districts would have zero domestic remittance shares.

### Results

| Measure | Foreign | Domestic |
|---|---:|---:|
| Fisher–Jenks upper bounds (%) | 2.75, 8.39, 15.84, 25.89, 37.68 | 4.27, 12.28, 25.04, 40.44, 65.09 |
| Zero-share districts | 43 | 27 |
| Swabi share (%) | 21.3151 | 21.2723 |
| Swabi class (1–5) | 4 | 3 |
| Swabi households | 158 | 158 |

### Domestic Fisher–Jenks Class Breaks

| Class | Upper Bound (%) |
|---|---:|
| 1 | 4.27 |
| 2 | 12.28 |
| 3 | 25.04 |
| 4 | 40.44 |
| 5 | 65.09 |

### Comparison with Prediction

My prediction was correct in direction, although Swabi's domestic share was only slightly lower (21.27% versus 21.32%). Zero-share districts fell from 43 to 27. Swabi moved from class 4 to class 3 because the domestic distribution has higher class boundaries. The Chapter 7 concept is choropleth classification: Fisher–Jenks breaks depend on the distribution, so the same colour need not represent the same percentage across separately classified maps.

### Visualization

![Domestic versus Foreign Remittances](figures/district_D1.svg)

## Methodology

### World Map

- Used World Bank remittance data for 2023.
- Removed aggregate observations.
- Retained the original Assignment 3 country-code matching method.
- Excluded Antarctica from area calculations.
- Compared Robinson (ESRI:54030) with Equal Earth (EPSG:8857).
- Used an identical colour scale for both maps.

### District Map

- Calculated weighted household shares receiving domestic remittances.
- Used household weights and excluded missing observations.
- Applied five Fisher–Jenks classes.
- Compared domestic and foreign remittance distributions.
- Identified districts with fewer than 50 sampled households.
- Distinguished unsurveyed regions from districts with zero remittances.

## Data Sources

- DVTE course repository
- World Bank World Development Indicators
- Natural Earth geographic boundaries
- Household survey data provided in the course repository

## Reproduction Instructions

Install the required Python libraries:

    pip install pandas numpy geopandas matplotlib requests

Run the following scripts from the repository root:

    python code/world_W2.py
    python code/district_D1.py

The scripts read the DVTE course data online by default. Alternatively, set DVTE_DATA to a local copy of the course data directory.

Fisher–Jenks classification is implemented using exact dynamic programming. The foreign remittance breaks reproduce the original Assignment 4 results.

The generated SVG figures are stored in the figures directory.
