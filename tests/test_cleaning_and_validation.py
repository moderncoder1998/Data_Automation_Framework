import pandas as pd

from src.cleaning.artist_cleaner import SpotifyArtistCleaner
from src.config import FrameworkConfig
from src.validation.artist_validations import Validation
from src.validation.engine import ValidationEngine


def test_cleaner_extracts_business_columns_and_removes_duplicates():
    raw_df = pd.DataFrame([
        {
            "id": "123",
            "name": " Test Artist ",
            "popularity": 85,
            "followers": {"total": 1000},
            "genres": ["pop", "indian"],
            "type": "artist",
            "external_urls": {"spotify": "https://open.spotify.com/artist/123"},
        },
        {
            "id": "123",
            "name": " Test Artist ",
            "popularity": 85,
            "followers": {"total": 1000},
            "genres": ["pop", "indian"],
            "type": "artist",
            "external_urls": {"spotify": "https://open.spotify.com/artist/123"},
        },
    ])

    config = FrameworkConfig()
    cleaner = SpotifyArtistCleaner(config, [])
    cleaned_df = cleaner.clean(raw_df)

    assert len(cleaned_df) == 1
    assert cleaned_df.loc[0, "artist_name"] == "Test Artist"
    assert cleaned_df.loc[0, "followers_count"] == 1000
    assert cleaned_df.loc[0, "genres"] == "pop, indian"


def test_validation_engine_returns_pass_fail_test_results():
    df = pd.DataFrame([{
        "artist_id": "123",
        "artist_name": "Test Artist",
        "popularity": 85,
        "followers_count": 1000,
        "genres": "pop",
        "artist_type": "artist",
        "spotify_url": "https://open.spotify.com/artist/123",
    }])

    config = FrameworkConfig()
    validation_suite = Validation(config).build_artist_validation_suite()
    validation_results = ValidationEngine(validation_suite).run(df)

    assert len(validation_results) == 8
    assert all(result["status"] == "PASS" for result in validation_results)
