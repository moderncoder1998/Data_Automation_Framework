from src.validation.engine import ValidationRule


class Validation:

    def __init__(self, config):
        self.config = config

    def _pass_fail(self, condition):
        return "PASS" if condition else "FAIL"

    def validate_row_count(self, df):
        row_count = len(df)

        return (
            self._pass_fail(row_count > 0),
            f"{row_count} records found",
            0 if row_count > 0 else 1,
        )

    def validate_required_columns(self, df):

        missing_columns = [
            column
            for column in self.config.required_columns
            if column not in df.columns
        ]

        return (
            self._pass_fail(len(missing_columns) == 0),
            "All required columns are available"
            if not missing_columns
            else f"Missing columns: {missing_columns}",
            len(missing_columns),
        )

    def validate_nulls_in_mandatory_columns(self, df):

        mandatory_columns = self.config.mandatory_columns

        if any(col not in df.columns for col in mandatory_columns):
            return (
                "FAIL",
                "Mandatory columns are missing",
                len(mandatory_columns),
            )

        failed_records = df[mandatory_columns].isnull().any(axis=1).sum()

        return (
            self._pass_fail(failed_records == 0),
            "No null values found in mandatory columns"
            if failed_records == 0
            else f"{failed_records} records have null mandatory values",
            int(failed_records),
        )

    def validate_duplicate_artist_ids(self, df):

        if "artist_id" not in df.columns:
            return "FAIL", "artist_id column is missing", 1

        failed_records = df.duplicated(subset=["artist_id"]).sum()

        return (
            self._pass_fail(failed_records == 0),
            "No duplicate artist IDs found"
            if failed_records == 0
            else f"{failed_records} duplicate artist IDs found",
            int(failed_records),
        )

    def validate_popularity_range(self, df):

        if "popularity" not in df.columns:
            return "FAIL", "popularity column is missing", 1

        invalid_records = (~df["popularity"].between(0, 100)).sum()

        return (
            self._pass_fail(invalid_records == 0),
            "Popularity is between 0 and 100"
            if invalid_records == 0
            else f"{invalid_records} records have invalid popularity",
            int(invalid_records),
        )

    def validate_followers_count(self, df):

        if "followers_count" not in df.columns:
            return "FAIL", "followers_count column is missing", 1

        invalid_records = (df["followers_count"] < 0).sum()

        return (
            self._pass_fail(invalid_records == 0),
            "Followers count is not negative"
            if invalid_records == 0
            else f"{invalid_records} records have negative followers count",
            int(invalid_records),
        )

    def validate_artist_name_accuracy(self, df):

        if "artist_name" not in df.columns:
            return "FAIL", "artist_name column is missing", 1

        invalid_records = (
            df["artist_name"]
            .astype(str)
            .str.strip()
            .eq("")
            .sum()
        )

        return (
            self._pass_fail(invalid_records == 0),
            "Artist names are not blank"
            if invalid_records == 0
            else f"{invalid_records} blank artist names found",
            int(invalid_records),
        )

    def validate_spotify_url_format(self, df):

        if "spotify_url" not in df.columns:
            return "FAIL", "spotify_url column is missing", 1

        invalid_records = (
            df["spotify_url"].notna()
            & ~df["spotify_url"]
            .astype(str)
            .str.startswith("https://open.spotify.com/")
        ).sum()

        return (
            self._pass_fail(invalid_records == 0),
            "Spotify URLs have expected format"
            if invalid_records == 0
            else f"{invalid_records} records have invalid Spotify URL format",
            int(invalid_records),
        )

    def build_artist_validation_suite(self):

        return [

            ValidationRule(
                "TC_001",
                "Validate Row Count",
                "Extracted data should contain at least one record.",
                self.validate_row_count,
            ),

            ValidationRule(
                "TC_002",
                "Validate Required Columns",
                "Cleaned DataFrame should contain all expected business columns.",
                self.validate_required_columns,
            ),

            ValidationRule(
                "TC_003",
                "Validate Mandatory Nulls",
                "Artist ID and artist name should not be null.",
                self.validate_nulls_in_mandatory_columns,
            ),

            ValidationRule(
                "TC_004",
                "Validate Duplicate Artist IDs",
                "Artist ID should be unique.",
                self.validate_duplicate_artist_ids,
            ),

            ValidationRule(
                "TC_005",
                "Validate Popularity",
                "Popularity should be between 0 and 100.",
                self.validate_popularity_range,
            ),

            ValidationRule(
                "TC_006",
                "Validate Followers Count",
                "Followers count should not be negative.",
                self.validate_followers_count,
            ),

            ValidationRule(
                "TC_007",
                "Validate Artist Name",
                "Artist name should not be blank.",
                self.validate_artist_name_accuracy,
            ),

            ValidationRule(
                "TC_008",
                "Validate Spotify URL",
                "Spotify URL should start with https://open.spotify.com/.",
                self.validate_spotify_url_format,
            ),
        ]
