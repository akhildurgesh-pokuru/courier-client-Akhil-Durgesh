import responses

from courier_client import(
    CancellationNotAllowed,
    FastShipClient,
)

def setup_mock_server() -> None:
    responses.delete(
        "https://api.fastship.example/v1/shipments/FS123456789",
        status=204,
    )

    responses.delete(
        "https://api.fastship.example/v1/shipments/FS555555555",
        status=409,
        json={
            "error": {
                "code": "Already Picked Up",
                "message": "Shipment already picked up"
            }
        },
    )

def run_application() -> None:
    client = FastShipClient.from_env()

    try:
        result = client.cancel("FS123456789")

        print("Cancellation Result: ",result)

    except CancellationNotAllowed as error:
        print("Cancellation Not Allowed: ",error)

    finally:
        client.close()


@responses.activate
def main() -> None:

    setup_mock_server()
    run_application()


if __name__ == "__main__":
    main()

