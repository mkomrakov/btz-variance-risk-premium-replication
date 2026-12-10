"""Download the source files and align the monthly series."""

from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from io import BytesIO
from pathlib import Path
from tempfile import NamedTemporaryFile
from urllib.request import Request, urlopen
from zipfile import ZipFile

import numpy as np
import pandas as pd

START = "1990-01"
END = "2007-12"
SAMPLE = pd.period_range(START, END, freq="M", name="month")
FRED_URL = "https://fred.stlouisfed.org/graph/fredgraph.csv"
SOURCES = {
    "feds200711.xls": (
        "https://www.federalreserve.gov/econresdata/researchdata/feds200711.xls"
    ),
    "sp500tr.json": (
        "https://raw.githubusercontent.com/vanexymx/sp500-historical-analysis/"
        "da8abbbf808f3740ecd135fd17b3f6fcc7636e8b/data/SP500TR_monthly.json"
    ),
    "sp500d.csv": (
        "https://raw.githubusercontent.com/lukestein-classes/fdap/"
        "1de676cedcd7ab55d9ca4ef19b065919a7ee5e87/data/sp500d.csv"
    ),
    "fred.csv": (
        f"{FRED_URL}?id=TB3MS,GS10,BAA,AAA&cosd=1988-01-01&coed=2008-12-01"
    ),
    "welch_goyal.xlsx": (
        "https://docs.google.com/spreadsheets/d/"
        "1qwpl2R_DNujpU5YUkk8lacP1tTeMb9iJ/export?format=xlsx"
    ),
    "cay.csv": (
        "https://drive.usercontent.google.com/download?"
        "id=1pQ68gzodTHH-oDBrCCw2Lw8eGoPkVbi3&export=download"
    ),
    "french.zip": (
        "https://mba.tuck.dartmouth.edu/pages/faculty/ken.french/ftp/"
        "F-F_Research_Data_Factors_CSV.zip"
    ),
}

PREDICTORS = (
    "vrp", "iv", "rv", "log_pe", "log_pd", "default_spread", "term_spread",
    "relative_rate", "cay",
)


def fetch_sources(directory: Path, refresh: bool = False) -> None:
    """Fetch missing inputs and replace each file only after its download succeeds."""
    directory.mkdir(parents=True, exist_ok=True)

    def fetch(item: tuple[str, str]) -> None:
        name, url = item
        target = directory / name
        if target.is_file() and not refresh:
            return
        request = Request(url, headers={"User-Agent": "Mozilla/5.0"})
        temporary = None
        try:
            with urlopen(request, timeout=60) as response:
                content = response.read()
            if not content or content.lstrip().startswith(b"<"):
                raise ValueError(f"Expected a data file from {url}")
            with NamedTemporaryFile(dir=directory, delete=False) as handle:
                temporary = Path(handle.name)
                handle.write(content)
            temporary.replace(target)
        except (OSError, ValueError) as error:
            raise ValueError(f"Could not download {name}: {error}") from error
        finally:
            if temporary is not None:
                temporary.unlink(missing_ok=True)

    with ThreadPoolExecutor(max_workers=5) as pool:
        for _ in pool.map(fetch, SOURCES.items()):
            pass


def source_hashes(directory: Path) -> dict[str, str]:
    return {
        name: sha256((directory / name).read_bytes()).hexdigest()
        for name in SOURCES
    }


def month_index(values: pd.Series, date_format: str | None = None) -> pd.PeriodIndex:
    dates = pd.to_datetime(values, format=date_format)
    return pd.PeriodIndex(dates, freq="M", name="month")


def load_variance(path: Path) -> pd.DataFrame:
    raw = pd.read_excel(path, sheet_name="volDataMonthly", engine="calamine")
    raw.columns = raw.columns.map(lambda title: str(title).strip())
    raw.index = month_index(raw["Date"])
    variance = raw[["ImpVar", "RelVar"]].rename(columns={"ImpVar": "iv", "RelVar": "rv"})
    variance = variance.apply(pd.to_numeric)
    variance["vrp"] = variance["iv"] - variance["rv"]
    if not np.allclose(variance["vrp"], raw["IV-RV"], rtol=0, atol=0.00015):
        raise ValueError("The published premium does not match the two variance columns.")
    return variance


def load_rates(directory: Path) -> pd.DataFrame:
    rates = pd.read_csv(directory / "fred.csv", na_values=".")
    rates.index = month_index(rates["observation_date"])
    rates["default_spread"] = rates["BAA"] - rates["AAA"]
    rates["term_spread"] = rates["GS10"] - rates["TB3MS"]

    with ZipFile(BytesIO((directory / "french.zip").read_bytes())) as archive:
        lines = archive.read(archive.namelist()[0]).decode("utf-8-sig").splitlines()
    monthly_rows = [line.split(",") for line in lines if line.split(",")[0].strip().isdigit()]
    french = pd.DataFrame(
        [row for row in monthly_rows if len(row[0].strip()) == 6],
        columns=["month_code", "market", "smb", "hml", "rf"],
    )
    french.index = month_index(french["month_code"].str.strip(), "%Y%m")
    short_rate = pd.to_numeric(french["rf"]) * 12
    rates["relative_rate"] = short_rate - short_rate.rolling(12).mean()
    return rates[["TB3MS", "default_spread", "term_spread", "relative_rate"]]


def load_valuation(path: Path) -> pd.DataFrame:
    values = pd.read_excel(
        path, sheet_name="Monthly", usecols=["yyyymm", "Index", "E12", "D12"], engine="calamine",
    )
    values.index = month_index(values["yyyymm"].astype(str), "%Y%m")
    return pd.DataFrame({
        "log_pe": np.log(values["Index"] / values["E12"]),
        "log_pd": np.log(values["Index"] / values["D12"]),
    })


def load_cay(path: Path) -> pd.Series:
    quarterly = pd.read_csv(path)
    year = quarterly["Date"].astype(int)
    quarter = ((quarterly["Date"] - year) * 4).round().astype(int) + 1
    dates = pd.PeriodIndex.from_fields(year=year, quarter=quarter, freq="Q")
    first_available_month = dates.asfreq("M", how="end") + 1
    cay = pd.Series(100 * quarterly["cay_fc"].to_numpy(), index=first_available_month)
    return cay.reindex(SAMPLE, method="ffill").rename("cay")


def load_returns(directory: Path) -> pd.DataFrame:
    prices = pd.read_csv(directory / "sp500d.csv", usecols=["caldt", "spindx"])
    prices = prices.sort_values("caldt")
    prices.index = month_index(prices["caldt"])
    daily_returns = 100 * np.log(prices["spindx"]).diff()
    monthly_closes = prices.groupby(level=0)["spindx"].last()
    daily_rv = daily_returns.pow(2).groupby(level=0).sum(min_count=1)

    total = pd.read_json(directory / "sp500tr.json", typ="series")
    total_closes = pd.Series(total["close"], index=pd.PeriodIndex(total["months"], freq="M"))
    return pd.DataFrame({
        "price_return": 1200 * np.log(monthly_closes).diff(),
        "total_return": 1200 * np.log(total_closes).diff(),
        "daily_rv": daily_rv,
    })


def validate_panel(panel: pd.DataFrame) -> pd.DataFrame:
    required = ["excess_return", *PREDICTORS]
    missing = set(required).difference(panel.columns)
    if missing:
        raise ValueError(f"Missing columns: {', '.join(sorted(missing))}")
    if not panel.index.is_unique or not panel.index.equals(SAMPLE):
        raise ValueError(f"Expected one row per month from {START} through {END}, in order.")
    incomplete = ~np.isfinite(panel[required].to_numpy(dtype=float)).all(axis=0)
    if incomplete.any():
        raise ValueError(f"Incomplete series: {', '.join(np.array(required)[incomplete])}")
    if (panel[["iv", "rv"]] < 0).any().any():
        raise ValueError("IV and RV must be nonnegative.")
    if not np.allclose(panel["vrp"], panel["iv"] - panel["rv"], rtol=0, atol=0.00015):
        raise ValueError("VRP must equal IV minus RV.")
    return panel


def build_panel(directory: Path, return_series: str) -> pd.DataFrame:
    rates = load_rates(directory)
    returns = load_returns(directory)
    returns["excess_return"] = returns[f"{return_series}_return"] - rates["TB3MS"]
    panel = pd.concat([
        returns[["excess_return", "daily_rv"]].reindex(SAMPLE),
        load_variance(directory / "feds200711.xls").reindex(SAMPLE),
        load_valuation(directory / "welch_goyal.xlsx").reindex(SAMPLE),
        rates.drop(columns="TB3MS").reindex(SAMPLE),
        load_cay(directory / "cay.csv"),
    ], axis=1)
    return validate_panel(panel)


def read_panel(path: Path) -> pd.DataFrame:
    panel = pd.read_csv(path)
    panel.index = pd.PeriodIndex(panel.pop("month"), freq="M", name="month")
    return validate_panel(panel)
