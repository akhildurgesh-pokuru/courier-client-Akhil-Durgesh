
"""Demonstrate shipment tracking using a mocked API."""

import responses

from courier_client import FastShipClient, ShipmentNotFound


def setup_mock_server() -> None:
    """Register simulated server responses."""

    # Simulate an existing shipment
    responses.get(
        "https://api.fastship.example/v1/shipments/FS123456789",
        json={
            "awb": "FS123456789",
            "status": "IN_TRANSIT",
            "events": [
                {
                    "ts": "2026-11-22T09:30:00Z",
                    "location": "Chennai Hub",
                    "note": "Picked up",
                },
                {
                    "ts": "2026-11-22T18:10:00Z",
                    "location": "Bengaluru Hub",
                    "note": "Arrived",
                },
            ],
        },
        status=200,
    )

    # Simulate an unknown shipment
    responses.get(
        "https://api.fastship.example/v1/shipments/FS000000000",
        json={
            "error": {
                "code": "SHIPMENT_NOT_FOUND",
                "message": "Shipment not found",
            }
        },
        status=404,
    )


def run_application() -> None:
    """Track shipments using the courier client."""

    client = FastShipClient.from_env()

    try:
        # Track an existing shipment
        tracking = client.track("FS123456789")

        print("Shipment tracked successfully!")
        print("AWB:", tracking.awb)
        print("Status:", tracking.status)
        print("Latest event:", tracking.last_event)

        print("\nTracking history:")

        for event in tracking.events:
            print(
                event.ts,
                event.location,
                event.note,
            )

        # Track an unknown shipment
        print("\nTracking unknown shipment:")

        client.track("FS000000000")

    except ShipmentNotFound as error:
        print("ShipmentNotFound:", error)

    finally:
        client.close()


@responses.activate
def main() -> None:
    """Configure the simulation and run the application."""

    setup_mock_server()
    run_application()


if __name__ == "__main__":
    main()
