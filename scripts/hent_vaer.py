"""Henter værvarsel for Utsikten (Holtardalen, Rauland) fra api.met.no og skriver weather.json."""
import json, sys, urllib.request, datetime as dt
from zoneinfo import ZoneInfo
LAT, LON = 59.72, 7.98
TZ = ZoneInfo("Europe/Oslo")
url = f"https://api.met.no/weatherapi/locationforecast/2.0/compact?lat={LAT}&lon={LON}"
req = urllib.request.Request(url, headers={"User-Agent": "hytta-utsikten/1.0 (personal cabin page)"})
d = json.load(urllib.request.urlopen(req, timeout=30))
days = {}
for t in d["properties"]["timeseries"]:
    when = dt.datetime.fromisoformat(t["time"].replace("Z", "+00:00")).astimezone(TZ)
    key = when.date().isoformat()
    day = days.setdefault(key, {"date": key, "min": None, "max": None, "precip": 0.0, "wind": 0.0, "symbol": None, "_dist": 99})
    det = t["data"]["instant"]["details"]
    temp = det.get("air_temperature")
    if temp is not None:
        day["min"] = temp if day["min"] is None else min(day["min"], temp)
        day["max"] = temp if day["max"] is None else max(day["max"], temp)
    day["wind"] = max(day["wind"], det.get("wind_speed", 0))
    n1 = t["data"].get("next_1_hours"); n6 = t["data"].get("next_6_hours")
    if n1: day["precip"] += n1["details"].get("precipitation_amount", 0)
    elif n6 and when.hour % 6 == 0: day["precip"] += n6["details"].get("precipitation_amount", 0)
    sym = (n6 or n1 or t["data"].get("next_12_hours") or {}).get("summary", {}).get("symbol_code")
    dist = abs(when.hour - 12)
    if sym and dist < day["_dist"]:
        day["symbol"], day["_dist"] = sym, dist
out = []
for k in sorted(days)[:8]:
    x = days[k]; x.pop("_dist")
    if x["min"] is None or x["symbol"] is None: continue
    x["min"], x["max"] = round(x["min"]), round(x["max"])
    x["precip"], x["wind"] = round(x["precip"], 1), round(x["wind"])
    out.append(x)
doc = {"updated": dt.datetime.now(TZ).isoformat(timespec="minutes"), "place": "Holtardalen, Rauland", "source": "MET Norway / Yr", "days": out[:7]}
json.dump(doc, open(sys.argv[1], "w"), ensure_ascii=False, indent=1)
print(json.dumps(doc, ensure_ascii=False)[:900])
