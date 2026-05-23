"""Build metro roster table and population-scaled US map."""

from __future__ import annotations

import io
import json
import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
import pandas as pd
import requests
import shapefile


ROOT = Path(__file__).resolve().parents[1]
ROSTER = ROOT / "data" / "processed" / "us_metro_roster_2024_2025.csv"
CACHE = ROOT / "data" / "cache" / "census_geo"
TABLES = ROOT / "reports" / "tables"
FIGURES = ROOT / "reports" / "manuscript_figures"

STATE_SHAPE_URL = "https://www2.census.gov/geo/tiger/GENZ2023/shp/cb_2023_us_state_20m.zip"
UA_POP_URL = "https://tigerweb.geo.census.gov/tigerwebmain/Files/acs24/tigerweb_acs24_ua_2020_tab20_us.html"
CSA_POP_URL = "https://tigerweb.geo.census.gov/tigerwebmain/Files/acs24/tigerweb_acs24_csa_2020_tab20_us.html"
COUNTY_POP_URL = "https://www2.census.gov/programs-surveys/popest/datasets/2020-2024/counties/totals/co-est2024-alldata.csv"
GEOCODER_URL = "https://geocoding.geo.census.gov/geocoder/geographies/coordinates"

REGION_NAMES = {
    "1": "Northeast",
    "2": "Midwest",
    "3": "South",
    "4": "West",
}


def download_zip(url: str, target_dir: Path) -> Path:
    target_dir.mkdir(parents=True, exist_ok=True)
    marker = target_dir / ".complete"
    if marker.exists():
        return target_dir
    response = requests.get(url, timeout=60)
    response.raise_for_status()
    with zipfile.ZipFile(io.BytesIO(response.content)) as archive:
        archive.extractall(target_dir)
    marker.write_text(url, encoding="utf-8")
    return target_dir


def cached_table(url: str, cache_name: str) -> pd.DataFrame:
    path = CACHE / cache_name
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        return pd.read_csv(path, dtype=str)
    if url.endswith(".html"):
        frame = pd.read_html(url)[0].astype(str)
    else:
        frame = pd.read_csv(url, dtype=str, encoding="latin1")
    frame.to_csv(path, index=False)
    return frame


def population_tables() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    ua = cached_table(UA_POP_URL, "tigerweb_ua_2020_population.csv")
    csa = cached_table(CSA_POP_URL, "tigerweb_csa_2020_population.csv")
    county = cached_table(COUNTY_POP_URL, "co_est2024_county_population.csv")
    ua["POP100"] = pd.to_numeric(ua["POP100"], errors="coerce")
    csa["POP100"] = pd.to_numeric(csa["POP100"], errors="coerce")
    county["POPESTIMATE2024"] = pd.to_numeric(county["POPESTIMATE2024"], errors="coerce")
    county["GEOID"] = county["STATE"].str.zfill(2) + county["COUNTY"].str.zfill(3)
    return ua.set_index("GEOID"), csa.set_index("GEOID"), county.set_index("GEOID")


def geocode(row: pd.Series) -> dict[str, object]:
    cache_path = CACHE / "geocoder" / f"{int(row['location_id'])}.json"
    cache_path.parent.mkdir(parents=True, exist_ok=True)
    if cache_path.exists():
        return json.loads(cache_path.read_text(encoding="utf-8"))
    response = requests.get(
        GEOCODER_URL,
        params={
            "x": float(row["longitude"]),
            "y": float(row["latitude"]),
            "benchmark": "Public_AR_Current",
            "vintage": "Current_Current",
            "format": "json",
        },
        timeout=60,
    )
    response.raise_for_status()
    payload = response.json()
    cache_path.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    return payload


def first_geo(payload: dict[str, object], key: str) -> dict[str, object]:
    geographies = payload.get("result", {}).get("geographies", {})
    values = geographies.get(key, [])
    return values[0] if values else {}


def build_roster_table() -> pd.DataFrame:
    ua_pop, csa_pop, county_pop = population_tables()

    roster = pd.read_csv(ROSTER)
    rows: list[dict[str, object]] = []
    for record in roster.sort_values("location_id").to_dict("records"):
        row = pd.Series(record)
        payload = geocode(row)
        state = first_geo(payload, "States")
        county = first_geo(payload, "Counties")
        urban = first_geo(payload, "Urban Areas")
        csa = first_geo(payload, "Combined Statistical Areas")

        state_abbrev = str(state.get("STUSAB", ""))
        state_name = str(state.get("NAME", ""))
        region = REGION_NAMES.get(str(state.get("REGION", "")), "Unknown")
        county_geoid = f"{county.get('STATE', '')}{county.get('COUNTY', '')}"
        county_name = str(county.get("NAME", ""))

        if urban and str(urban.get("GEOID", "")) in ua_pop.index:
            pop_row = ua_pop.loc[str(urban["GEOID"])]
            population = int(pop_row["POP100"])
            population_basis = str(pop_row["NAME"])
            population_geography = "2020 Census urban area"
        elif csa and str(csa.get("GEOID", "")) in csa_pop.index:
            pop_row = csa_pop.loc[str(csa["GEOID"])]
            population = int(pop_row["POP100"])
            population_basis = str(pop_row["NAME"])
            population_geography = "2020 Census combined statistical area"
        elif county_geoid in county_pop.index:
            pop_row = county_pop.loc[county_geoid]
            population = int(pop_row["POPESTIMATE2024"])
            population_basis = f"{pop_row['CTYNAME']}, {state_abbrev}"
            population_geography = "2024 Census county estimate"
        else:
            population = 0
            population_basis = county_name or state_name
            population_geography = "unmatched"

        rows.append(
            {
                "location_id": int(record["location_id"]),
                "study_metro_key": str(record["metro_key"]),
                "monitor_name": str(record["name"]),
                "state": state_abbrev,
                "census_region": region,
                "latitude": float(record["latitude"]),
                "longitude": float(record["longitude"]),
                "coverage_pct_2024_2025": float(record["coverage_pct_2024_2025"]),
                "population_basis": population_basis,
                "population_geography": population_geography,
                "population_context_count": population,
            }
        )
    out = pd.DataFrame(rows)
    TABLES.mkdir(parents=True, exist_ok=True)
    out.to_csv(TABLES / "table_12_metro_roster_regions.csv", index=False)
    return out


def draw_state_shape(ax, shape_rec) -> None:
    shape = shape_rec.shape
    points = shape.points
    parts = list(shape.parts) + [len(points)]
    for start, end in zip(parts[:-1], parts[1:]):
        segment = points[start:end]
        xs = [point[0] for point in segment]
        ys = [point[1] for point in segment]
        ax.plot(xs, ys, color="#9aa8b2", linewidth=0.55, zorder=1)


def build_map(roster: pd.DataFrame) -> None:
    state_dir = download_zip(STATE_SHAPE_URL, CACHE / "states_20m")
    shp = next(state_dir.glob("*.shp"))
    reader = shapefile.Reader(str(shp))

    fig, ax = plt.subplots(figsize=(11, 7), dpi=220)
    fig.patch.set_facecolor("white")
    ax.set_facecolor("#f7fafc")
    for shape_rec in reader.iterShapeRecords():
        attrs = shape_rec.record.as_dict()
        if attrs.get("STUSPS") in {"AK", "HI", "PR", "GU", "VI", "MP", "AS"}:
            continue
        draw_state_shape(ax, shape_rec)

    colors = {
        "Northeast": "#2454a6",
        "Midwest": "#2a9d55",
        "South": "#d07a2d",
        "West": "#8b5fbf",
        "Unknown": "#555555",
    }
    max_pop = max(float(roster["population_context_count"].max()), 1.0)
    for region, group in roster.groupby("census_region"):
        sizes = 55 + (group["population_context_count"].astype(float) / max_pop) ** 0.5 * 720
        ax.scatter(
            group["longitude"],
            group["latitude"],
            s=sizes,
            color=colors.get(region, "#555555"),
            alpha=0.65,
            edgecolor="white",
            linewidth=0.8,
            label="_nolegend_",
            zorder=3,
        )

    label_rows = roster.sort_values("population_context_count", ascending=False).head(10)
    for _, row in label_rows.iterrows():
        ax.text(
            row["longitude"] + 0.35,
            row["latitude"] + 0.2,
            str(row["study_metro_key"]).split("-")[0][:22],
            fontsize=6.6,
            color="#1d2733",
            zorder=4,
        )

    ax.set_xlim(-125, -66)
    ax.set_ylim(24, 50)
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.set_title(
        "US PM2.5 Benchmark Monitor Roster by Census Region and Population Context",
        fontsize=13,
        weight="bold",
        color="#17202a",
        pad=10,
    )
    region_handles = [
        Line2D(
            [0],
            [0],
            marker="o",
            color="none",
            markerfacecolor=color,
            markeredgecolor="white",
            markersize=8,
            label=region,
            alpha=0.75,
        )
        for region, color in colors.items()
        if region in set(roster["census_region"])
    ]
    region_legend = ax.legend(
        handles=region_handles,
        loc="upper left",
        frameon=True,
        framealpha=0.92,
        edgecolor="#d6dde5",
        fontsize=7.5,
        title="Census region",
        title_fontsize=8,
    )
    ax.add_artist(region_legend)

    for pop, label in [(250_000, "0.25M"), (1_000_000, "1M"), (5_000_000, "5M")]:
        ax.scatter([], [], s=55 + (pop / max_pop) ** 0.5 * 720, color="#6b7280", alpha=0.35, label=label)
    ax.legend(
        loc="lower left",
        bbox_to_anchor=(0.0, 0.05),
        frameon=True,
        framealpha=0.92,
        edgecolor="#d6dde5",
        fontsize=7.2,
        title="Population basis",
        title_fontsize=8,
        scatterpoints=1,
    )
    fig.text(
        0.05,
        0.035,
        "Bubble area is scaled by Census urban-area population at the monitor coordinate; CSA or county population is used when no urban area is returned.",
        fontsize=7.2,
        color="#4a5568",
    )

    FIGURES.mkdir(parents=True, exist_ok=True)
    out = FIGURES / "figure_06_metro_roster_map.png"
    fig.savefig(out, bbox_inches="tight", pad_inches=0.08)
    plt.close(fig)

    manifest_path = FIGURES / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8")) if manifest_path.exists() else []
    manifest = [item for item in manifest if item.get("file") != out.name]
    manifest.append(
        {
            "file": out.name,
            "caption": "US benchmark monitor roster by Census region, with bubble area scaled by 2020 Census population context.",
        }
    )
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding="utf-8")


def main() -> None:
    roster = build_roster_table()
    build_map(roster)
    print(f"Wrote {TABLES / 'table_12_metro_roster_regions.csv'}")
    print(f"Wrote {FIGURES / 'figure_06_metro_roster_map.png'}")


if __name__ == "__main__":
    main()
