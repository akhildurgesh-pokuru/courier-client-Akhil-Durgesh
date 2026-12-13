import requests


def explore_status() -> None:
    """Explore HTTP status codes."""

    response = requests.get(
        "https://httpbin.org/status/404",
        timeout=5,
    )

    print(response.status_code, response.ok)


def explore_headers() -> None:
    """Send custom HTTP headers."""

    response = requests.get(
        "https://httpbin.org/headers",
        headers={"X-Client": "Akhil-Durgesh"},
        timeout=5,
    )

    response.raise_for_status()

    print(response.json()["headers"]["X-Client"])


def explore_json() -> None:
    """Send JSON data using a POST request."""

    response = requests.post(
        "https://httpbin.org/post",
        json={"awb": "AWB1"},
        timeout=5,
    )

    response.raise_for_status()

    print(response.json()["json"])


if __name__ == "__main__":
    explore_status()
    explore_headers()
    explore_json()