
"""Demonstrate lazy shipment pagination."""

import responses

from courier_client import FastShipClient


BASE_URL = "https://api.fastship.example/v1"

SHIPMENTS_URL = f"{BASE_URL}/shipments"


def setup_mock_server() -> None:
    """Register responses for different shipment pages."""

    # Register the response for page 1
    responses.get(
        SHIPMENTS_URL,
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
        #it checks weather outgoing http requests contains the expected query parameters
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

    # Register the response for page 2
    responses.get(
        SHIPMENTS_URL,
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
    """Retrieve and display shipments using pagination."""

    client = FastShipClient.from_env()

    try:
        # Create the generator
        shipments = client.iter_shipments(
            status="IN_TRANSIT",
            page_size=2,
        )

        print("Generator created")

        print(
            "HTTP requests before iteration:",
            len(responses.calls),
        )

        print("\nShipment details:")

        # Consume shipments one at a time
        for shipment in shipments:

            print(
                shipment.awb,
                shipment.status,
                shipment.eta,
            )

        print(
            "\nTotal HTTP requests:",
            len(responses.calls),
        )

    finally:
        client.close()


@responses.activate
def main() -> None:
    """Configure mock responses and execute the application."""

    setup_mock_server()
    run_application()


if __name__ == "__main__":
    main()
