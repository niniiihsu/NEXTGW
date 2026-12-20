# Saves a few raw files so Claude can look inside them. Run from ~/NEXTGW: python3 probe_save.py
import os, requests
H = {"User-Agent": "Mozilla/5.0 (research data download)"}
os.makedirs("data/raw/probe", exist_ok=True)
for name, url in [
    ("miso_fuel_mix_2023.xlsx", "https://docs.misoenergy.org/marketreports/historical_gen_fuel_mix_2023.xlsx"),
    ("nyiso_menu.htm", "http://mis.nyiso.com/public/menu.htm"),
    ("nyiso_rtfuelmix_202307.zip", "http://mis.nyiso.com/public/csv/rtfuelmix/20230701rtfuelmix_csv.zip"),
]:
    r = requests.get(url, headers=H, timeout=120)
    open(f"data/raw/probe/{name}", "wb").write(r.content)
    print(name, r.status_code, len(r.content), "bytes")
