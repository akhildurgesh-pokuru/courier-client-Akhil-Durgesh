
"""Demonstrate CLI commands with mocked API responses."""

import os

import responses

from courier_client.cli import main


BASE_URL = "https://api.fastship.example/v1"


def setup_mock_server() -> None:
    """Register mock responses for CLI operations."""

    # Successful tracking
    responses.get(
        f"{BASE_URL}/shipments/FS123456789",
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

    # Unknown shipment
    responses.get(
        f"{BASE_URL}/shipments/FS000000000",
        status=404,
        json={
            "error": {
                "code": "SHIPMENT_NOT_FOUND",
                "message": "Shipment not found",
            }
        },
    )

    # Successful cancellation
    responses.delete(
        f"{BASE_URL}/shipments/FS123456789",
        status=204,
    )

    # First page of shipments
    responses.get(
        f"{BASE_URL}/shipments",
        status=200,
        json={
            "items": [
                {
                    "awb": "FS1",
                    "status": "IN_TRANSIT",
                    "eta": "2026-11-26",
                },
                {
                    "awb": "FS2",
                    "status": "IN_TRANSIT",
                    "eta": "2026-11-27",
                },
            ],
            "next_page": 2,
        },
        match=[
            responses.matchers.query_param_matcher(
                {
                    "status": "IN_TRANSIT",
                    "page": "1",
                    "page_size": "2",
                }
            )
        ],
    )

    # Second page of shipments
    responses.get(
        f"{BASE_URL}/shipments",
        status=200,
        json={
            "items": [
                {
                    "awb": "FS3",
                    "status": "IN_TRANSIT",
                    "eta": "2026-11-28",
                }
            ],
            "next_page": None,
        },
        match=[
            responses.matchers.query_param_matcher(
                {
                    "status": "IN_TRANSIT",
                    "page": "2",
                    "page_size": "2",
                }
            )
        ],
    )


def run_application() -> None:
    """Execute the CLI with different arguments."""

    os.environ["FASTSHIP_TOKEN"] = "demo-token"
    os.environ["FASTSHIP_BASE_URL"] = BASE_URL

    print("\n$ courier track FS123456789")

    exit_code = main(
        ["track", "FS123456789"]
    )

    print("Exit code:", exit_code)

    print("\n$ courier track FS000000000")

    exit_code = main(
        ["track", "FS000000000"]
    )

    print("Exit code:", exit_code)

    print("\n$ courier cancel FS123456789")

    exit_code = main(
        ["cancel", "FS123456789"]
    )

    print("Exit code:", exit_code)

    print(
        "\n$ courier list --status "
        "IN_TRANSIT --page-size 2"
    )

    exit_code = main(
        [
            "list",
            "--status",
            "IN_TRANSIT",
            "--page-size",
            "2",
        ]
    )

    print("Exit code:", exit_code)


@responses.activate
def demo() -> None:
    """Configure mocked responses and execute the CLI."""

    setup_mock_server()
    run_application()


if __name__ == "__main__":
    demo()
