import responses
from courier_client import Address, FastShipClient

def setup_mock_server() -> None:

    responses.put(
        "https://api.fastship.example/v1/shipments/FS123456789/address",
        json={
            "awb": "FS123456789",
            "status": "CREATED",
            "eta": "2026-11-26",
        },
        status = 200,
        match=[
            responses.matchers.json_params_matcher(
                {
                    "line1": "25 MG Road",
                    "city": "chennai",
                    "pincode": "560001",
                }
            )
        ],
    )


def run_application() -> None:
    client = FastShipClient.from_env()

    try:
        address = Address(
            line1="25 MG Road",
            city="chennai",
            pincode="560001",
        )

        shipment = client.update_address(
            awb="FS123456789",
            address=address,
        )

        print("Address updated Successfully")
        print("AWB: ",shipment.awb)
        print("status: ",shipment.status)
        print("New address:", address.line1)
        print("City:", address.city)
        print("Pincode:", address.pincode)

    finally:
        client.close()


@responses.activate
def main() -> None:
    """configure the simulation and run the application"""
    setup_mock_server()
    run_application()


if __name__ == "__main__":
    main()
