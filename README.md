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

1. **Prepare the data.** The team lead collects about 10 years of prices, attention, sentiment and events for all four asset classes and hands them to the analysts in one common format (see [Shared data format](#shared-data-format)).
2. **Analyse the data.** Each analyst works on their own asset class: identifies abnormal activity and relevant events, and builds signals from them.
3. **Backtest.** The analysis is tested on historical data with chosen parameters and compared with simple benchmarks (buy-and-hold, plain momentum). This step produces the risk metrics (Sharpe, Sortino, max drawdown, hit rate, turnover). Every trade (each buy or sell) costs 5 basis points (0.05%) in all four asset classes, and results are reported net of costs.
4. **Validate and summarise.** The team lead validates the results (look-ahead and survivorship bias, statistical significance, robustness, out-of-sample tests) and brings them together.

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

Additional signals and models to combine with the information flow will be discussed later. Candidates include:
- Technical indicators: moving averages, RSI and other oscillators, Bollinger Bands
- Hype / diffusion models: SIR, Bass diffusion model

## Roadmap

The full design above is the ideal scope. Given data and time limits, we build it step by step:

- [ ] **Phase 1 (MVP):** abnormal public attention + recent momentum
- [ ] **Phase 2:** add news sentiment (GDELT) to set the signal direction
- [ ] **Phase 3:** add specific events (earnings, OPEC+, disasters, regulatory news)
- [ ] **Phase 4:** combine with technical indicators and/or hype models
- [ ] **Phase 5:** cross-asset comparison and final report

## Team roles

| # | Role | Responsibilities | Member |
|---|---|---|---|
| 1 | **Team lead, data & model validator** | Prepares the data for all four asset classes and hands it to the analysts. At the end, validates and summarises the results | Mark |
| 2 | **Equities analyst** | Analyses the data for S&P 500 stocks | Karyna |
| 3 | **REITs analyst** | Analyses the data for regional REITs | Julia |
| 4 | **Commodities analyst** | Analyses the data for oil and gold | Zukhra |
| 5 | **Crypto analyst** | Analyses the data for BTC and ETH | Sofia |
| 6 | **Backtesting** | Tests the analysts' work on historical data with chosen parameters and prepares the risk metrics | TBD |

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
- **SEC EDGAR:** earnings filings
- **FEMA / NOAA:** natural disasters
- **FRED:** macro data, Fed rates
- **Geopolitical Risk Index (Caldara & Iacoviello)**
- **Economic Policy Uncertainty Index (Baker, Bloom & Davis)**
- **Crypto Fear & Greed Index (alternative.me)**
- **OPEC+:** official press releases
