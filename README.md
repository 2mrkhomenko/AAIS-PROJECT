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

1. **Collect** attention, sentiment and event data for each asset class, aligned with daily prices.
2. **Define "abnormal" activity**, e.g. a z-score of attention or news volume against a rolling baseline.
3. **Build signals** from abnormal activity, with direction set by sentiment or event type.
4. **Backtest** the signals per asset class and compare with simple benchmarks (buy-and-hold, plain momentum).
5. **Evaluate** with standard risk-adjusted metrics (Sharpe, Sortino, max drawdown, hit rate, turnover).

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
| 1 | **Model validator & research lead** | Sets the common framework and the validation standards. Reviews each asset-class model independently: data checks (look-ahead bias, survivorship bias, timezone alignment), methodology review, statistical significance (t-stats, multiple-testing / data-snooping corrections), robustness to windows and thresholds, out-of-sample tests, reproducibility. Writes the validation section of the final report | TBD |
| 2 | **Equities analyst** | S&P 500 data: prices, Wikipedia pageviews, GDELT company news, earnings dates and index changes | TBD |
| 3 | **REITs analyst** | Choice of regional REITs, region-level GDELT data, FEMA/NOAA disasters, regional macro releases, Fed decisions | TBD |
| 4 | **Commodities analyst** | Oil and gold prices, GDELT commodity news, GPR and EPU indices, OPEC+ decision calendar | TBD |
| 5 | **Crypto analyst** | BTC/ETH prices, Wikipedia pageviews, Fear & Greed Index, crypto event list (hacks, collapses, ETF/SEC decisions) | TBD |
| 6 | **Backtesting & data engineering** | Shared data pipeline (GDELT, Wikipedia API), common backtest engine and performance metrics, repo structure and code review | TBD |

Each asset-class analyst builds and backtests the strategy on their own data using the shared engine. The model validator challenges every result before it goes into the report, and the backtesting owner makes sure results are comparable across classes.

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
├── src/
│   ├── data/           # loaders: prices, GDELT, Wikipedia, events
│   ├── signals/        # abnormal attention, sentiment, event signals
│   └── backtest/       # backtest engine and metrics
├── reports/            # figures, tables, final report
└── README.md
```

## Setup

The project uses [uv](https://docs.astral.sh/uv/) to manage Python and packages, so everyone works with the same versions. A `requirements.txt` is also provided for those who prefer plain `pip` or Google Colab.

### Option A: uv (recommended)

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

### Option B: pip + venv

Windows (cmd):
```cmd
git clone https://github.com/2mrkhomenko/AAIS-PROJECT.git
cd AAIS-PROJECT
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS (Terminal):
```bash
git clone https://github.com/2mrkhomenko/AAIS-PROJECT.git
cd AAIS-PROJECT
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### Option C: Google Colab

```python
!git clone https://github.com/2mrkhomenko/AAIS-PROJECT.git
%cd AAIS-PROJECT
!pip install -r requirements.txt
```

> Whoever adds a package with `uv add` should also refresh `requirements.txt`:
> `uv export --format requirements-txt > requirements.txt`

## Data sources

- **Prices:** Yahoo Finance
- **GDELT:** news volume and tone
- **Wikipedia Pageviews API:** public attention
- **SEC EDGAR:** earnings filings
- **FEMA / NOAA:** natural disasters
- **FRED:** macro data, Fed rates
- **Geopolitical Risk Index (Caldara & Iacoviello)**
- **Economic Policy Uncertainty Index (Baker, Bloom & Davis)**
- **Crypto Fear & Greed Index (alternative.me)**
- **OPEC+:** official press releases
