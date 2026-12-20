# Live check of fetch_eia930_ba(). Run from ~/NEXTGW: python3 ba_live_check.py
import json, os
for line in open(".env"):
    if line.strip().startswith("EIA_API_KEY="):
        os.environ["EIA_API_KEY"] = line.split("=", 1)[1].strip().strip('"').strip("'")
nb = json.load(open("hosting_capacity_data.ipynb"))
g = {}
for c in nb["cells"]:
    s = "".join(c["source"])
    if c["cell_type"] == "code" and any(k in s for k in ["RUN_LIVE = False", "def to_utc", "def check_full_year",
                                                          "def eia_get_all", "def fetch_eia930_ba"]):
        exec(s, g)
for kind in ["demand", "solar", "wind"]:
    d = g["fetch_eia930_ba"](kind, g["YEAR"])
    d.to_csv(f"data/raw/eia930_ba_{kind}_{g['YEAR']}.csv", index=False)
    g["check_full_year"](d, g["YEAR"])
    g["check_values"](d, kind)
    print(d.groupby("area_id")["value_mw"].agg(["count", "min", "mean", "max"]).round(0).to_string())
