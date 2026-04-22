# Revenue & FX Insight Engine

## Overview

This project simulates a real-world data pipeline involving data extraction, transformation, and reporting.

## Features

### SQL Queries
- Total revenue by product category
- Top 10 customers by order value
- Delayed orders identification
- Reusable stored procedure for revenue reporting

### Python Script
- Fetches live exchange rates from Frankfurter API
- Calculates daily percentage changes
- Outputs results to CSV with significant change flags
- Comprehensive logging

## Folder Structure

```
northwind-fx-engine/
├── README.md                  # This file
├── requirements.txt          # Python dependencies
├── sql/
│   └── northwind_queries.sql # SQL analysis queries
├── scripts/
│   ├── fx_rates.py          # FX rate automation script
│   ├── schedule_task.bat    # Task Scheduler setup (Windows)
│   └── schedule_task.ps1   # PowerShell scheduler setup
├── run_fx_rates.bat         # Wrapper for Task Scheduler
├── output/
│   ├── fx_rates.csv        # Generated CSV report
│   └── fx_log.log         # Execution logs
└── .venv/                   # Python virtual environment
```

## Setup Instructions

### 1. Clone the Repository

```bash
git clone https://github.com/DecoderNikhil/northwind-fx-engine.git
cd northwind-fx-engine
```

### 2. Set Up Python Environment

```bash
# Create virtual environment (optional)
python -m venv .venv

# Activate on Windows
.venv\Scripts\activate

# Activate on macOS/Linux
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Database Setup

Ensure SQL Server is installed with the Northwind sample database.

## How to Run SQL Queries

### Using SQL Server Management Studio (SSMS)

1. Open SSMS and connect to your SQL Server instance
2. Select the `Northwind` database
3. Open `sql/northwind_queries.sql`
4. Execute the entire file or individual queries

### Query Descriptions

| Query | Description |
|-------|-------------|
| Query 1 | Calculates total revenue by category using `UnitPrice * Quantity * (1 - Discount)` |
| Query 2 | Returns top 10 customers with total order value and most recent order date |
| Query 3 | Identifies orders where shipping was delayed by more than 7 days |
| Procedure | `usp_RevenueByCategory` - Stored procedure for category revenue |

## How to Run Python Script

### Execute the Script

```bash
python scripts/fx_rates.py
```

### Expected Output

The script will:

1. Fetch today's and yesterday's exchange rates from the Frankfurter API
2. Calculate percentage changes for each currency
3. Write results to `output/fx_rates.csv`
4. Log execution details to `output/fx_log.log`

### Sample CSV Output

```csv
currency,today_rate,yesterday_rate,percent_change,significant_flag
INR,93.59,93.59,0.0,FALSE
AED,3.6725,3.6725,0.0,FALSE
EUR,0.8509,0.8509,0.0,FALSE
GBP,0.74,0.74,0.0,FALSE
BRL,4.9657,4.9657,0.0,FALSE
MXN,17.3146,17.3146,0.0,FALSE
```

### CSV Column Explanations

| Column | Description |
|--------|-------------|
| `currency` | Three-letter currency code (INR, AED, EUR, GBP, BRL, MXN) |
| `today_rate` | Exchange rate from USD to currency for today (or latest available) |
| `yesterday_rate` | Exchange rate from USD to currency for previous trading day |
| `percent_change` | Daily percentage change: `((today - yesterday) / yesterday) * 100` |
| `significant_flag` | `TRUE` if `abs(percent_change) > 0.5%`, otherwise `FALSE` |

## Design Decisions

### SQL Design
- **Table Naming**: Uses `[Order Details]` with brackets for SQL Server compatibility
- **Revenue Formula**: `UnitPrice * Quantity * (1 - Discount)` follows standard accounting practice
- **Date Handling**: Uses `DATEDIFF(DAY, ...)` for cross-platform compatibility
- **Stored Procedure**: Includes `IF EXISTS` drop pattern for idempotent deployment

### Python Design
- **API Choice**: Frankfurter API (free, no API key required, reliable ECB data source)
- **Modular Functions**: Each function has a single responsibility
- **Error Handling**: Exponential backoff retry (3 attempts)
- **Logging**: Timestamped logging to file and console
- **Weekend Handling**: Falls back to previous Friday for market data

### Output Format
- **CSV**: Machine-readable for further processing
- **Flag Threshold**: 0.5% is a common threshold for significant currency movements

## Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| requests | >=2.33.0 | HTTP API calls |

## License

This project is for educational purposes.