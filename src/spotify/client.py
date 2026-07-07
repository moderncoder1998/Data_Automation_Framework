import base64
import logging
import time

try:
    import requests
except ImportError:
    requests = None

try:
    from dotenv import load_dotenv
except ImportError:
    load_dotenv = None


class SpotifyClient:

    def __init__(self, config, execution_results):
        if load_dotenv:
            load_dotenv()
        self.config = config
        self.execution_results = execution_results

    def _record(self, step, status, message):
        self.execution_results.append({
            "step": step,
            "status": status,
            "message": message,
        })

    def _request_with_retry(self, method, url, **kwargs):
        if requests is None:
            raise RuntimeError(
                "Missing dependency: requests. Install packages with "
                "pip install -r requirements.txt"
            )

        last_error = None
        for attempt in range(1, self.config.retry_count + 1):
            try:
                logging.info("Request attempt %s: %s %s", attempt, method, url)
                response = requests.request(
                    method,
                    url,
                    timeout=self.config.request_timeout_seconds,
                    **kwargs,
                )

                if response.status_code in [429, 500, 502, 503, 504]:
                    wait_time = self.config.retry_wait_seconds * attempt
                    logging.warning(
                        "Retryable status %s received. Waiting %s seconds.",
                        response.status_code,
                        wait_time,
                    )
                    time.sleep(wait_time)
                    continue

                response.raise_for_status()
                return response
            except requests.RequestException as error:
                last_error = error
                logging.warning("Request failed on attempt %s: %s", attempt, error)
                if attempt < self.config.retry_count:
                    time.sleep(self.config.retry_wait_seconds * attempt)

        raise RuntimeError(f"API request failed after retries: {last_error}")

    def get_access_token(self):
        self._record("AUTHENTICATION", "STARTED", "Generating Spotify access token")

        credentials = f"{self.config.client_id}:{self.config.client_secret}"
        encoded_credentials = base64.b64encode(credentials.encode()).decode()
        headers = {"Authorization": f"Basic {encoded_credentials}"}
        data = {"grant_type": "client_credentials"}

        response = self._request_with_retry(
            "POST",
            self.config.token_url,
            headers=headers,
            data=data,
        )
        token = response.json()["access_token"]
        self._record("AUTHENTICATION", "PASSED", "Access token generated")
        return token

    def search_artists_with_pagination(self):
        token = self.get_access_token()
        headers = {"Authorization": f"Bearer {token}"}
        all_items = []

        for page_number in range(self.config.max_pages):
            offset = page_number * self.config.page_limit
            params = {
                "q": self.config.search_query,
                "type": "artist",
                "limit": self.config.page_limit,
                "offset": offset,
            }

            self._record(
                "EXTRACTION",
                "STARTED",
                f"Fetching page {page_number + 1} with offset {offset}",
            )
            response = self._request_with_retry(
                "GET",
                self.config.search_url,
                headers=headers,
                params=params,
            )
            payload = response.json()
            items = payload.get("artists", {}).get("items", [])
            all_items.extend(items)
            self._record(
                "EXTRACTION",
                "PASSED",
                f"Fetched {len(items)} records from page {page_number + 1}",
            )

            next_url = payload.get("artists", {}).get("next")
            if not next_url or not items:
                self._record("PAGINATION", "COMPLETED", "No more pages available")
                break

        return {
            "search_query": self.config.search_query,
            "total_records": len(all_items),
            "artists": all_items,
        }


