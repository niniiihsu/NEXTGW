# Live check of the notebook's PJM solar/wind fetcher. Run from ~/NEXTGW: python3 pjm_live_check.py
import json, os
nb = json.load(open("hosting_capacity_data.ipynb"))
g = {}
for c in nb["cells"]:
    s = "".join(c["source"])
    if c["cell_type"] == "code" and any(k in s for k in ["RUN_LIVE = False", "def to_utc", "def check_full_year", "def pjm_public_key"]):
        exec(s, g)
for kind in ["solar", "wind"]:
    d = g["fetch_pjm_renewables"](kind, g["YEAR"])
    d.to_csv(f"data/raw/pjm_{kind}_{g['YEAR']}.csv", index=False)
    print("Areas:", sorted(d["area_id"].unique()))
    g["check_full_year"](d, g["YEAR"])
    g["check_values"](d, kind)
    print(d.groupby("area_id")["value_mw"].describe()[["count", "min", "mean", "max"]].round(0))
    if kind == "solar":
        prof = d.assign(h=d["time_utc"].dt.hour).groupby("h")["value_mw"].mean()
        print("solar peak hour (UTC):", prof.idxmax(), "(expect about 17, i.e. 1 pm Eastern)")
