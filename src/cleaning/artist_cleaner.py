import logging
import pandas as pd


class SpotifyArtistCleaner:

    def __init__(self, config, execution_results):
        self.execution_results = execution_results
        self.config = config

    def _record(self, step, status, message):
        self.execution_results.append({
            "step": step,
            "status": status,
            "message": message,
        })

    def _series(self, raw_df, column_name, default=None):
        if column_name in raw_df.columns:
            return raw_df[column_name]
        return pd.Series([default] * len(raw_df))

    def to_raw_dataframe(self, raw_payload):
        artists = raw_payload.get("artists", [])
        raw_df = pd.DataFrame(artists)
        self._record("RAW_DATAFRAME", "PASSED", f"Created raw DataFrame: {len(raw_df)}")
        return raw_df

    def clean(self, raw_df):
        logging.info("Starting Spotify artist data cleaning")
        if raw_df.empty:
            cleaned_df = pd.DataFrame(columns=self.config.required_columns)
            self._record("CLEANING", "PASSED", "No records found. Empty DataFrame made")
            return cleaned_df

        cleaned_df = pd.DataFrame()
        cleaned_df["artist_id"] = self._series(raw_df, "id")
        cleaned_df["artist_name"] = self._series(raw_df, "name")
        cleaned_df["popularity"] = self._series(raw_df, "popularity")
        cleaned_df["followers_count"] = self._series(raw_df, "followers").apply(
            lambda value: value.get("total") if isinstance(value, dict) else None
        )
        cleaned_df["genres"] = self._series(raw_df, "genres", []).apply(
            lambda value: ", ".join(value) if isinstance(value, list) and value else "UNKNOWN"
        )
        cleaned_df["artist_type"] = self._series(raw_df, "type", "artist")
        cleaned_df["spotify_url"] = self._series(raw_df, "external_urls").apply(
            lambda value: value.get("spotify") if isinstance(value, dict) else None
        )

        cleaned_df["artist_name"] = cleaned_df["artist_name"].astype("string").str.strip()
        cleaned_df["artist_id"] = cleaned_df["artist_id"].astype("string").str.strip()
        cleaned_df["artist_type"] = cleaned_df["artist_type"].fillna("artist")
        cleaned_df["popularity"] = pd.to_numeric(
            cleaned_df["popularity"], errors="coerce"
        )
        cleaned_df["followers_count"] = pd.to_numeric(
            cleaned_df["followers_count"], errors="coerce"
        )

        cleaned_df = cleaned_df.drop_duplicates(subset=["artist_id"], keep="first")
        cleaned_df = cleaned_df.reset_index(drop=True)
        self._record("CLEANING", "PASSED", f"Cleaned records: {len(cleaned_df)}")
        return cleaned_df

