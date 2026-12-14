
"""Demonstrate automatic shipment tracking retries."""

import logging

import responses

from courier_client import (
    FastShipClient,
    RetryPolicy,
)


BASE_URL = "https://api.fastship.example/v1"

TRACKING_URL = (
    f"{BASE_URL}/shipments/FS123456789"
)


def setup_mock_server() -> None:
    """Register sequential responses for one endpoint."""

    # First attempt fails
    responses.get(
        TRACKING_URL,
        status=503,
        json={
            "error": {
                "code": "SERVICE_UNAVAILABLE",
                "message": "Server temporarily unavailable",
            }
        },
    )

    # Second attempt fails
    responses.get(
        TRACKING_URL,
        status=503,
        json={
            "error": {
                "code": "SERVICE_UNAVAILABLE",
                "message": "Server is still unavailable",
            }
        },
    )

    # Third attempt succeeds
    responses.get(
        TRACKING_URL,
        status=200,
        json={
            "awb": "FS123456789",
            "status": "IN_TRANSIT",
            "events": [
                {
                    "ts": "2026-11-22T18:10:00Z",
                    "location": "Bengaluru Hub",
                    "note": "Arrived",
                }
            ],
        },
    )


def fake_sleep(seconds: float) -> None:
    """Simulate waiting without delaying execution."""

    print(
        f"Simulated sleep: {seconds:.2f}s",
        flush=True,
    )


def run_application() -> None:
    """Track a shipment through temporary API failures."""

    policy = RetryPolicy(
        max_attempts=3,
        base_delay=0.5,
        jitter_ratio=0,
    )

    client = FastShipClient.from_env(
        retry_policy=policy,
        sleep=fake_sleep,
    )

    try:
        # Application calls track only once
        tracking = client.track("FS123456789")

        print("\nShipment tracked successfully!")
        print("AWB:", tracking.awb)
        print("Status:", tracking.status)
        print("Latest event:", tracking.last_event)

        print(
            "Total HTTP attempts:",
            len(responses.calls),
        )

    finally:
        client.close()


@responses.activate
def main() -> None:
    """Configure the mock and run the application."""

    logging.basicConfig(
        level=logging.INFO,
        format="%(message)s",
    )

    setup_mock_server()
    run_application()


if __name__ == "__main__":
    main()
