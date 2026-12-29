"""Daily news volume and tone per asset from GDELT GKG 1.0 daily files.

Usage: python -m aais_project.data.gdelt START END OUT_DIR
Writes one small JSON per day (so an interrupted run can be resumed).
A day whose file does not exist is recorded as missing, never as zero.
"""

import datetime as dt
import io
import json
import re
import sys
import time
import zipfile
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from pathlib import Path

import requests

# Google Cloud Storage copy of data.gdeltproject.org
BASE = "https://storage.googleapis.com/data.gdeltproject.org/gkg"

# Organisation names recognised by GDELT in the article (lower case).
ORGS = {
    "AAPL": r"apple (?:inc|app|stores?|music|pay|computer|corp|watch|tv)\b|apple$",
    "MSFT": r"microsoft\b",
    "AMZN": r"amazon(?: com| inc| web services| prime| studios)?$|amazon com inc|amazon web services",
    "JPM": r"j ?p ?morgan\b",
    "JNJ": r"johnson (?:& |and )?johnson\b",
    "XOM": r"exxon",
    "WMT": r"wal-?mart\b",
    "BA": r"boeing\b",
    "GE": r"general electric\b|ge (?:aviation|aerospace|vernova|healthcare|capital|power)\b",
    "DIS": r"(?:walt )?disney(?: co| company| world| studios| plus| channel| inc)?\b",
    "SLG": r"sl green\b",
    "DEI": r"douglas emmett\b",
    "ESS": r"essex property\b",
    "CPT": r"camden property\b",
    "CUZ": r"cousins properties\b",
}
# "facebook"-style boilerplate such as "check price on amazon" is not matched because
# patterns are anchored to the start of an organisation name.
ORG_RE = {k: re.compile(r"(?:^|;)(?:" + v.replace("$", r"(?=;|$)") + ")") for k, v in ORGS.items()}

# City names in the GDELT location field.
REGIONS = {
    # GDELT codes most New York City mentions as plain "New York, United States" (the state).
    "NYC": ("#New York, United States", "Manhattan, New York", "Brooklyn, New York"),
    "LA": ("Los Angeles, California",),
    "SF": ("San Francisco, California",),
    "HOUSTON": ("Houston, Texas",),
    "ATLANTA": ("Atlanta, Georgia, United States",),
}

BTC_URL = re.compile(r"bitcoin|\bbtc\b")
ETH_URL = re.compile(r"ethereum|\beth\b|\bether\b")
CRYPTO_URL = re.compile(r"crypto(?!spor|graph)|blockchain")
OIL_URL = re.compile(r"oil-price|crude|\bopec\b|\bbrent\b|\bwti\b")
GOLD_URL = re.compile(r"gold-price|price-of-gold|gold-futures|bullion")


# Cheap literal checks, so the regular expressions run only where they can match.
ORG_HINT = {
    "AAPL": ("apple",), "MSFT": ("microsoft",), "AMZN": ("amazon",), "JPM": ("morgan",), "JNJ": ("johnson",),
    "XOM": ("exxon",), "WMT": ("mart",), "BA": ("boeing",), "GE": ("general electric", "ge aviation", "ge aerospace", "ge vernova",
    "ge healthcare", "ge capital", "ge power"), "DIS": ("disney",), "SLG": ("sl green",),
    "DEI": ("douglas emmett",), "ESS": ("essex property",), "CPT": ("camden property",),
    "CUZ": ("cousins properties",),
}
URL_HINT = re.compile(r"bitc|btc|eth|crypto|blockch|oil-p|crude|opec|brent|wti|gold|bullion")


def matches(themes, locations, orgs, url):
    keys = [k for k, h in ORG_HINT.items() if any(x in orgs for x in h) and ORG_RE[k].search(orgs)]
    if "United States" in locations:
        keys += [k for k, names in REGIONS.items() if any(n in locations for n in names)]
    if not URL_HINT.search(url):
        url = ""
    btc = "ECON_BITCOIN" in themes or BTC_URL.search(url)
    eth = "ethereum" in orgs or ETH_URL.search(url)
    if btc:
        keys.append("BTC")
    if eth:
        keys.append("ETH")
    if btc or eth or CRYPTO_URL.search(url):
        keys.append("CRYPTO")
    if "ECON_OILPRICE" in themes or OIL_URL.search(url):
        keys.append("OIL")
    if "ECON_GOLDPRICE" in themes or GOLD_URL.search(url):
        keys.append("GOLD")
    return keys


def one_day(args):
    day, out = args
    path = Path(out) / f"{day:%Y%m%d}.json"
    if path.exists():
        return
    for attempt in range(4):
        try:
            r = requests.get(f"{BASE}/{day:%Y%m%d}.gkg.csv.zip", timeout=120)
            if r.status_code == 404:
                path.write_text(json.dumps({"date": str(day), "missing": True}))
                return
            r.raise_for_status()
            z = zipfile.ZipFile(io.BytesIO(r.content))
            break
        except (requests.RequestException, zipfile.BadZipFile) as e:
            err = e
            time.sleep(2**attempt)
    else:
        print("FAILED", day, repr(err)[:150], flush=True)
        return
    total = [0, 0]
    agg = {}  # key -> [records, articles, sum(tone * articles)]
    with z.open(z.namelist()[0]) as f:
        next(f)
        for raw in f:
            c = raw.decode("utf-8", "replace").rstrip("\n").split("\t")
            if len(c) < 11 or not c[1].isdigit():
                continue
            n = int(c[1])
            total[0] += 1
            total[1] += n
            keys = matches(c[3], c[4], c[6], c[10].lower())
            if keys:
                try:
                    tone = float(c[7].split(",")[0])
                except ValueError:
                    continue
                for k in keys:
                    a = agg.setdefault(k, [0, 0, 0.0])
                    a[0] += 1
                    a[1] += n
                    a[2] += tone * n
    path.write_text(json.dumps({"date": str(day), "total": total, "agg": agg}))


def one_day_v2(day, out):
    """Fill a day that has no daily file from the 15-minute GKG 2.0 files that do exist."""
    base = BASE.replace("/gkg", "/gdeltv2")
    names = [f"{day:%Y%m%d}{q // 4:02d}{q % 4 * 15:02d}00.gkg.csv.zip" for q in range(96)]
    with ThreadPoolExecutor(8) as ex:
        replies = [r for r in ex.map(lambda n: requests.get(f"{base}/{n}", timeout=120), names) if r.status_code == 200]
    total, agg = 0, {}
    for r in replies:
        z = zipfile.ZipFile(io.BytesIO(r.content))
        for raw in z.open(z.namelist()[0]):
            c = raw.decode("utf-8", "replace").rstrip("\n").split("\t")
            if len(c) < 16:
                continue
            total += 1
            for k in matches(c[7], c[9], c[13].lower(), c[4].lower()):
                a = agg.setdefault(k, [0, 0, 0.0])
                a[0] += 1
                a[1] += 1
                a[2] += float(c[15].split(",")[0])
    # On days that have both kinds of file (checked on 2022-11-09 and 2025-06-13), topic counts
    # agree but the 15-minute files hold 1.315 times more articles in total.
    total = round(total / 1.315)
    d = {"date": str(day), "total": [total, total], "agg": agg, "files_15min": len(replies)}
    (Path(out) / f"{day:%Y%m%d}.json").write_text(json.dumps(d))


def main(start, end, out):
    Path(out).mkdir(parents=True, exist_ok=True)
    d0, d1 = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    days = [(d0 + dt.timedelta(i), out) for i in range((d1 - d0).days + 1)]
    with ProcessPoolExecutor(8) as ex:
        list(ex.map(one_day, days))
    for day in (dt.date(2022, 11, 10), dt.date(2023, 3, 23), dt.date(2025, 6, 14)):
        if d0 <= day <= d1 and json.loads((Path(out) / f"{day:%Y%m%d}.json").read_text()).get("missing"):
            one_day_v2(day, out)


if __name__ == "__main__":
    main(*sys.argv[1:4])
