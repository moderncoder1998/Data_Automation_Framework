import os
from dataclasses import dataclass, field

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None

if load_dotenv:
    load_dotenv()


@dataclass
class FrameworkConfig:
    search_query: str = "A.R. Rahman"
    page_limit: int = 50
    max_pages: int = 2
    retry_count: int = 3
    retry_wait_seconds: int = 2
    request_timeout_seconds: int = 20
    output_dir: str = "output"
    raw_json_file: str = "raw_spotify_artist_data.json"
    raw_csv_file: str = "raw_spotify_artist_data.csv"
    cleaned_csv_file: str = "cleaned_spotify_artist_data.csv"
    execution_report_file: str = "execution_results.csv"
    validation_report_file: str = "validation_results.csv"
    test_summary_file: str = "test_summary.csv"
    token_url: str = "https://accounts.spotify.com/api/token"
    search_url: str = "https://api.spotify.com/v1/search"
    required_columns: list = field(default_factory=lambda: [
        "artist_id",
        "artist_name",
        "popularity",
        "followers_count",
        "genres",
        "artist_type",
        "spotify_url",
    ])
    mandatory_columns: list = field(default_factory=lambda: [
        "artist_id",
        "artist_name",
    ])

    @property
    def client_id(self):
        return os.getenv("SPOTIFY_CLIENT_ID") or os.getenv("client_id")

    @property
    def client_secret(self):
        return os.getenv("SPOTIFY_CLIENT_SECRET") or os.getenv("client_secret")

    def validate(self):
        if not self.client_id or not self.client_secret:
            raise ValueError(
                "Spotify credentials missing. Add SPOTIFY_CLIENT_ID and "
                "SPOTIFY_CLIENT_SECRET in environment or .env file."
            )
        if self.page_limit < 1 or self.page_limit > 50:
            raise ValueError("page_limit must be between 1 and 50.")
        if self.max_pages < 1:
            raise ValueError("max_pages must be greater than 0.")
        if not self.required_columns:
            raise ValueError("required_columns cannot be empty.")
        if not self.mandatory_columns:
            raise ValueError("mandatory_columns cannot be empty.")
