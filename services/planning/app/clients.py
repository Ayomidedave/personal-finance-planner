import os

import httpx


def fetch_transactions() -> list[dict] | None:
    transactions_url = os.getenv(
        "TRANSACTIONS_SERVICE_URL",
        "http://localhost:8001",
    )

    try:
        response = httpx.get(
            f"{transactions_url.rstrip('/')}/transactions/",
            timeout=3.0,
        )
        response.raise_for_status()

        transactions = response.json()

        if not isinstance(transactions, list):
            return None

        return transactions

    except (httpx.HTTPError, ValueError):
        return None
