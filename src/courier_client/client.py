import requests
import os

from courier_client.errors import (
    ShipmentNotFound,
    CancellationNotAllowed,
    ConflictError,
)


from courier_client.models import (
    Address,
    Shipment,
    ShipmentRequest,
    Tracking,
)

DEFAULT_BASE_URL = "https://api.fastship.example/v1"

class FastShipClient:

    def __init__(
                  self,
                  base_url : str  = DEFAULT_BASE_URL, 
                  token : str | None = None,
                  timeout: tuple[float, float] = (3.05, 10)
                  ) -> None:

        if token is None:
            token = os.getenv("FASTSHIP_TOKEN")

        if not token or not token.strip():
            raise ValueError("FASTSHIP_TOKEN is required")


        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        self.session = requests.Session()      # This session helps reuse network connections and common configurations.

        self.session.headers.update({
            "Authorization" : f"Bearer {token}",
            "Accept" : "application/json",
            "User-Agent": "courier-client/0.1.0"
        })

    @classmethod
    def from_env(cls) -> "FastShipClient":           #This is used to create authenticated client , this class retrieves the base url and calls the constructor
        """Create a client using environment variables."""

        base_url = os.getenv(
            "FASTSHIP_BASE_URL",
            DEFAULT_BASE_URL,
            )

        return cls(base_url=base_url)

    def safe_headers(self) -> dict[str, str]:

        headers = dict(self.session.headers)

        if "Authorization" in headers:
            headers["Authorization"] = "Bearer ********"

        return headers

    def _request(
        self,
        method: str,
        endpoint: str,
        json: dict[str,str|int] | None = None,
        headers: dict[str, str] | None = None,
        ) -> requests.Response:
        """Send a request using the configured session"""

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        return self.session.request(
            method=method,
            url=url,
            json=json,
            headers=headers,
            timeout=self.timeout,
        )

    def create_shipment(      #Book a shipment throught the FastShip API
            self,
            request: ShipmentRequest,
            idempotency_key: str,
    ) -> Shipment:
        if not idempotency_key.strip():
            raise ValueError("Idempotency key is Required")

        response = self._request(
            method = "Post",
            endpoint= "/shipments",
            json = request.to_dict(),
            headers={
                "Idempotency-Key": idempotency_key,
            },
        )

        response.raise_for_status()

        if response.status_code != 201:
            raise ValueError(
                f"Expected status 201, got {response.status_code}"
            )

        data = response.json()

        return Shipment.from_dict(data)


    
    def track(self, awb: str) -> Tracking:
        """Retrieve tracking information for a shipment."""

        # Step 1: Send the GET request
        response = self._request(
            method="GET",
            endpoint=f"/shipments/{awb}",
        )

        # Step 2: Handle an unknown shipment
        if response.status_code == 404:
            raise ShipmentNotFound(
                f"AWB {awb} not found"
            )

        # Step 3: Handle other HTTP errors
        response.raise_for_status()

        # Step 4: Verify expected success status
        if response.status_code != 200:
            raise ValueError(
                f"Expected status 200, got {response.status_code}"
            )

        # Step 5: Deserialize the JSON response
        data = response.json()

        # Step 6: Convert dictionary into Tracking object
        return Tracking.from_dict(data)


    def _error_message(           #extracting a readeable error message from an http response
            self,
            response: requests.Response,
            default: str,
    ) -> str:
        try:
            data = response.json()

            message = data["error"]["message"]

            if isinstance(message, str):
                return message

        except (ValueError, KeyError, TypeError):
            pass

        return default
        


    def update_address(          #update the addres if the courier
            self,
            awb : str,
            address: Address,
            ) -> Shipment:

        response = self._request(
            method="PUT",
            endpoint=f"/shipments/{awb}/address",
            json=address.to_dict(),
        )

        if response.status_code == 404:
            raise ShipmentNotFound(f"AWB {awb} not found")

        if response.status_code == 409:
            message = self._error_message(
                response,
                "Address update is not allowed",
            )
            raise ConflictError(message)

        response.raise_for_status()

        if response.status_code != 200:
            raise ValueError(
                f"Expected status 200, but got {response.status_code}"
            )   

        data = response.json()

        return Shipment.from_dict(data)

    def cancel(
            self,
            awb : str,
    ) -> bool:

        response = self._request(
            method="DELETE",
            endpoint=f"/shipments/{awb}"
        )

        if response.status_code == 404:
            raise ShipmentNotFound(
                f"AWB {awb} not found"
            )

        if response.status_code == 409:
            message = self._error_message(
                response,
                "Shipment cancellation is not allowed",
            )

            raise CancellationNotAllowed(message)

        response.raise_for_status()

        if response.status_code != 204:
            raise ValueError(
                f"Expected status code 204, but found {response.status_code}"
            )

        return True


        

    def close(self) -> None:
        """Release network resources owned by the session."""

        self.session.close()

