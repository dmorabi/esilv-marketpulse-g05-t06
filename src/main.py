from pathlib import Path
import csv
import json

from analytics import (
    align_series,
    calculate_period_return,
    calculate_base_100,
    index_by_date
    
)


DATA_DIR = Path("data/sample")

LOOKBACK_LABEL = "1 month"
INTERVAL_LABEL = "Daily"


def load_instruments():
    with open(DATA_DIR / "instruments.json", encoding="utf-8") as file:
        return json.load(file)


def load_prices():
    with open(DATA_DIR / "prices.csv", encoding="utf-8") as file:
        return list(csv.DictReader(file))


def filter_prices(prices, ticker):
    return [row for row in prices if row["ticker"] == ticker]


# TD02 - Get first and last closing prices.

def get_first_close(prices):
    return float(prices[0]["close"])


def get_last_close(prices):
    return float(prices[-1]["close"])


# TD02 - Display market summary.

def display_market_summary(asset, prices, show_currency=True):
    first_close = get_first_close(prices)
    last_close = get_last_close(prices)

    currency = (
        f" {asset['currency']}"
        if show_currency and "currency" in asset
        else ""
    )

    print(f"{asset['ticker']} - {asset['name']}")
    print(f"Observations : {len(prices)}")
    print(f"First close  : {first_close:.2f}{currency}")
    print(f"Last close   : {last_close:.2f}{currency}")


# Main function.

def main():
    instruments = load_instruments()
    prices = load_prices()

    instrument = instruments["instrument"]
    benchmark = instruments["benchmark"]

    # Filter prices by ticker.
    instrument_prices = filter_prices(prices, instrument["ticker"])
    benchmark_prices = filter_prices(prices, benchmark["ticker"])

    # Sort observations chronologically.
    instrument_prices.sort(key=lambda row: row["date"])
    benchmark_prices.sort(key=lambda row: row["date"])

    # TD07 - Align observations on common dates.
    aligned_instrument, aligned_benchmark = align_series(
        instrument_prices, benchmark_prices
    )

    if not aligned_instrument:
        raise ValueError(
            "No common dates between instrument and benchmark."
        )

    # TD07 - Calculate period returns.
    instrument_return = calculate_period_return(aligned_instrument)
    benchmark_return = calculate_period_return(aligned_benchmark)

    

    # TD07 - Normalize both series to Base 100.
    instrument_base100 = calculate_base_100(aligned_instrument)
    benchmark_base100 = calculate_base_100(aligned_benchmark)

    # Display MarketPulse.
    print("=== MarketPulse ===")
    print()

    print("Market configuration")
    print(f"Period   : {LOOKBACK_LABEL}")
    print(f"Interval : {INTERVAL_LABEL}")
    print()

    print("Instrument")
    display_market_summary(
        instrument, aligned_instrument, show_currency=True
    )
    print(f"Period return : {instrument_return:.2f}%")
    print()

    print("Benchmark")
    display_market_summary(
        benchmark, aligned_benchmark, show_currency=False
    )
    print(f"Period return : {benchmark_return:.2f}%")
    print()

    print("Performance comparison")
    """
    print(
        f"Relative performance : "
        f"{relative_performance:+.2f} percentage points"
    )
    """
    
    print()

    print("Base 100")
    print(
        f"{instrument['ticker']} : "
        f"{instrument_base100[-1]['value']:.2f}"
    )
    print(
        f"{benchmark['ticker']} : "
        f"{benchmark_base100[-1]['value']:.2f}"
    )


if __name__ == "__main__":
    main()
