
"""Demonstrate centralized courier error handling."""

from decimal import Decimal

import requests
import responses

from courier_client import (
    CourierError,
    FastShipClient,
    RateLimited,
    ShipmentRequest,
    ValidationFailed,
)


BASE_URL = "https://api.fastship.example/v1"


def setup_mock_server() -> None:
    """Register simulated API failures."""

    # 401: Authentication failed
    responses.get(
        f"{BASE_URL}/shipments/FS001",
        status=401,
        json={
            "error": {
                "code": "UNAUTHORIZED",
                "message": "Invalid authentication token",
            }
        },
    )

    # 404: Shipment not found
    responses.get(
        f"{BASE_URL}/shipments/FS002",
        status=404,
        json={
            "error": {
                "code": "SHIPMENT_NOT_FOUND",
                "message": "Shipment not found",
            }
        },
    )

    # 422: Invalid shipment details
    responses.post(
        f"{BASE_URL}/shipments",
        status=422,
        json={
            "error": {
                "code": "VALIDATION_FAILED",
                "message": "Invalid shipment data",
                "fields": {
                    "phone": "must be 10 digits",
                },
            }
        },
    )

    # 429: Rate limiting
    responses.get(
        f"{BASE_URL}/shipments/FS003",
        status=429,
        headers={
            "Retry-After": "30",
        },
        json={
            "error": {
                "code": "RATE_LIMITED",
                "message": "slow down",
            }
        },
    )

    # 503: Non-JSON server response
    responses.get(
        f"{BASE_URL}/shipments/FS004",
        status=503,
        body="Service temporarily unavailable",
        content_type="text/plain",
    )

    # Simulate a network timeout
    responses.get(
        f"{BASE_URL}/shipments/FS005",
        body=requests.exceptions.Timeout(
            "Read timed out"
        ),
    )

    # Simulate connection failure
    responses.get(
        f"{BASE_URL}/shipments/FS006",
        body=requests.exceptions.ConnectionError(
            "Connection refused"
        ),
    )


def run_application() -> None:
    """Demonstrate handling errors returned by the client."""

    client = FastShipClient.from_env()

    try:
        # Demonstrate tracking errors
        for awb in [
            "FS001",
            "FS002",
            "FS003",
            "FS004",
            "FS005",
            "FS006",
        ]:
            try:
                client.track(awb)

            except RateLimited as error:
                print(
                    f"{type(error).__name__}: {error}"
                )

                print(
                    "Retry delay:",
                    error.retry_after,
                )

            except CourierError as error:
                print(
                    f"{type(error).__name__}: {error}"
                )

        # Demonstrate validation failure
        request = ShipmentRequest(
            order_id="ORD-1001",
            consignee="Akhil",
            phone="12345",
            pincode="600001",
            weight_g=750,
            cod_amount=Decimal("499.00"),
        )

        try:
            client.create_shipment(
                request,
                "ORD-1001-v1",
            )

        except ValidationFailed as error:
            print(
                f"{type(error).__name__}: {error}"
            )

            print(
                "Field errors:",
                error.field_errors,
            )

    finally:
        client.close()


@responses.activate
def main() -> None:
    """Configure mock responses and run the application."""

    setup_mock_server()
    run_application()


if __name__ == "__main__":
    main()
