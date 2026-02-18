"""
fetch_data.py

Download historical crypto market data (price, market cap, volume) from CoinGecko
and save it to data/ as CSV.

Example:
    python scripts/fetch_data.py --coin bitcoin --vs usd --days 365
"""

from __future__ import annotations

import argparse
import os
import time
from dataclasses import dataclass
from typing import Any, Dict, List, Optional

import pandas as pd
import requests


COINGECKO_API_BASE = "https://api.coingecko.com/api/v3"
DEFAULT_USER_AGENT = "crypto-risk-metrics-portfolio/1.0 (educational project)"


@dataclass(frozen=True)
class FetchConfig:
    coin: str
    vs: str
    days: str  # CoinGecko allows "max" or number as string
    interval: Optional[str]
    out_dir: str
    timeout_sec: int
    retries: int
    sleep_sec: float


class CoinGeckoClient:
    """
    Minimal client for interacting with the CoinGecko public API.
    
    Uses a persistent requests.Session with a custom User-Agent.
    Currently supports the `/coins/{id}/market_chart` endpoint.
    """
    def __init__(self, timeout_sec: int = 30, user_agent: str = DEFAULT_USER_AGENT) -> None:
        self.session = requests.Session()
        self.session.headers.update({"User-Agent": user_agent})
        self.timeout_sec = timeout_sec

    def market_chart(self, coin: str, vs: str, days: str, interval: Optional[str] = None) -> Dict[str, Any]:
        """
         Fetch historical market data for a given coin.
        
       Parameters
    ----------
    coin : str
        CoinGecko coin ID (e.g., "bitcoin", "ethereum").
    vs : str
        Quote currency (e.g., "usd").
    days : str
        Number of past days to retrieve (e.g., "365").
    interval : Optional[str]
        Data interval ("daily", "hourly"), if supported.

    Returns
    -------
    Dict[str, Any]
        Raw JSON response from the CoinGecko API.
        """
        url = f"{COINGECKO_API_BASE}/coins/{coin}/market_chart"
        params = {"vs_currency": vs, "days": days}
        if interval:
            params["interval"] = interval

        resp = self.session.get(url, params=params, timeout=self.timeout_sec)
        resp.raise_for_status()
        return resp.json()


def fetch_with_retries(client: CoinGeckoClient, cfg: FetchConfig) -> Dict[str, Any]:
    last_err: Optional[Exception] = None
    for attempt in range(1, cfg.retries + 1):
        try:
            return client.market_chart(cfg.coin, cfg.vs, cfg.days, cfg.interval)
        except requests.HTTPError as e:
            # Rate-limit / temporary issues: retry
            last_err = e
            status = getattr(e.response, "status_code", None)
            if status in (429, 500, 502, 503, 504):
                time.sleep(cfg.sleep_sec * attempt)
                continue
            raise
        except (requests.ConnectionError, requests.Timeout) as e:
            last_err = e
            time.sleep(cfg.sleep_sec * attempt)
            continue

    raise RuntimeError(f"Failed after {cfg.retries} retries. Last error: {last_err}") from last_err


def to_dataframe(payload: Dict[str, Any]) -> pd.DataFrame:
    """
    payload keys usually include: prices, market_caps, total_volumes
    Each list item: [timestamp_ms, value]
    """
    def _to_series(key: str, col_name: str) -> pd.DataFrame:
        items: List[List[float]] = payload.get(key, [])
        df = pd.DataFrame(items, columns=["timestamp_ms", col_name])
        return df

    prices = _to_series("prices", "price")
    mcap = _to_series("market_caps", "market_cap")
    vol = _to_series("total_volumes", "total_volume")

    df = prices.merge(mcap, on="timestamp_ms", how="outer").merge(vol, on="timestamp_ms", how="outer")
    df["timestamp"] = pd.to_datetime(df["timestamp_ms"], unit="ms", utc=True)
    df = df.drop(columns=["timestamp_ms"]).sort_values("timestamp").reset_index(drop=True)

    # Friendly column order
    df = df[["timestamp", "price", "market_cap", "total_volume"]]
    return df


def build_out_path(cfg: FetchConfig) -> str:
    safe_coin = cfg.coin.strip().lower()
    safe_vs = cfg.vs.strip().lower()
    safe_days = str(cfg.days).strip().lower()
    filename = f"{safe_coin}_{safe_vs}_{safe_days}.csv"
    return os.path.join(cfg.out_dir, filename)


def parse_args() -> FetchConfig:
    """
    Parse command-line arguments and return a FetchConfig object.

    Returns
    -------
    FetchConfig
        Configuration object containing CLI parameters for data download.
    """
    p = argparse.ArgumentParser(description="Fetch crypto historical market data from CoinGecko and save as CSV.")
    p.add_argument("--coin", required=True, help="CoinGecko coin id (e.g., bitcoin, ethereum).")
    p.add_argument("--vs", default="usd", help="Quote currency (default: usd).")
    p.add_argument("--days", default="365", help='Number of days (e.g., 30, 365) or "max". Default: 365')
    p.add_argument("--interval", default=None, help='Optional: "daily" for longer ranges, otherwise auto.')
    p.add_argument("--out-dir", default="data", help='Output directory (default: data).')
    p.add_argument("--timeout", type=int, default=30, help="HTTP timeout seconds (default: 30).")
    p.add_argument("--retries", type=int, default=5, help="Retries for temporary failures (default: 5).")
    p.add_argument("--sleep", type=float, default=1.0, help="Base sleep seconds between retries (default: 1.0).")

    a = p.parse_args()
    return FetchConfig(
        coin=a.coin,
        vs=a.vs,
        days=str(a.days),
        interval=a.interval,
        out_dir=a.out_dir,
        timeout_sec=a.timeout,
        retries=a.retries,
        sleep_sec=a.sleep,
    )


def main() -> None:
    """
    CLI entry point for downloading and saving historical crypto data.

    Workflow:
    1. Parse command-line arguments.
    2. Create output directory if needed.
    3. Fetch market data from CoinGecko (with retries).
    4. Convert raw JSON to a pandas DataFrame.
    5. Save the result as CSV to the specified output directory.
    6. Print summary information about the saved dataset.
    """
    cfg = parse_args()

    os.makedirs(cfg.out_dir, exist_ok=True)

    client = CoinGeckoClient(timeout_sec=cfg.timeout_sec)
    payload = fetch_with_retries(client, cfg)

    df = to_dataframe(payload)

    out_path = build_out_path(cfg)
    df.to_csv(out_path, index=False)

    print(f"Saved: {out_path}")
    print(f"Rows: {len(df)} | Columns: {list(df.columns)}")
    if len(df) > 0:
        print(f"Range: {df['timestamp'].iloc[0]} -> {df['timestamp'].iloc[-1]}")


if __name__ == "__main__":
    main()
