import requests
import os
from typing import Any

from courier_client.errors import (
    AuthenticationError,
    BadRequest,
    CancellationNotAllowed,
    ConflictError,
    CourierError,
    RateLimited,
    ServerError,
    ShipmentNotFound,
    UnexpectedResponse,
    UpstreamTimeout,
    UpstreamUnavailable,
    ValidationFailed,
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
        json: dict[str, str | int] | None = None,
        headers: dict[str, str] | None = None,
        expected_status: int | None = None,
    ) -> requests.Response:
        """Send an HTTP request and translate failures."""

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        try:
            response = self.session.request(
                method=method,
                url=url,
                json=json,
                headers=headers,
                timeout=self.timeout,
            )

        except requests.exceptions.Timeout as error:
            raise UpstreamTimeout(
                "Courier request timed out"
            ) from error

        except requests.exceptions.ConnectionError as error:
            raise UpstreamUnavailable(
                "Unable to connect to the courier server"
            ) from error

        except requests.exceptions.RequestException as error:
            raise UpstreamUnavailable(
                "Courier HTTP request failed"
            ) from error

        # Centralized HTTP error handling
        self._raise_for_error(
            response=response,
            method=method,
            endpoint=endpoint,
        )

        # Validate the expected successful status
        if (
            expected_status is not None
            and response.status_code != expected_status
        ):
            raise UnexpectedResponse(
                f"Expected status {expected_status}, "
                f"got {response.status_code}"
            )

        return response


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
            expected_status=201,
        )

        data = self._response_data(response)

        try:
            return Shipment.from_dict(data)
        except (KeyError, ValueError, TypeError) as error:
            raise UnexpectedResponse(
                "Invalid Shipment Response"
            )from error


    
    def track(self, awb: str) -> Tracking:
        """Retrieve tracking information for a shipment."""

        # Step 1: Send the GET request
        response = self._request(
            method="GET",
            endpoint=f"/shipments/{awb}",
            expected_status=200
        )

        data = self._response_data(response)

        try:
            return Tracking.from_dict(data)

        except (KeyError, ValueError, TypeError, AttributeError) as error:
            raise UnexpectedResponse(
                "Invalid tracking Response"
            )from error


    def _extract_error(
        self,
        response: requests.Response,
    ) -> dict[str, Any]:
        """Safely extract structured server error details."""

        try:
            data = response.json()

        except ValueError:
            return {}

        if not isinstance(data, dict):
            return {}

        error = data.get("error", {})

        if not isinstance(error, dict):
            return {}

        return error
        


    def update_address(          #update the addres if the courier
            self,
            awb : str,
            address: Address,
            ) -> Shipment:

        response = self._request(
            method="PUT",
            endpoint=f"/shipments/{awb}/address",
            json=address.to_dict(),
            expected_status=200,
        )

        data = self._response_data(response)

        try:
            return Shipment.from_dict(data)
        except(KeyError, ValueError, TypeError) as error:
            raise UnexpectedResponse(
                "Invalid Shipment Response"
            )from error

    def cancel(
            self,
            awb : str,
    ) -> bool:

        self._request(
            method="DELETE",
            endpoint=f"/shipments/{awb}",
            expected_status=204,
        )

        return True


      #until now most of our response information came from the JSON body.
      #  But the retry delay comes from an HTTP response header. 
      # normally the returned value is string, so we convert it to integer

    def _parse_retry_after(
        self,
        response: requests.Response,
    ) -> int | None:
        """Extract a retry delay in seconds."""

        value = response.headers.get("Retry-After")

        if value is None:
            return None

        try:
            seconds = int(value)

            return max(0, seconds)

        except ValueError:
            return None


    
    def _raise_for_error(            #this function is used to receive response and check weather it is success or failure
        self,
        response: requests.Response,
        method: str,
        endpoint: str,
    ) -> None:
        """Translate HTTP failures into courier exceptions."""

        status = response.status_code

        # Successful response
        if 200 <= status < 300:
            return

        # Safely extract error information
        error = self._extract_error(response)

        code = error.get("code", "")

        raw_message = error.get("message")

        if isinstance(raw_message, str) and raw_message:
            message = raw_message
        else:
            message = f"HTTP {status}: {response.reason or 'Request failed'}"

        # 400: Invalid request
        if status == 400:
            raise BadRequest(message)

        # 401 or 403: Authentication/authorization
        if status in (401, 403):
            raise AuthenticationError(message)

        # 404: Shipment not found
        if status == 404:
            parts = endpoint.strip("/").split("/")

            if len(parts) >= 2 and parts[0] == "shipments":
                raise ShipmentNotFound(
                    f"AWB {parts[1]} not found"
                )

            raise ShipmentNotFound(message)

        # 409: Conflict
        if status == 409:
            if method.upper() == "DELETE" and code == "ALREADY_PICKED_UP":
                raise CancellationNotAllowed(message)

            if method.upper() == "DELETE" and not code:
                fallback = (
                    "Shipment cancellation is not allowed"
                    if not raw_message
                    else message
                )
                raise CancellationNotAllowed(fallback)

            raise ConflictError(message)

        # 422: Validation failure
        if status == 422:
            fields = error.get("fields", {})

            field_errors: dict[str, str] = {}

            if isinstance(fields, dict):
                for field, detail in fields.items():
                    if isinstance(field, str) and isinstance(detail, str):
                        field_errors[field] = detail

            raise ValidationFailed(
                message,
                field_errors=field_errors,
            )

        # 429: Rate limiting
        if status == 429:
            retry_after = self._parse_retry_after(response)

            raise RateLimited(
                message,
                retry_after=retry_after,
            )

        # 5xx: Server-side failures
        if 500 <= status < 600:
            raise ServerError(message)

        # Other unsuccessful responses
        raise CourierError(message)



    def _response_data(
        self,
        response: requests.Response,
    ) -> dict[str, Any]:
        """Parse a successful JSON response safely."""

        try:
            data = response.json()

        except ValueError as error:
            raise UnexpectedResponse(
                "Server returned invalid JSON"
            ) from error

        if not isinstance(data, dict):
            raise UnexpectedResponse(
                "Expected a JSON object"
            )

        return data


        

    def close(self) -> None:
        """Release network resources owned by the session."""

        self.session.close()

