import argparse
import logging
import sys

from src.config import FrameworkConfig
from src.framework import SpotifyDataQAFramework
from src.utils.logger import setup_logging


def parse_args():
    parser = argparse.ArgumentParser(
        description="Run Spotify Data QA automation framework."
    )
    parser.add_argument(
        "--query",
        default="A.R. Rahman",
        help="Artist search keyword to extract from Spotify.",
    )
    parser.add_argument(
        "--pages",
        type=int,
        default=2,
        help="Number of Spotify result pages to fetch.",
    )
    parser.add_argument(
        "--limit",
        type=int,
        default=50,
        help="Records per page. Spotify allows a maximum of 50.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    config = FrameworkConfig(
        search_query=args.query,
        page_limit=args.limit,
        max_pages=args.pages,
    )
    setup_logging(config.output_dir)

    try:
        logging.info("Starting Spotify Data QA framework")
        framework = SpotifyDataQAFramework(config)
        result = framework.run()
        logging.info("Framework completed with status: %s", result.status)

        print(f"Execution Status: {result.status}")
        print(f"Total Records: {result.total_records}")
        print(f"Passed Validations: {result.passed_validations}")
        print(f"Failed Validations: {result.failed_validations}")
        print(f"Reports Folder: {config.output_dir}")
        return 0 if result.status == "PASS" else 1
    except Exception as error:
        logging.exception("Framework failed")
        print("Execution Status: FAILED")
        print(f"Reason: {error}")
        return 1


if __name__ == "__main__":
    sys.exit(main())
