# Public Attention and News-Driven Investment Strategy Across Asset Classes

**Group 8 · Assets Allocation and Investment Strategies**

## Overview

This project tests whether **abnormal activity in the information environment** around an asset can help predict its price movements. We apply one strategy framework to four asset classes. The framework stays the same across classes, and only the data sources change to fit each market.

## Research hypothesis

> Abnormal information activity around an asset may help predict its price movements. The direction of the move may depend on news sentiment or on the nature of the event.

We split information activity into three components:

| Component | What it measures |
|---|---|
| **Public attention** | How much people are interested in an asset |
| **News sentiment** | How positive or negative the news about the asset is |
| **Specific events** | Scheduled announcements or sudden news shocks |

## Asset classes and data sources

### 1. Equities: individual S&P 500 stocks

| Component | Source |
|---|---|
| Public attention | Wikipedia pageviews of the company's page |
| News sentiment | GDELT tone of news articles mentioning the company |
| Specific events | Earnings announcements (SEC filings), index inclusions/exclusions. Other events (M&A, scandals) are detected automatically as abnormal spikes in GDELT news volume and tone |

### 2. Regional REITs

We focus on regional REITs because regional events are observable and likely to affect their prices.

| Component | Source |
|---|---|
| Public attention | GDELT news volume about the REIT's main region |
| News sentiment | GDELT tone of news about the region or the REIT itself |
| Specific events | Natural disasters in the region (FEMA, NOAA), regional macro releases (unemployment, housing data), Fed rate decisions (REITs are rate-sensitive) |

### 3. Commodities: oil and gold

| Component | Source |
|---|---|
| Public attention | GDELT news volume about oil and gold, Geopolitical Risk Index (GPR), Economic Policy Uncertainty Index (EPU) |
| News sentiment | GDELT tone of news about oil and gold markets |
| Specific events | OPEC+ decisions |

### 4. Cryptocurrencies: BTC and ETH

| Component | Source |
|---|---|
| Public attention | Wikipedia pageviews for Bitcoin and Ethereum |
| News sentiment | GDELT tone of crypto-related news, Crypto Fear & Greed Index (available since 2018) |
| Specific events | Exchange collapses, hacks, regulatory decisions (e.g. ETF approvals, SEC actions) |

The data sources are flexible and can be changed or extended as the work goes on.

## Methodology (planned)

Items marked *(proposed)* are not agreed yet and need the team's confirmation.

1. **Prepare the data** centrally for all four asset classes: about 10 years of daily prices, attention, sentiment and events in one common format (see [Shared data format](#shared-data-format)). Analysts receive ready-made tables and do not download data themselves.
2. **Classify events.** Each analyst assigns the events in their asset class to types.
3. **Define "abnormal" activity**, e.g. a z-score of attention or news volume against a rolling baseline. *(proposed)* Simple starting rule: attention is a spike when it is at least twice its 30-day average.
4. **Build signals** from abnormal activity, with direction set by sentiment or event type. *(proposed)* Sentiment sets the direction, and events act as a filter or a weight.
5. **Build risk metric tables** for each asset.
6. **Backtest** the signals per asset class and compare with simple benchmarks (buy-and-hold, plain momentum).
7. **Evaluate** with standard risk-adjusted metrics (Sharpe, Sortino, max drawdown, hit rate, turnover).

### Shared data format

One table per asset, with one row per date, delivered as an Excel file or a Python export:

| Column | Content |
|---|---|
| `date` | Trading date |
| `price` | Daily price |
| `attention` | Public attention (activity) measure |
| `sentiment` | News sentiment measure |
| `event` | Event on that date, if any |
| `event_description` | Short description of the event |

*(proposed)* Keep a separate attention column for each source (e.g. Wikipedia pageviews, Google Trends, news count), and use one shared list of event types across asset classes.

### Portfolio and testing rules (proposed)

- **Allocation:** start from an equal-weight portfolio, rebalance weekly, and tilt toward assets with positive signals.
- **Comparison:** return, maximum drawdown and Sharpe ratio against the equal-weight portfolio.
- **Out-of-sample test:** hold out the last one to two years and do not use them to choose rules or thresholds.
- **No look-ahead:** each decision uses only information available at that time.

Additional signals and models to combine with the information flow will be discussed later. Candidates include:
- Technical indicators: moving averages, RSI and other oscillators, Bollinger Bands
- Hype / diffusion models: SIR, Bass diffusion model

## Roadmap

The full design above is the ideal scope. Given data and time limits, we build it step by step:

- [ ] **Pilot (proposed):** run the whole scheme on one asset, Bitcoin with Wikipedia pageviews, then repeat it for the others
- [ ] **Phase 1 (MVP):** abnormal public attention + recent momentum
- [ ] **Phase 2:** add news sentiment (GDELT) to set the signal direction
- [ ] **Phase 3:** add specific events (earnings, OPEC+, disasters, regulatory news)
- [ ] **Phase 4:** combine with technical indicators and/or hype models
- [ ] **Phase 5:** cross-asset comparison and final report

## Team roles

| # | Role | Responsibilities | Member |
|---|---|---|---|
| 1 | **Model validator & research lead** | Sets the common framework, rules and timing, and the validation standards. Reviews each asset-class model independently: data checks (look-ahead bias, survivorship bias, timezone alignment), methodology review, statistical significance (t-stats, multiple-testing / data-snooping corrections), robustness to windows and thresholds, out-of-sample tests, reproducibility. Writes the validation section and assembles the final report *(timing and report assembly: proposed)* | TBD |
| 2 | **Equities analyst** | S&P 500 stocks: event classification (earnings, index changes, news shocks), signal, risk metric tables | TBD |
| 3 | **REITs analyst** | Choice of regional REITs, event classification (disasters, regional macro releases, Fed decisions), signal, risk metric tables | TBD |
| 4 | **Commodities analyst** | Oil and gold: event classification (OPEC+ decisions), signal, risk metric tables | TBD |
| 5 | **Crypto analyst** | BTC and ETH: event classification (hacks, collapses, ETF/SEC decisions), signal, risk metric tables | TBD |
| 6 | **Backtesting** | Common backtest engine and performance metrics, repo structure and code review | TBD |

**Data preparation** is a separate task, done once for all four asset classes: downloading prices, attention, sentiment and events, and handing the tables to the analysts in the shared format. It can be combined with one of the roles above.

Each asset-class analyst builds the signal and risk metric tables on the prepared data. The signals are then backtested with the shared engine. The model validator challenges every result before it goes into the report, and the backtesting owner makes sure results are comparable across classes.

## Repository structure (proposed)

```
├── data/
│   ├── raw/            # downloaded data (not committed if large)
│   └── processed/      # cleaned, aligned datasets
├── notebooks/
│   ├── equities/
│   ├── reits/
│   ├── commodities/
│   └── crypto/
├── src/aais_project/  # shared package: from aais_project.signals import ...
│   ├── data/           # loaders: prices, GDELT, Wikipedia, events
│   ├── signals/        # abnormal attention, sentiment, event signals
│   └── backtest/       # backtest engine and metrics
├── reports/            # figures, tables, final report
└── README.md
```

## Setup

The project uses [uv](https://docs.astral.sh/uv/) to manage Python and packages, so everyone works with the same versions.

**1. Install uv (once per computer)**

Windows (cmd or PowerShell):
```cmd
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

macOS (Terminal):
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
or, with Homebrew: `brew install uv`

Restart the terminal afterwards and check: `uv --version`

**2. Clone the repository and create the environment (same on both systems)**
```bash
git clone https://github.com/2mrkhomenko/AAIS-PROJECT.git
cd AAIS-PROJECT
uv sync
```
`uv sync` installs the right Python version and all packages into a local `.venv` folder.

**3. Run notebooks**
```bash
uv run jupyter notebook
```
In VS Code, open the project folder and select the `.venv` interpreter as the notebook kernel.

**Adding a package** (then commit `pyproject.toml` and `uv.lock`):
```bash
uv add <package-name>
```

## Data sources

- **Prices:** Yahoo Finance
- **GDELT:** news volume and tone
- **Wikipedia Pageviews API:** public attention (data starts in mid-2015)
- **Google Trends (proposed):** public attention
- **SEC EDGAR:** earnings filings
- **FEMA / NOAA:** natural disasters
- **FRED:** macro data, Fed rates
- **Geopolitical Risk Index (Caldara & Iacoviello)**
- **Economic Policy Uncertainty Index (Baker, Bloom & Davis)**
- **Crypto Fear & Greed Index (alternative.me)**
- **OPEC+:** official press releases
