"""Hand-collected event lists: (date, event, description, source).

The source is the page on which the date was confirmed. Fed dates are announcement days (US time).
"""

_OPEC = "opec.org press release"
OPEC = [
    ("2016-12-10", "OPEC+ cut", "Declaration of Cooperation: 11 non-OPEC producers join with a 558 kb/d cut on top of OPEC's 1.2 mb/d", "aitimeline.in"),
    ("2017-05-25", "OPEC+ extension", "Cuts extended by nine months to March 2018", _OPEC),
    ("2017-11-30", "OPEC+ extension", "Cuts extended to the end of 2018", "opec.org press release"),
    ("2018-06-22", "OPEC+ increase", "OPEC agrees to raise supply by about 1 mb/d (return to 100% conformity)", "opec.org press release"),
    ("2018-12-07", "OPEC+ cut", "New 1.2 mb/d cut from January 2019", _OPEC),
    ("2019-07-01", "OPEC+ extension", "Cuts extended to March 2020", "aljazeera.com"),
    ("2019-12-06", "OPEC+ cut", "Cuts deepened by 0.5 mb/d for Q1 2020", _OPEC),
    ("2020-03-06", "OPEC+ no deal", "Russia rejects deeper cuts, the agreement collapses", "aljazeera.com"),
    ("2020-04-12", "OPEC+ cut", "Record 9.7 mb/d cut from May 2020", _OPEC),
    ("2020-06-06", "OPEC+ extension", "9.7 mb/d cut extended through July 2020", "spglobal.com"),
    ("2020-12-03", "OPEC+ increase", "Output to rise by 0.5 mb/d in January 2021", "spglobal.com"),
    ("2021-01-05", "OPEC+ cut", "Saudi Arabia adds a voluntary 1 mb/d cut for February and March", _OPEC),
    ("2021-04-01", "OPEC+ increase", "Gradual increase agreed for May to July 2021", "argusmedia.com, cnbc.com"),
    ("2021-07-18", "OPEC+ increase", "Output to rise by 400 kb/d each month from August 2021", "argusmedia.com"),
    ("2021-09-01", "OPEC+ unchanged", "Plan kept: +400 kb/d in October", "spglobal.com"),
    ("2022-06-02", "OPEC+ increase", "Larger increase of 648 kb/d for July and August", "aljazeera.com, ogj.com"),
    ("2022-08-03", "OPEC+ increase", "Increase of only 100 kb/d for September", "qcintel.com"),
    ("2022-09-05", "OPEC+ cut", "Cut of 100 kb/d for October", _OPEC),
    ("2022-10-05", "OPEC+ cut", "Target cut of 2 mb/d from November 2022", "aitimeline.in"),
    ("2022-12-04", "OPEC+ unchanged", "2 mb/d cut kept", _OPEC),
    ("2023-04-02", "OPEC+ cut", "Surprise voluntary cuts of about 1.66 mb/d from May", "aitimeline.in"),
    ("2023-06-04", "OPEC+ cut", "Saudi Arabia adds a 1 mb/d cut from July", "aitimeline.in"),
    ("2023-11-30", "OPEC+ cut", "Voluntary cuts of about 2.2 mb/d for Q1 2024", "aitimeline.in"),
    ("2024-03-03", "OPEC+ extension", "Voluntary cuts extended to Q2 2024", "opec.org press release"),
    ("2024-06-02", "OPEC+ extension", "Voluntary cuts extended to September 2024, then phased out", "spglobal.com"),
    ("2024-09-05", "OPEC+ extension", "Output increase delayed to December", _OPEC),
    ("2024-11-03", "OPEC+ extension", "Output increase delayed by one month", _OPEC),
    ("2024-12-05", "OPEC+ extension", "Cuts extended, increase delayed to April 2025", "spglobal.com"),
    ("2025-04-03", "OPEC+ increase", "Faster increase of 411 kb/d for May", _OPEC),
    ("2025-05-03", "OPEC+ increase", "Increase of 411 kb/d for June", _OPEC),
    ("2025-05-31", "OPEC+ increase", "Increase of 411 kb/d for July", "spglobal.com"),
    ("2025-07-05", "OPEC+ increase", "Increase of 548 kb/d for August", _OPEC),
    ("2025-08-03", "OPEC+ increase", "Increase of 547 kb/d for September", _OPEC),
    ("2025-09-07", "OPEC+ increase", "Increase of 137 kb/d for October", "opec.org press release"),
    ("2025-10-05", "OPEC+ increase", "Increase of 137 kb/d for November", "opec.org press release"),
    ("2025-11-02", "OPEC+ increase", "Increase of 137 kb/d for December, then a pause in Q1 2026", _OPEC),
    ("2025-11-30", "OPEC+ unchanged", "Pause in Q1 2026 reaffirmed", _OPEC),
    ("2026-01-04", "OPEC+ unchanged", "Pause in Q1 2026 reaffirmed", "opec.org (meeting date only)"),
    ("2026-03-01", "OPEC+ increase", "Increase of 206 kb/d for April", _OPEC),
    ("2026-04-05", "OPEC+ increase", "Increase of 206 kb/d for May", _OPEC),
    ("2026-05-03", "OPEC+ increase", "Increase of 188 kb/d for June, first meeting without the UAE", "cnbc.com"),
    ("2026-06-07", "OPEC+ increase", "Increase of 188 kb/d for July", "worldoilmonitor.com"),
    ("2026-07-05", "OPEC+ increase", "Increase of 188 kb/d for August", "worldoil.com"),
    ("2026-08-02", "OPEC+ increase", "Increase of 188 kb/d for September, 2023 cuts fully unwound", "worldoilmonitor.com"),
    ("2026-09-06", "OPEC+ unchanged", "October output kept at the September level", "worldoilmonitor.com"),
    ("2026-10-04", "OPEC+ unchanged", "November output kept at the September level", "worldoilmonitor.com"),
    ("2026-11-01", "OPEC+ unchanged", "December output kept at the September level", "enerdata.net"),
    ("2026-11-29", "OPEC+ unchanged", "Decision on 2027 production levels deferred", "worldoilmonitor.com"),
]

# (date, change in basis points, target range after). Only meetings with a change.
_FED = """2016-12-14 25 0.50-0.75|2017-03-15 25 0.75-1.00|2017-06-14 25 1.00-1.25|2017-12-13 25 1.25-1.50
2018-03-21 25 1.50-1.75|2018-06-13 25 1.75-2.00|2018-09-26 25 2.00-2.25|2018-12-19 25 2.25-2.50
2019-07-31 -25 2.00-2.25|2019-09-18 -25 1.75-2.00|2019-10-30 -25 1.50-1.75
2020-03-03 -50 1.00-1.25|2020-03-15 -100 0.00-0.25
2022-03-16 25 0.25-0.50|2022-05-04 50 0.75-1.00|2022-06-15 75 1.50-1.75|2022-07-27 75 2.25-2.50
2022-09-21 75 3.00-3.25|2022-11-02 75 3.75-4.00|2022-12-14 50 4.25-4.50
2023-02-01 25 4.50-4.75|2023-03-22 25 4.75-5.00|2023-05-03 25 5.00-5.25|2023-07-26 25 5.25-5.50
2024-09-18 -50 4.75-5.00|2024-11-07 -25 4.50-4.75|2024-12-18 -25 4.25-4.50
2025-09-17 -25 4.00-4.25|2025-10-29 -25 3.75-4.00|2025-12-10 -25 3.50-3.75
2026-09-16 25 3.75-4.00|2026-12-09 25 4.00-4.25"""
FED = []
for _x in _FED.replace("\n", "|").split("|"):
    _d, _bp, _r = _x.split()
    FED.append((_d, "Fed hike" if int(_bp) > 0 else "Fed cut", f"{int(_bp):+d} bp, target range {_r}%", "wealthvieu.com, yxinsights.com"))

_ETH_ORG = "ethereum.org"
CRYPTO = [
    ("2017-09-04", "Regulation", "China bans initial coin offerings", "fortune.com, xinhuanet.com"),
    ("2017-12-17", "Market structure", "CME launches bitcoin futures", "fortune.com"),
    ("2018-01-26", "Hack", "Coincheck hacked, about $530m stolen", "npr.org, fortune.com"),
    ("2018-08-22", "Regulation", "SEC rejects nine bitcoin ETF applications", "bitcoinmagazine.com"),
    ("2019-05-07", "Hack", "Binance hacked, about 7,000 BTC stolen", "theblock.co"),
    ("2019-06-18", "Industry", "Facebook announces the Libra currency", "fortune.com"),
    ("2020-10-21", "Industry", "PayPal launches crypto buying and selling", "coinmarketcap.com"),
    ("2021-02-08", "Industry", "Tesla discloses a $1.5bn bitcoin purchase", "wikipedia.org"),
    ("2021-04-14", "Industry", "Coinbase lists on Nasdaq", "forklog.com"),
    ("2021-08-10", "Hack", "Poly Network exploit, about $600m", "finder.com, decrypt.co"),
    ("2021-09-24", "Regulation", "China declares all crypto transactions illegal", "coinmarketcap.com"),
    ("2022-03-29", "Hack", "Ronin Network theft of about $620m disclosed", "investing.com, finder.com"),
    ("2022-05-09", "Collapse", "TerraUSD loses its peg, Terra-Luna collapses", "coinmarketcap.com"),
    ("2022-06-12", "Collapse", "Celsius freezes withdrawals", "coinmarketcap.com"),
    ("2022-07-01", "Collapse", "Three Arrows Capital files for bankruptcy in New York", "coinmarketcap.com"),
    ("2022-11-08", "Collapse", "FTX stops withdrawals, Binance offers to buy it", "cryptonews.com"),
    ("2022-11-11", "Collapse", "FTX files for bankruptcy", "wikipedia.org"),
    ("2023-03-10", "Collapse", "Silicon Valley Bank fails, USDC loses its peg", "fortune.com, federalreserve.gov"),
    ("2023-06-05", "Regulation", "SEC sues Binance", "cryptonews.com"),
    ("2023-06-06", "Regulation", "SEC sues Coinbase", "cryptonews.com"),
    ("2023-11-21", "Regulation", "Binance pleads guilty and pays $4.3bn in the US", "justice.gov"),
    ("2024-07-18", "Hack", "WazirX hacked, about $235m stolen", "theblock.co"),
    ("2025-02-21", "Hack", "Bybit hacked, about $1.5bn in ETH stolen", "cryptoactu.com"),
    ("2025-07-18", "Regulation", "GENIUS Act on stablecoins signed", "galaxy.com"),
    ("2026-03-17", "Regulation", "SEC and CFTC joint interpretation on crypto assets", "finwire.io"),
    ("2026-04-01", "Hack", "Drift Protocol drained of about $280-295m", "finwire.io"),
    ("2026-04-18", "Hack", "KelpDAO bridge loses about $292m", "finwire.io"),
    ("2026-07-23", "Collapse", "BitMEX announces that it will shut down", "finwire.io"),
    ("2026-08-18", "Regulation", "SEC proposes Regulation Crypto Assets", "finwire.io"),
    ("2026-09-15", "Regulation", "CLARITY Act fails its Senate cloture vote", "finwire.io"),
    ("2026-09-24", "Hack", "Bitget hacked, about $352-388m stolen", "finwire.io"),
    ("2026-10-29", "Hack", "Binance hacked, about $6.3bn stolen", "finwire.io, news.bitcoin.com"),
    ("2026-12-05", "Shock", "Sell-off over reported advances against elliptic-curve cryptography", "finwire.io"),
]
BTC_ONLY = [
    ("2017-08-01", "Protocol", "Bitcoin Cash splits from Bitcoin", "wikipedia.org"),
    ("2020-05-11", "Protocol", "Third bitcoin halving", "cryptoactu.com"),
    ("2021-05-12", "Industry", "Tesla stops accepting bitcoin", "wikipedia.org"),
    ("2021-09-07", "Regulation", "El Salvador adopts bitcoin as legal tender", "coinmarketcap.com"),
    ("2021-10-15", "Regulation", "SEC allows the first US bitcoin futures ETF", "coinmarketcap.com"),
    ("2021-11-14", "Protocol", "Taproot upgrade", "forklog.com"),
    ("2023-08-29", "Regulation", "Court sides with Grayscale against the SEC on a bitcoin ETF", "protos.com"),
    ("2024-01-10", "Regulation", "SEC approves spot bitcoin ETFs", "cryptoactu.com"),
    ("2024-04-20", "Protocol", "Fourth bitcoin halving", "cryptoactu.com"),
    ("2025-03-06", "Regulation", "US strategic bitcoin reserve order signed", "cryptoactu.com"),
]
ETH_ONLY = [
    ("2017-10-16", "Protocol", "Byzantium upgrade", _ETH_ORG),
    ("2019-02-28", "Protocol", "Constantinople upgrade", _ETH_ORG),
    ("2019-12-08", "Protocol", "Istanbul upgrade", _ETH_ORG),
    ("2020-12-01", "Protocol", "Beacon Chain launch", _ETH_ORG),
    ("2021-04-15", "Protocol", "Berlin upgrade", _ETH_ORG),
    ("2021-08-05", "Protocol", "London upgrade", _ETH_ORG),
    ("2022-09-15", "Protocol", "The Merge: move to proof of stake", _ETH_ORG),
    ("2023-04-12", "Protocol", "Shapella upgrade", _ETH_ORG),
    ("2024-03-13", "Protocol", "Dencun upgrade", _ETH_ORG),
    ("2024-05-23", "Regulation", "SEC approves spot ether ETF rule changes", "fortune.com, theblock.co"),
    ("2024-07-23", "Regulation", "Spot ether ETFs start trading in the US", "bakermckenzie.com"),
    ("2025-05-07", "Protocol", "Pectra upgrade", _ETH_ORG),
    ("2025-12-03", "Protocol", "Fusaka upgrade", _ETH_ORG),
]

SP500 = {"CPT": [("2022-04-04", "Index inclusion", "Joins the S&P 500", "wikipedia.org, businesswire.com")]}
