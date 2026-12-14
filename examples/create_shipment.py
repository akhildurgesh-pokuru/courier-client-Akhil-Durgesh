# Demonstrate the shipment booking using a mocked FastShip API

from decimal import Decimal
import responses
from courier_client import FastShipClient, ShipmentRequest

@responses.activate
def main() -> None:
    #create a shipment and display the result

    #Step-1: Mock the FastShip API
    responses.post(
        "https://api.fastship.example/v1/shipments",
        json={
            "awb": "FS123456789",
            "status": "CREATED",
            "eta": "2026-11-26",
        },
        status = 201,
    )

    #Step-2: Create Authenticated Client
    client = FastShipClient.from_env()

    try:
        #Step-3 : Create shipment request object
        request = ShipmentRequest(
            order_id="ORD-1001",
            consignee="Akhil",
            phone="7359258244",
            pincode="600001",
            weight_g=750,
            cod_amount=Decimal("499.00"),
        )

        #Step-4 : Book the Shipment
        shipment = client.create_shipment(
            request = request,
            idempotency_key = "ORD-1001-v1",
        )

        #Step-5 : Display response object
        print("Shipped Booked Successfully")
        print(shipment)

        print("AWB:", shipment.awb)
        print("Status:", shipment.status)
        print("ETA:", shipment.eta)

    finally:
        client.close()


if __name__ == "__main__":
    main()



