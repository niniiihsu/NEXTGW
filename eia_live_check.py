# Live check of the notebook's EIA fetch code. Reads EIA_API_KEY from .env; never prints it.
import json, os, re, sys
import pandas as pd

folder = sys.argv[1]
for line in open(os.path.join(folder, ".env")):
    if line.strip().startswith("EIA_API_KEY="):
        os.environ["EIA_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
KEY = os.environ.get("EIA_API_KEY", "")
assert KEY, "EIA_API_KEY missing from .env"

def scrub(text):
    return re.sub(r"api_key=[^&\s]+", "api_key=***", str(text)).replace(KEY, "***")

nb_path = sys.argv[2] if len(sys.argv) > 2 else os.path.join(folder, "hosting_capacity_data.ipynb")
nb = json.load(open(nb_path))
cells = ["".join(c["source"]) for c in nb["cells"] if c["cell_type"] == "code"]
g = {}
os.chdir(os.environ.get("WORKDIR", "."))
for src in cells:
    if any(name in src for name in ["def to_utc", "def check_full_year", "def eia_get_all",
                                    "def fetch_subregion_demand", "RUN_LIVE = False", "def check_values"]):
        exec(src, g)

year = int(os.environ.get("YEAR", g["YEAR"]))
try:
    d = g["fetch_subregion_demand"]("MISO", year)
except Exception as e:
    print("FETCH FAILED:", type(e).__name__, scrub(e)); sys.exit(1)

print(f"rows: {len(d)}, areas: {d['area_id'].nunique()} -> {sorted(d['area_id'].unique())}")
print("time range:", d["time_utc"].min(), "to", d["time_utc"].max())
g["check_full_year"](d, year)
if "check_values" in g:
    g["check_values"](d, "demand")
outside = d[(d["time_utc"].dt.year != year)]
print("rows outside the year:", len(outside))
print("NaN values:", int(d["value_mw"].isna().sum()), " negative values:", int((d["value_mw"] < 0).sum()))
print(d.groupby("area_id")["value_mw"].describe()[["count", "min", "mean", "max"]].round(0))
# Daily shape sanity: in UTC, MISO demand should peak ~20-23 UTC (afternoon Central time)
peak = d.assign(h=d["time_utc"].dt.hour).groupby("h")["value_mw"].mean().idxmax()
print("hour (UTC) with highest average demand:", peak)
d.to_csv(f"eia930_miso_subregion_demand_{year}.csv", index=False)
