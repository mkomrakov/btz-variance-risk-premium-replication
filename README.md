# Variance Risk Premia and Stock Returns

This project replicates the stock return regressions in Bollerslev, Tauchen, and Zhou's 2009 paper, *Expected Stock Returns and Variance Risk Premia*. It uses public data from January 1990 through December 2007. It estimates Tables 1–6, plots the variance series and forecast results, and runs two checks from Section 3.2. [Published paper](https://doi.org/10.1093/rfs/hhp008) · [Author's copy](https://public.econ.duke.edu/~boller/Published_Papers/rfs_09.pdf)

## Research notebook

The main result is the notebook [`notebooks/btz_vrp_research.ipynb`](notebooks/btz_vrp_research.ipynb), written in Russian. It walks through the whole study in one place: the equilibrium model and Figure 1, data download and cleaning, Figure 2 and Table 1, the Hodrick (1992) regressions for Tables 2–6 and Figure 3, and the three checks in Section 3.2. Every table is shown next to the published numbers, and the notebook ends with a summary of what matches and what doesn't.

```sh
uv sync --locked
uv run --locked jupyter lab notebooks/btz_vrp_research.ipynb
# or run it top to bottom without opening it
uv run --locked jupyter nbconvert --to notebook --execute --inplace notebooks/btz_vrp_research.ipynb
```

The notebook doesn't import `btz`. It caches its inputs in `data/raw/` and downloads any that are missing. It doesn't use FRED: Treasury and corporate bond rates come from the Welch–Goyal workbook and the Federal Reserve H.15 release, and VXO comes from the CBOE archive. If a site blocks the download, run the notebook through a proxy, for example `proxychains4 uv run jupyter nbconvert ...`.

## Run the replication

Install Python 3.11 or later and [Task](https://taskfile.dev/docs/installation).

### With uv

Install [uv](https://docs.astral.sh/uv/getting-started/installation/). Run `uv sync --locked` to install the versions recorded in `uv.lock`.

```sh
uv sync --locked
uv run --locked task run
uv run --locked task train
uv run --locked task test
```

### With pip

Create a virtual environment and install the dependencies from `requirements.txt`.

```sh
python3 -m venv .venv
source .venv/bin/activate
task setup
task run
```

The first run downloads the source files to `data/raw/`. By default, the project writes CSV, JSON, and Markdown results and PNG figures to `output/`.

```sh
task run FORMAT=csv
task run FORMAT=json
task run FORMAT=markdown
task run RETURNS=price OUTPUT_DIR=output/price
task test
```

`RETURNS=total` includes reinvested dividends and is the default. `RETURNS=price` uses the index level. Use `DATA_DIR` to change the input directory and `PYTHON` to select a Python executable.

You can also run the project directly with Python.

```sh
python -m pip install -r requirements.txt
python -m btz fetch
python -m btz run --format all --figures
python -m unittest discover -s tests -v
```

## Train the three-month model

Run `task train` to fit the regression, check its forecasts on later returns, and save the model to `output/model.json`.

```sh
task train
task train TRAIN_THROUGH=2002-12
python -m btz predict --model results/model.json --vrp 20
```

The default evaluation fits the model on returns through December 2003. It tests the forecasts on 46 overlapping three-month windows from January 2004 through December 2007. Each window falls on one side of the cutoff. The benchmark forecast is the mean of the annualized three-month excess returns in the training data.

The model had a root mean squared error (RMSE) of 14.85 annualized percentage points. The benchmark had an RMSE of 13.46, which gives the model an out-of-sample R² of −21.71%. The JSON file records the test results and saves a separate fit on all 213 complete windows. The prediction command uses that full-sample fit and takes VRP in monthly percent squared. [Trained model and evaluation](results/model.json)

## Results

The two variance series and their difference match Table 1 to the published precision for the mean, standard deviation, skewness, kurtosis, and first-order autocorrelation.

| Three-month result | Replication | Published |
| --- | ---: | ---: |
| VRP coefficient | 0.475 | 0.47 |
| Hodrick t-statistic | 2.569 | 2.86 |
| Adjusted R² | 6.90% | 6.82% |

The price index gives an adjusted R² of 7.04%. With VRP and log P/E together, the baseline gives 21.64% for the quarterly regression. The paper reports 16.76%. The exact historical return and control series were unavailable. [Full baseline results](results/report.md) · [Variance figure](results/figure_2_variance.png) · [Forecast horizon figure](results/figure_3_predictability.png)

## Data

| Inputs | Sources and treatment |
| --- | --- |
| `iv`, `rv`, `vrp` | The [Federal Reserve workbook](https://www.federalreserve.gov/econresdata/researchdata/feds200711.xls), sheet `volDataMonthly`. The implied measure is the squared month-end VIX in monthly units. The realized measure uses five-minute S&P 500 returns and overnight changes. The premium is `iv - rv`. |
| S&P 500 returns | End-of-month closes from the [S&P 500 Total Return series](https://github.com/vanexymx/sp500-historical-analysis/blob/da8abbbf808f3740ecd135fd17b3f6fcc7636e8b/data/SP500TR_monthly.json) or [CRSP daily S&P 500 closes](https://lukestein-classes.github.io/fdap/data/). The dependent variable is 1,200 times the monthly log return less the annualized [three-month T-bill rate](https://fred.stlouisfed.org/series/TB3MS). |
| Valuation | The `Index`, `E12`, and `D12` fields from the monthly [Welch–Goyal workbook](https://sites.google.com/view/agoyal145) provide log price-to-earnings and log price-to-dividends. |
| Rates and spreads | FRED provides [GS10](https://fred.stlouisfed.org/series/GS10), [TB3MS](https://fred.stlouisfed.org/series/TB3MS), [BAA](https://fred.stlouisfed.org/series/BAA), and [AAA](https://fred.stlouisfed.org/series/AAA). The [Kenneth French one-month bill return](https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/data_library/f-f_factors.html) approximates the one-month rate. The relative rate is the annualized rate less its trailing 12-month mean. |
| Consumption–wealth ratio | `cay_fc` from the [2013Q3 archive on Martin Lettau's site](https://sites.google.com/view/martinlettau/data). The project uses each quarterly value from the first month after quarter-end. This timing approximates when the values became available. |

The download cache stays outside Git. Each run records the SHA-256 hashes of its input files in `provenance.json`.

## Method

At each month-end, OLS relates the average annualized excess return over months `t+1` through `t+h` to the predictors available at month `t`. Each return window ends by December 2007. The code uses the Hodrick covariance estimate with demeaned one-month returns and backward averages of the regressors to account for overlapping windows. It scales log P/E, log P/D, and the default spread by 12 in Tables 3–6, following the paper. [Ang and Bekaert on Hodrick standard errors](https://business.columbia.edu/sites/default/files-efs/imce-uploads/gbekaert/papers/stockreturn.pdf#page=9)

The robustness checks use daily close-to-close realized variance and the difference between implied and realized standard deviations. The project covers the empirical regressions. Rebuilding the five-minute series or running the original daily HAR-RV forecast needs intraday observations. [Portara/CQG SPC5](https://portaracqg.com/indicies/int/spc5) covers the sample for an independent rebuild.

If you have the original regression panel or another set of inputs, pass a monthly CSV to the same estimator.

```sh
python -m btz run --panel my-panel.csv --format all --figures
```

The CSV must have 216 rows sorted by `month` (`YYYY-MM`). Required columns are `month`, `excess_return`, `iv`, `rv`, `vrp`, `log_pe`, `log_pd`, `default_spread`, `term_spread`, `relative_rate`, and `cay`. Use annualized percentage units for returns and rates, monthly percent squared for variance, and the unscaled control values reported in Table 1. Add `daily_rv` to run the daily variance check.
