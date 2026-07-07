# Spotify Data QA Automation Framework

This project is an end-to-end Python Data QA automation framework for extracting
artist data from the Spotify Web API, cleaning it into a Pandas DataFrame,
validating business rules, and generating CSV reports.

## Features

- Spotify API authentication using client credentials
- Retry mechanism for API failures and rate-limit/server errors
- Try/except error handling in the main runner
- Pagination support using limit and offset
- Raw JSON extraction and raw DataFrame creation
- Data cleaning and transformation into business columns
- Data validation as reusable test cases
- Null, duplicate, range, format, and accuracy validations
- Logging into `output/execution.log`
- CSV reports for cleaned data, execution results, validation results, and summary

## Project Structure

```text
Spotify_Data_Automation/
  main.py
  requirements.txt
  .env.example
  src/
    config.py
    framework.py
    spotify/
      client.py
    cleaning/
      artist_cleaner.py
    validation/
      engine.py
      artist_validations.py
    reporting/
      report_writer.py
    utils/
      logger.py
  tests/
    test_cleaning_and_validation.py
  output/
```

## Setup

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file:

```text
SPOTIFY_CLIENT_ID=your_spotify_client_id
SPOTIFY_CLIENT_SECRET=your_spotify_client_secret
```

## Run

```bash
python main.py --query "A.R. Rahman" --pages 2 --limit 50
```

## Reports Generated

The framework writes these files under `output/`:

- `raw_spotify_artist_data.json`
- `raw_spotify_artist_data.csv`
- `cleaned_spotify_artist_data.csv`
- `execution_results.csv`
- `validation_results.csv`
- `test_summary.csv`
- `execution.log`

## Validation Test Cases

| Test Case | Rule |
| --- | --- |
| TC_001 | Row count should be greater than zero |
| TC_002 | Required business columns should exist |
| TC_003 | Artist ID and artist name should not be null |
| TC_004 | Artist ID should be unique |
| TC_005 | Popularity should be between 0 and 100 |
| TC_006 | Followers count should not be negative |
| TC_007 | Artist name should not be blank |
| TC_008 | Spotify URL should have the expected format |

## Interview Explanation

This framework extracts data from Spotify using API pagination, applies retry
logic for transient API failures, transforms nested JSON into a clean Pandas
DataFrame, validates business rules as test cases, logs execution steps, and
generates CSV reports for both execution and validation results.

You can explain the design in five parts:

1. `SpotifyClient` handles API authentication, retry logic, and pagination.
2. `SpotifyArtistCleaner` converts nested API JSON into clean business columns.
3. `ValidationEngine` runs reusable data quality test cases.
4. `ReportWriter` generates CSV and JSON evidence files.
5. `main.py` works as the command-line runner with try/except handling.
