"""Fetch XEQT.TO daily prices from Yahoo Finance and write xeqt/data.csv."""
import csv, json, os, sys, time, urllib.request
from datetime import datetime, timezone, timedelta

URL = "https://query1.finance.yahoo.com/v8/finance/chart/XEQT.TO?interval=1d&period1=0&period2={now}"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data.csv")

def get():
    last = None
    for i in range(4):
        try:
            req = urllib.request.Request(URL.format(now=int(time.time()) + 86400), headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.load(r)
        except Exception as e:
            last = e
            time.sleep(10 * (i + 1))
    sys.exit(f"fetch failed: {last}")

res = get()["chart"]["result"][0]
off = res["meta"].get("gmtoffset", -18000)
q = res["indicators"]["quote"][0]
rows = []
for i, ts in enumerate(res["timestamp"]):
    o, h, l, c = q["open"][i], q["high"][i], q["low"][i], q["close"][i]
    if o is None:
        continue
    d = datetime.fromtimestamp(ts + off, timezone.utc).strftime("%Y-%m-%d")
    rows.append([d, f"{o:.2f}", f"{h:.2f}" if h else "", f"{l:.2f}" if l else "", f"{c:.2f}" if c else ""])

dedup = {}
if os.path.exists(OUT):
    with open(OUT) as f:
        old = list(csv.reader(f))[1:]
    # keep earlier rows only if they were daily (skip weekend-dated weekly bars)
    for r in old:
        if r and datetime.strptime(r[0], "%Y-%m-%d").weekday() < 5:
            dedup[r[0]] = r
for r in rows:
    dedup[r[0]] = r
with open(OUT, "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["date", "open", "high", "low", "close"])
    w.writerows(dedup[k] for k in sorted(dedup))
print(f"wrote {len(dedup)} rows, latest {max(dedup)}")
