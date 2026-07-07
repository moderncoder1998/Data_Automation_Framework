from dataclasses import dataclass

from src.cleaning.artist_cleaner import SpotifyArtistCleaner
from src.reporting.report_writer import ReportWriter
from src.spotify.client import SpotifyClient
from src.validation.artist_validations import Validation
from src.validation.engine import ValidationEngine


@dataclass
class FrameworkRunResult:
    status: str
    total_records: int
    passed_validations: int
    failed_validations: int


class SpotifyDataQAFramework:
    def __init__(self, config):
        self.config = config
        self.execution_results = []
        self.report_writer = ReportWriter(config.output_dir)

    def run(self):
        self.config.validate()

        client = SpotifyClient(self.config, self.execution_results)
        raw_payload = client.search_artists_with_pagination()

        cleaner = SpotifyArtistCleaner(self.config, self.execution_results)
        raw_df = cleaner.to_raw_dataframe(raw_payload)
        cleaned_df = cleaner.clean(raw_df)

        validation_suite = Validation(self.config).build_artist_validation_suite()
        validation_engine = ValidationEngine(validation_suite)
        validation_results = validation_engine.run(cleaned_df)

        self.report_writer.write_json(self.config.raw_json_file, raw_payload)
        self.report_writer.write_dataframe(self.config.raw_csv_file, raw_df)
        self.report_writer.write_dataframe(self.config.cleaned_csv_file, cleaned_df)
        self.report_writer.write_rows(
            self.config.execution_report_file, self.execution_results
        )
        self.report_writer.write_rows(
            self.config.validation_report_file, validation_results
        )

        failed_count = sum(
            1 for result in validation_results if result["status"] == "FAIL"
        )
        passed_count = len(validation_results) - failed_count
        status = "PASS" if failed_count == 0 else "FAIL"

        summary = [{
            "search_query": self.config.search_query,
            "total_records": len(cleaned_df),
            "passed_validations": passed_count,
            "failed_validations": failed_count,
            "execution_status": status,
        }]
        self.report_writer.write_rows(self.config.test_summary_file, summary)

        return FrameworkRunResult(
            status=status,
            total_records=len(cleaned_df),
            passed_validations=passed_count,
            failed_validations=failed_count,
        )
