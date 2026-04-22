#!/usr/bin/env python3
"""
FX Rates Fetcher
Fetches exchange rates from Frankfurter API and calculates daily changes.
"""

import csv
import logging
import time
from datetime import date, timedelta
from typing import Optional

import requests

# Configuration
API_URL = "https://api.frankfurter.dev/v2/rate"
CURRENCIES = ["INR", "AED", "EUR", "GBP", "BRL", "MXN"]
BASE_CURRENCY = "USD"
SIGNIFICANT_CHANGE_THRESHOLD = 0.5  # percentage
LOG_FILE = "output/fx_log.log"
OUTPUT_FILE = "output/fx_rates.csv"
MAX_RETRIES = 3
RETRY_DELAY = 2  # seconds


def setup_logging() -> logging.Logger:
    """Configure logging to file and console."""
    logger = logging.getLogger("fx_fetcher")
    logger.setLevel(logging.INFO)

    if logger.handlers:
        return logger

    formatter = logging.Formatter(
        "%(asctime)s - %(levelname)s - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    file_handler = logging.FileHandler(LOG_FILE)
    file_handler.setLevel(logging.INFO)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger


def fetch_single_rate(base: str, quote: str, target_date: date, logger: logging.Logger) -> Optional[float]:
    """
    Fetch a single exchange rate for a currency pair on a specific date.

    Args:
        base: Base currency code
        quote: Quote currency code
        target_date: The date to fetch rate for
        logger: Logger instance

    Returns:
        Exchange rate as float, or None if failed
    """
    date_str = target_date.strftime("%Y-%m-%d")
    url = f"{API_URL}/{base}/{quote}/{date_str}"

    for attempt in range(MAX_RETRIES):
        try:
            response = requests.get(url, timeout=10)
            if response.status_code == 404:
                logger.debug(f"Rate not found for {base}/{quote} on {date_str}")
                return None
            response.raise_for_status()
            data = response.json()
            rate = data.get("rate")
            logger.debug(f"Fetched {base}/{quote}: {rate}")
            return rate

        except requests.exceptions.RequestException as e:
            logger.warning(f"Attempt {attempt + 1}/{MAX_RETRIES} failed for {base}/{quote}: {e}")
            if attempt < MAX_RETRIES - 1:
                time.sleep(RETRY_DELAY * (attempt + 1))

    logger.error(f"All retries failed for {base}/{quote}")
    return None


def fetch_rates_for_date(target_date: date, logger: logging.Logger) -> dict:
    """
    Fetch all exchange rates for target currencies on a specific date.

    Args:
        target_date: The date to fetch rates for
        logger: Logger instance

    Returns:
        Dictionary of currency rates
    """
    rates = {}

    for currency in CURRENCIES:
        if currency == BASE_CURRENCY:
            rates[currency] = 1.0
            continue

        rate = fetch_single_rate(BASE_CURRENCY, currency, target_date, logger)
        if rate is not None:
            rates[currency] = rate
        else:
            logger.warning(f"Skipping {currency} - no rate available")

    logger.info(f"Fetched rates for {target_date}: {list(rates.keys())}")
    return rates


def get_previous_weekday(target_date: date) -> date:
    """Get the most recent weekday (Mon-Fri) before target_date."""
    prev_date = target_date - timedelta(days=1)
    while prev_date.weekday() >= 5:  # Saturday=5, Sunday=6
        prev_date -= timedelta(days=1)
    return prev_date


def calculate_changes(
    today_rates: dict,
    yesterday_rates: dict,
    logger: logging.Logger
) -> list[dict]:
    """
    Calculate percentage change between today and yesterday rates.

    Args:
        today_rates: Today's exchange rates
        yesterday_rates: Yesterday's exchange rates
        logger: Logger instance

    Returns:
        List of dictionaries with currency, rates, and change data
    """
    results = []

    for currency in CURRENCIES:
        today_rate = today_rates.get(currency)
        yesterday_rate = yesterday_rates.get(currency)

        if today_rate is None or yesterday_rate is None:
            logger.warning(f"Missing rate data for {currency}")
            continue

        percent_change = ((today_rate - yesterday_rate) / yesterday_rate) * 100
        significant = abs(percent_change) > SIGNIFICANT_CHANGE_THRESHOLD

        results.append({
            "currency": currency,
            "today_rate": round(today_rate, 4),
            "yesterday_rate": round(yesterday_rate, 4),
            "percent_change": round(percent_change, 4),
            "significant_flag": "TRUE" if significant else "FALSE"
        })

    return results


def write_csv(data: list[dict], output_path: str, logger: logging.Logger) -> None:
    """Write data to CSV file."""
    fieldnames = ["currency", "today_rate", "yesterday_rate", "percent_change", "significant_flag"]

    with open(output_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(data)

    logger.info(f"CSV saved to {output_path}")


def main() -> None:
    """Main execution function."""
    logger = setup_logging()
    logger.info("=" * 50)
    logger.info("FX Rates Fetcher started")
    logger.info(f"Base currency: {BASE_CURRENCY}")
    logger.info(f"Target currencies: {CURRENCIES}")

    today = date.today()

    if today.weekday() >= 5:
        logger.info(f"Today is weekend, using previous weekday")
        today = get_previous_weekday(today)

    yesterday = get_previous_weekday(today)

    logger.info(f"Fetching rates for {today} and {yesterday}")

    today_rates = fetch_rates_for_date(today, logger)
    if not today_rates:
        logger.error("Failed to fetch today's rates")
        return

    yesterday_rates = fetch_rates_for_date(yesterday, logger)
    if not yesterday_rates:
        logger.error("Failed to fetch yesterday's rates")
        return

    results = calculate_changes(today_rates, yesterday_rates, logger)

    if not results:
        logger.error("No rate data to write")
        return

    write_csv(results, OUTPUT_FILE, logger)

    logger.info("Results:")
    for row in results:
        logger.info(f"  {row['currency']}: {row['percent_change']}% ({row['significant_flag']})")

    logger.info("FX Rates Fetcher completed")
    logger.info("=" * 50)


if __name__ == "__main__":
    main()