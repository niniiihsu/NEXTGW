# Downloads and unzips EIA-860 (plant locations and sizes). Run from ~/NEXTGW: python3 get_eia860.py
import io, os, zipfile, requests
year = 2023
url = f"https://www.eia.gov/electricity/data/eia860/xls/eia860{year}.zip"
r = requests.get(url, headers={"User-Agent": "Mozilla/5.0 (research data download)"}, timeout=300)
print(url, r.status_code, len(r.content), "bytes")
r.raise_for_status()
os.makedirs("data/raw/eia860", exist_ok=True)
z = zipfile.ZipFile(io.BytesIO(r.content))
z.extractall("data/raw/eia860")
print("Unzipped:", z.namelist())
