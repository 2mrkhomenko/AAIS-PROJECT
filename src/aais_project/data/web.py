"""Prices from Yahoo Finance and daily Wikipedia pageviews."""

import io
import re
import time
from pathlib import Path

import pandas as pd
import requests

UA = {"User-Agent": "Mozilla/5.0 (student research script)"}
WIKI_UA = {"User-Agent": "student-research-script/0.1 python-requests"}


def yahoo(symbol, start, end):
    """Daily close and adjusted close; also returns the exchange's instrument name."""
    p1, p2 = (int(pd.Timestamp(d, tz="UTC").timestamp()) for d in (start, end))
    for attempt in range(4):
        r = requests.get(
            f"https://query1.finance.yahoo.com/v8/finance/chart/{symbol}",
            params={"period1": p1, "period2": p2 + 86400, "interval": "1d"},
            headers=UA, timeout=60,
        )
        if r.status_code != 429:
            break
        time.sleep(5 * 2**attempt)
    r.raise_for_status()
    x = r.json()["chart"]["result"][0]
    idx = pd.to_datetime(x["timestamp"], unit="s", utc=True).tz_convert(x["meta"]["exchangeTimezoneName"])
    df = pd.DataFrame(
        {"close": x["indicators"]["quote"][0]["close"], "price": x["indicators"]["adjclose"][0]["adjclose"]},
        index=pd.DatetimeIndex(idx.date, name="date"),
    ).dropna()
    return df[~df.index.duplicated(keep="last")], x["meta"].get("longName")


def pageviews(article, start, end, cache="data/raw/pageviews"):
    """Daily views by people (no bots) of one English Wikipedia page, all devices.

    Several page titles can be given with "|" (a renamed page): their views are summed.
    Wikimedia limits requests per address, so the wait it asks for is respected and
    every answer is cached.
    """
    total = None
    for title in article.split("|"):
        path = Path(cache) / f"{title.replace('/', '_')}_{start}_{end}.csv"
        if not path.exists():
            a, b = (d.replace("-", "") for d in (start, end))
            url = (
                "https://wikimedia.org/api/rest_v1/metrics/pageviews/per-article/en.wikipedia/"
                f"all-access/user/{requests.utils.quote(title.replace(' ', '_'), safe='')}/daily/{a}/{b}"
            )
            for _ in range(15):
                r = requests.get(url, headers=WIKI_UA, timeout=60)
                if r.status_code != 429:
                    break
                time.sleep(int(r.headers.get("retry-after", 10)) + 1)
            r.raise_for_status()
            path.parent.mkdir(parents=True, exist_ok=True)
            s = {i["timestamp"][:8]: i["views"] for i in r.json()["items"]}
            pd.Series(s, name="attention").rename_axis("date").to_csv(path)
        s = pd.read_csv(path, index_col="date", parse_dates=["date"])["attention"].astype("float64")
        total = s if total is None else total.add(s, fill_value=0)
    return total


def _get(url, **params):
    r = requests.get(url, params=params, headers=WIKI_UA, timeout=90)
    r.raise_for_status()
    return r


def earnings(ciks, start):
    """Earnings announcements: SEC form 8-K filings with item 2.02, at US Eastern time."""
    seen = {}
    for cik in ciks:
        d = _get(f"https://data.sec.gov/submissions/CIK{cik:010d}.json").json()
        parts = [d["filings"]["recent"]]
        for f in d["filings"]["files"]:
            if f["filingTo"] >= start:
                parts.append(_get("https://data.sec.gov/submissions/" + f["name"]).json())
        for p in parts:
            for form, items, t in zip(p["form"], p["items"], p["acceptanceDateTime"]):
                if form == "8-K" and "2.02" in items.split(","):
                    t = pd.Timestamp(t).tz_convert("America/New_York")
                    if str(t.date()) >= start:
                        seen.setdefault(str(t.date()), t)  # one event per day
                        seen[str(t.date())] = min(seen[str(t.date())], t)
    out = []
    for day, t in sorted(seen.items()):
        when = "before market open" if t.hour * 60 + t.minute < 570 else "after market close" if t.hour >= 16 else "during trading"
        out.append((day, "Earnings", f"Results filed with the SEC at {t:%H:%M} New York time, {when}", "SEC EDGAR"))
    return out


def disasters(state, counties, start):
    """FEMA disaster declarations covering the given counties, on the declaration date."""
    rows, skip = [], 0
    while True:
        r = _get(
            "https://www.fema.gov/api/open/v2/DisasterDeclarationsSummaries",
            **{"$filter": f"state eq '{state}' and declarationDate ge '{start}T00:00:00.000Z'", "$top": 1000, "$skip": skip},
        ).json()["DisasterDeclarationsSummaries"]
        rows += r
        skip += 1000
        if len(r) < 1000:
            break
    out = {}
    for x in rows:
        area = x["designatedArea"].replace(" (County)", "").removesuffix(" County")
        if area in counties or area == "Statewide":
            out[x["disasterNumber"]] = (
                x["declarationDate"][:10], f"Disaster: {x['incidentType']}",
                f"{x['declarationTitle'].capitalize()} (FEMA {x['femaDeclarationString']}, began {x['incidentBeginDate'][:10]})", "FEMA",
            )
    return sorted(out.values())


def fear_greed():
    d = _get("https://api.alternative.me/fng/", limit=0).json()["data"]
    return pd.Series({pd.Timestamp(int(i["timestamp"]), unit="s").normalize(): float(i["value"]) for i in d}, name="fear_greed").sort_index()


def risk_indexes():
    """Daily Geopolitical Risk (GPR) and US Economic Policy Uncertainty (EPU) indexes."""
    g = pd.read_excel(io.BytesIO(_get("https://www.matteoiacoviello.com/gpr_files/data_gpr_daily_recent.xls").content))
    gpr = pd.Series(g["GPRD"].values, index=pd.to_datetime(g["DAY"].astype(int).astype(str)), name="gpr")
    e = pd.read_csv(io.BytesIO(_get("https://www.policyuncertainty.com/media/All_Daily_Policy_Data.csv").content))
    epu = pd.Series(e["daily_policy_index"].values, index=pd.to_datetime(e[["year", "month", "day"]]), name="epu")
    return pd.concat([gpr, epu], axis=1)


FRED = {  # metro unemployment (monthly), house prices, months in a house price period, release id
    "NYC": ("NEWY636URN", "NYXRSA", 1, 199), "LA": ("LOSA106URN", "LXXRSA", 1, 199),
    "SF": ("SANF806URN", "SFXRSA", 1, 199), "ATLANTA": ("ATLA013URN", "ATXRSA", 1, 199),
    "HOUSTON": ("HOUS448URN", "ATNHPIUS26420Q", 3, 171),  # no Case-Shiller index for Houston
}


def _fred(path, **params):
    # FRED does not answer unusual client names, so the library default is used.
    r = requests.get(path, params=params, timeout=60)
    r.raise_for_status()
    return r.text


def _releases(rid):
    text = _fred("https://alfred.stlouisfed.org/release/downloaddates", rid=rid, ff="txt")
    return pd.DatetimeIndex(sorted(set(re.findall(r"^\d{4}-\d\d-\d\d$", text, re.M))))


def _published(series, months, rid, min_lag):
    """Move each value from its period to the day it was published.

    The publication day is the first release at least min_lag days after the period ends.
    """
    s = pd.read_csv(io.StringIO(_fred("https://fred.stlouisfed.org/graph/fredgraph.csv", id=series)),
                    index_col=0, parse_dates=True).iloc[:, 0]
    s = pd.to_numeric(s, errors="coerce")
    rel, rows = _releases(rid), []
    change = s.pct_change(12 // months, fill_method=None) * 100
    for d in s.index[s.index >= "2016-01-01"]:
        end = d + pd.DateOffset(months=months) - pd.Timedelta(days=1)
        i = rel.searchsorted(end + pd.Timedelta(days=min_lag))
        if i < len(rel) and pd.notna(s[d]):
            rows.append((rel[i], end, s[d], change[d]))
    df = pd.DataFrame(rows, columns=["released", "period", "value", "yoy"])
    return df.drop_duplicates("released", keep="last").set_index("released")


def regional_macro(region):
    """Unemployment rate and yearly house price growth, on the days they became known."""
    un, hp, months, rid = FRED[region]
    u, h = _published(un, 1, 113, 25), _published(hp, months, rid, 50 if months == 1 else 45)
    ev = [(str(d.date()), "Unemployment data", f"Metro unemployment for {r.period:%B %Y}: {r.value:.1f}%", "FRED")
          for d, r in u.iterrows()]
    ev += [(str(d.date()), "House price data", f"House prices to {r.period:%B %Y}: {r.yoy:+.1f}% in a year", "FRED")
           for d, r in h.iterrows()]
    return u["value"].rename("unemployment_rate"), h["yoy"].rename("house_price_yoy"), ev


# County and forecast-zone names used by NOAA for each region.
NOAA = {
    "NYC": ("NEW YORK", r"BRONX|KINGS|QUEENS|RICHMOND|MANHATTAN|^NEW YORK$"),
    "LA": ("CALIFORNIA", "LOS ANGELES|SAN GABRIEL|SAN FERNANDO|SANTA CLARITA|SANTA MONICA|MALIBU"),
    "SF": ("CALIFORNIA", "SAN FRANCISCO|SAN MATEO|SANTA CLARA|ALAMEDA|CONTRA COSTA|EAST BAY"),
    "HOUSTON": ("TEXAS", r"HARRIS\b"),
    "ATLANTA": ("GEORGIA", "FULTON|DE ?KALB|COBB|GWINNETT|CLAYTON"),
}


def _dollars(x):
    m = re.fullmatch(r"([\d.]*)([KMB]?)", str(x))
    return float(m[1] or 0) * {"": 1, "K": 1e3, "M": 1e6, "B": 1e9}[m[2]] if m and m[0] else 0.0


def load_storms(start, cache="data/raw/noaa"):
    """NOAA Storm Events with at least $1m of property damage or one death, coastal surf excluded."""
    base = "https://www.ncei.noaa.gov/pub/data/swdi/stormevents/csvfiles/"
    files = {}
    for f in sorted(set(re.findall(r"StormEvents_details[^\"<>]*?_c\d+\.csv\.gz", _get(base).text))):
        year = int(re.search(r"_d(\d{4})_", f)[1])
        if year >= int(start[:4]):
            files[year] = f  # the latest edition of each year sorts last
    out = []
    for f in files.values():
        path = Path(cache) / f
        if not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(_get(base + f).content)
        d = pd.read_csv(path, usecols=["BEGIN_YEARMONTH", "BEGIN_DAY", "EVENT_TYPE", "STATE", "CZ_NAME",
                                       "DAMAGE_PROPERTY", "DEATHS_DIRECT", "DEATHS_INDIRECT"])
        d["damage"] = d["DAMAGE_PROPERTY"].map(_dollars)
        d["deaths"] = d["DEATHS_DIRECT"] + d["DEATHS_INDIRECT"]
        surf = d["EVENT_TYPE"].isin(["Rip Current", "Sneakerwave", "High Surf"])
        out.append(d[((d["damage"] >= 1e6) | (d["deaths"] >= 1)) & ~surf])
    d = pd.concat(out)
    d["date"] = pd.to_datetime(d["BEGIN_YEARMONTH"].astype(str) + d["BEGIN_DAY"].astype(str).str.zfill(2))
    return d


def storms(d, region, start):
    state, names = NOAA[region]
    d = d[(d["STATE"] == state) & d["CZ_NAME"].str.contains(names, na=False) & (d["date"] >= start)]
    g = d.groupby(["date", "EVENT_TYPE"])[["damage", "deaths"]].sum()
    return [(str(day.date()), f"Storm: {kind}", f"{kind}: damage ${r.damage / 1e6:.1f}m, deaths {int(r.deaths)}", "NOAA")
            for (day, kind), r in g.iterrows()]


def early_eth(start, end):
    """ETH price before Yahoo's history begins (Coin Metrics community data, CC BY-NC 4.0)."""
    text = _get("https://raw.githubusercontent.com/coinmetrics/data/master/csv/eth.csv").text
    s = pd.read_csv(io.StringIO(text), usecols=["time", "PriceUSD"], index_col="time", parse_dates=True)["PriceUSD"]
    return s.loc[start:end]
