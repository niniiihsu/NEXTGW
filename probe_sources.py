# Checks candidate download links for MISO, NYISO and ISO-NE solar/wind data and prints what comes back.
# Run from ~/NEXTGW: python3 probe_sources.py
import io, re, sys, zipfile
import pandas as pd, requests

sys.stdout = open("probe_output.txt", "w")   # saved so Claude can read it

H = {"User-Agent": "Mozilla/5.0 (research data download)"}

def show(name, url):
    print(f"\n=== {name}\n{url}")
    try:
        r = requests.get(url, headers=H, timeout=60)
    except Exception as e:
        print("  FAILED:", type(e).__name__, str(e)[:200]); return None
    print("  status", r.status_code, "|", r.headers.get("content-type"), "|", len(r.content), "bytes")
    if not r.ok: return None
    data = r.content
    if data[:2] == b"PK":
        z = zipfile.ZipFile(io.BytesIO(data)); names = z.namelist()
        print("  zip with", len(names), "files, e.g.", names[:3])
        if url.endswith(".xlsx"):
            try:
                x = pd.ExcelFile(io.BytesIO(data)); print("  sheets:", x.sheet_names)
                for s in x.sheet_names[:2]:
                    print(pd.read_excel(x, s, header=None, nrows=8).to_string()[:1500])
            except Exception as e:
                print("  could not read the Excel file:", type(e).__name__, str(e)[:200])
        else:
            print("  first file head:\n   ", z.read(names[0]).decode(errors="replace")[:600].replace("\n", "\n    "))
    else:
        print("  head:\n   ", data[:600].decode(errors="replace").replace("\n", "\n    "))
    return r

# MISO: yearly historical generation fuel mix (hourly, by region)
show("MISO fuel mix 2023", "https://docs.misoenergy.org/marketreports/historical_gen_fuel_mix_2023.xlsx")

# NYISO: real-time fuel mix (whole NYISO, includes wind) and the list of public datasets
show("NYISO rtfuelmix monthly zip", "http://mis.nyiso.com/public/csv/rtfuelmix/20230701rtfuelmix_csv.zip")
r = show("NYISO public dataset menu", "http://mis.nyiso.com/public/menu.htm")
if r is not None:
    links = sorted(set(re.findall(r'href="([^"]+)"', r.text)))
    hits = [l for l in links if re.search(r"solar|btm|wind|renew", l, re.I)]
    print("  dataset links mentioning solar/btm/wind:", hits[:30])
    print("  all dataset links:", links[:200])

# ISO-NE: public reports page
show("ISO-NE fuel mix page", "https://www.iso-ne.com/isoexpress/web/reports/operations/-/tree/gen-fuel-mix")

for name, url in [
    ("ISO-NE fuel mix CSV", "https://www.iso-ne.com/transform/csv/genfuelmix?start=20230701"),
    ("ISO-NE hourly solar CSV", "https://www.iso-ne.com/transform/csv/hourlysolar?start=20230701"),
    ("ISO-NE BTM solar CSV", "https://www.iso-ne.com/transform/csv/btmsolar?start=20230701"),
]:
    show(name, url)
sys.stdout.close()
