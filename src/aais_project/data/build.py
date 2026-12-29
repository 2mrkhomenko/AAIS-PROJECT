"""Build one Excel file per asset class, one sheet per asset.

Usage: python -m aais_project.data.build GKG_JSON_DIR BINANCE_DIR OUT_DIR
"""

import json
import sys
from pathlib import Path

import pandas as pd
from openpyxl.styles import Alignment

from . import events as ev
from .web import (
    disasters, early_eth, earnings, fear_greed, load_storms, pageviews, regional_macro, risk_indexes, storms, yahoo,
)

START, END = "2016-12-29", "2026-12-28"
COLS = ["price", "attention", "sentiment", "event", "event_description"]

# Large S&P 500 companies from different sectors, all already in the index at the end of 2016.
STOCKS = {
    "AAPL": "Apple Inc.", "MSFT": "Microsoft", "AMZN": "Amazon (company)|Amazon.com", "JPM": "JPMorgan Chase",
    "JNJ": "Johnson & Johnson", "XOM": "ExxonMobil", "WMT": "Walmart", "BA": "Boeing",
    "GE": "General Electric|GE Aerospace", "DIS": "The Walt Disney Company",
}
# SEC company numbers. Disney (2019) and ExxonMobil (2026) changed theirs after reorganising.
CIKS = {
    "AAPL": [320193], "MSFT": [789019], "AMZN": [1018724], "JPM": [19617], "JNJ": [200406],
    "XOM": [34088, 2115436], "WMT": [104169], "BA": [12927], "GE": [40545], "DIS": [1001039, 1744489],
}
# One REIT per region, chosen by where its buildings are.
REITS = {"SLG": "NYC", "DEI": "LA", "ESS": "SF", "CPT": "HOUSTON", "CUZ": "ATLANTA"}

COUNTIES = {
    "NYC": ("NY", ["New York", "Kings", "Queens", "Bronx", "Richmond"]),
    "LA": ("CA", ["Los Angeles"]),
    "SF": ("CA", ["San Francisco", "San Mateo", "Santa Clara", "Alameda", "Contra Costa"]),
    "HOUSTON": ("TX", ["Harris"]),
    "ATLANTA": ("GA", ["Fulton", "DeKalb", "Cobb", "Gwinnett", "Clayton"]),
}


def load_gkg(folder):
    """Per key: articles, share of all articles (per 10,000) and mean tone, by calendar day."""
    rows = {}
    for p in sorted(Path(folder).glob("*.json")):
        d = json.loads(p.read_text())
        if d.get("missing") or not d["total"][1]:
            continue
        r = rows[pd.Timestamp(d["date"])] = {"total": d["total"][1]}
        for k, (_, n, t) in d["agg"].items():
            r[k, "n"], r[k, "tone"] = n, t / n if n else None
    g = pd.DataFrame.from_dict(rows, orient="index").sort_index()
    return g.reindex(pd.date_range(START, END))


def news(g, key):
    # On a day GDELT covers, no matching article means zero; on a missing day it stays empty.
    n = g[key, "n"].where(g[key, "n"].notna() | g["total"].isna(), 0)
    return pd.DataFrame({"articles": n, "share": n / g["total"] * 1e4, "tone": g[key, "tone"]})


def add_events(df, items):
    """Put each event on its date, or on the next available date if the market was closed."""
    df["event"], df["event_description"], df["event_source"] = None, None, None
    for date, name, text, source in sorted(items):
        d = pd.Timestamp(date)
        if d < df.index[0] or d > df.index[-1]:
            continue
        i = df.index[df.index.searchsorted(d)]
        if i != d:
            text += f" (happened on {date})"
        old = df.at[i, "event"]
        df.at[i, "event"] = f"{old}; {name}" if old else name
        df.at[i, "event_description"] = f"{df.at[i, 'event_description']}; {text}" if old else text
        df.at[i, "event_source"] = f"{df.at[i, 'event_source']}; {source}" if old else source
    return df


def finish(df, items):
    df = add_events(df.loc[START:END].copy(), items)
    df.index.name = "date"
    return df[COLS + [c for c in df.columns if c not in COLS]]


def equity(ticker, article, g):
    px, name = yahoo(ticker, START, END)
    d = px.join(pageviews(article, START, END))
    n = news(g, ticker).reindex(d.index)
    d["sentiment"], d["news_articles"] = n["tone"], n["articles"]
    return finish(d, earnings(CIKS[ticker], START)), name


def reit(ticker, region, g, noaa):
    px, name = yahoo(ticker, START, END)
    r, own = news(g, region).reindex(px.index), news(g, ticker).reindex(px.index)
    d = px.assign(attention=r["share"], sentiment=r["tone"], region_articles=r["articles"],
                  reit_articles=own["articles"], reit_tone=own["tone"])
    unemployment, houses, macro = regional_macro(region)
    d["unemployment_rate"] = unemployment.reindex(d.index, method="ffill")
    d["house_price_yoy"] = houses.reindex(d.index, method="ffill")
    items = ev.FED + disasters(*COUNTIES[region], START) + storms(noaa, region, START) + macro
    return finish(d, items + ev.SP500.get(ticker, [])), name


def commodity(key, symbol, items, g, risk):
    px, name = yahoo(symbol, START, END)
    n = news(g, key).reindex(px.index)
    d = px[["price"]].assign(attention=n["share"], sentiment=n["tone"], news_articles=n["articles"])
    d = d.join(risk)
    return finish(d, items), name


def crypto(key, symbol, article, items, g, binance, fng):
    px, name = yahoo(symbol, START, END)
    d = px[["price"]]
    if str(d.index[0].date()) > START:  # Yahoo starts later for ETH
        first = early_eth(START, d.index[0] - pd.Timedelta(days=1)).to_frame("price")
        d = pd.concat([first.assign(price_source="Coin Metrics"), d.assign(price_source="Yahoo Finance")])
    d = d.join(pageviews(article, START, END))
    n, own = news(g, "CRYPTO").reindex(d.index), news(g, key).reindex(d.index)
    d["sentiment"], d["crypto_articles"] = n["tone"], n["articles"]
    d["own_articles"], d["own_tone"] = own["articles"], own["tone"]
    d["fear_greed"] = fng.reindex(d.index)
    b = pd.read_csv(Path(binance) / f"{key}USDT.csv", index_col="date", parse_dates=True)["close"]
    d["binance_close"] = b.reindex(d.index)
    return finish(d, ev.CRYPTO + items), name


NOTES = [
    ("date", "Trading date. Stocks, REITs, oil and gold: US trading days. Crypto: every calendar day."),
    ("price", "Yahoo Finance daily close in US dollars. For stocks and REITs it is adjusted for splits and dividends (the plain close is in 'close'). Oil is the WTI future CL=F, gold is GC=F."),
    ("attention", "Stocks and crypto: daily views of the English Wikipedia page, without bots. REITs: GDELT articles about the region per 10,000 articles. Oil and gold: GDELT articles on the topic per 10,000 articles."),
    ("sentiment", "Average GDELT tone, weighted by number of articles; below zero is negative. Stocks: company news. REITs: news about the region. Crypto: all crypto news. Empty when there were no articles or GDELT has no file."),
    ("event", "Event type. If the market was closed, the event is on the next trading day and the original date is in the description."),
    ("event_source", "Where the event date comes from."),
    ("unemployment_rate, house_price_yoy", "REITs only, from FRED. Metro unemployment (not seasonally adjusted, %) and yearly house price growth (%): S&P Case-Shiller, or the quarterly FHFA index for Houston. Each value starts on its release day, matched from the release calendar. Values are the current revised ones, so they can differ slightly from what was first published."),
    ("Storm events", "NOAA storms with at least $1m property damage or one death in the region. Damage and death totals were published later, so do not use them as a signal on the event day. The latest NOAA months are not published yet."),
    ("S&P 500 changes", "None of the 10 stocks joined or left the index in the period. CPT joined on 2022-04-04. SLG is not in the index now; its removal date was not found."),
    ("price_source", "ETH only: Coin Metrics until 8 November 2017 (licence CC BY-NC 4.0), then Yahoo Finance."),
    ("region_articles, news_articles, ...", "Raw number of articles. GDELT collects fewer articles over time, so compare shares, not raw counts, across years."),
    ("reit_articles, reit_tone", "News that names the REIT itself. Very few articles, so the tone is often empty."),
    ("gpr, epu", "Geopolitical Risk Index (Caldara and Iacoviello) and US Economic Policy Uncertainty Index (Baker, Bloom and Davis). Recent values can be revised."),
    ("fear_greed", "Crypto Fear and Greed Index, from February 2018."),
    ("binance_close", "Second price source for checking, from August 2017."),
    ("Look-ahead", "Attention and sentiment for a day are known only after that day ends, so trade on them from the next day. Earnings 'after market close' also affect the next day."),
    ("Missing GDELT days", "GDELT recorded nothing from 2025-06-15 to 2025-07-01, so these cells are empty. 2022-11-10, 2023-03-23 and 2025-06-14 were rebuilt from its 15-minute files, which cover only part of the day (88, 37 and 72 of 96), so raw article counts are too low on those days."),
    ("New York", "GDELT records most New York City news as New York State, so the SLG region covers the state."),
    ("Selection", "Stocks: 10 large companies from different sectors that were in the S&P 500 at the end of 2016. REITs: SLG New York, DEI Los Angeles, ESS San Francisco Bay Area, CPT Houston, CUZ Atlanta. Only companies still listed today are included, so there is some survivorship bias."),
]


def write(path, sheets):
    with pd.ExcelWriter(path, engine="openpyxl", date_format="YYYY-MM-DD", datetime_format="YYYY-MM-DD") as w:
        for name, df in sheets.items():
            df.reset_index().to_excel(w, sheet_name=name, index=False)
            ws = w.sheets[name]
            ws.freeze_panes = "B2"
            ws.auto_filter.ref = ws.dimensions
            for col in ws.columns:
                ws.column_dimensions[col[0].column_letter].width = 60 if col[0].value == "event_description" else 16
        pd.DataFrame(NOTES, columns=["column", "meaning"]).to_excel(w, sheet_name="Notes", index=False)
        ws = w.sheets["Notes"]
        ws.column_dimensions["A"].width, ws.column_dimensions["B"].width = 36, 120
        for (cell,) in ws.iter_rows(min_row=2, min_col=2, max_col=2):
            cell.alignment = Alignment(wrap_text=True, vertical="top")


def main(gkg, binance, out):
    out = Path(out)
    out.mkdir(parents=True, exist_ok=True)
    g = load_gkg(gkg)
    noaa = load_storms(START)
    risk, fng = risk_indexes(), fear_greed()
    books = {
        "equities": {t: equity(t, a, g) for t, a in STOCKS.items()},
        "reits": {t: reit(t, r, g, noaa) for t, r in REITS.items()},
        "commodities": {
            "OIL": commodity("OIL", "CL=F", ev.OPEC, g, risk),
            "GOLD": commodity("GOLD", "GC=F", ev.FED, g, risk),
        },
        "crypto": {
            "BTC": crypto("BTC", "BTC-USD", "Bitcoin", ev.BTC_ONLY, g, binance, fng),
            "ETH": crypto("ETH", "ETH-USD", "Ethereum", ev.ETH_ONLY, g, binance, fng),
        },
    }
    for book, assets in books.items():
        write(out / f"{book}.xlsx", {k: v[0] for k, v in assets.items()})
        for k, (d, name) in assets.items():
            gaps = d[COLS[:3]].isna().sum().to_dict()
            print(book, k, name, d.index[0].date(), d.index[-1].date(), len(d), gaps, "events", d["event"].notna().sum())


if __name__ == "__main__":
    main(*sys.argv[1:4])
