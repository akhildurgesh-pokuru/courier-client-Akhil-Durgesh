
import logging
import math
import os
import time
import re
from uuid import uuid4
from urllib.parse import urlsplit

from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from typing import Any
from collections.abc import Callable, Iterator

import requests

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

from courier_client.retry import RetryPolicy


DEFAULT_BASE_URL = "https://api.fastship.example/v1"

logger = logging.getLogger(__name__)


class FastShipClient:

    def __init__(
        self,
        base_url: str = DEFAULT_BASE_URL,
        token: str | None = None,
        timeout: tuple[float, float] = (3.05, 10),
        retry_policy: RetryPolicy | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> None:

        if token is None:
            token = os.getenv("FASTSHIP_TOKEN")

        if not token or not token.strip():
            raise ValueError("FASTSHIP_TOKEN is required")

        self.base_url = base_url.rstrip("/")
        self.timeout = timeout

        # M07: Configure the retry policy
        self.retry_policy = (
            retry_policy
            if retry_policy is not None
            else RetryPolicy()
        )

        # M07: Inject the sleep function for testing
        self._sleep = sleep

        self.session = requests.Session()  # This session helps reuse network connections and common configurations.

        # storing toekns in session authentication headers
        self.session.headers.update(
            {
                "Authorization": f"Bearer {token}",
                "Accept": "application/json",
                "User-Agent": "courier-client/0.1.0",
            }
        )

    @classmethod
    def from_env(  #This is used to create authenticated client , this class retrieves the base url and calls the constructor
        cls,
        retry_policy: RetryPolicy | None = None,
        sleep: Callable[[float], None] = time.sleep,
    ) -> "FastShipClient":
        """Create a client using environment variables."""

        base_url = os.getenv(
            "FASTSHIP_BASE_URL",
            DEFAULT_BASE_URL,
        )

        # here cls represents the fastshipclient -> cls() or fastshipclient()
        return cls(
            base_url=base_url,
            retry_policy=retry_policy,
            sleep=sleep,
        )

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
        params: dict[str, str | int] | None = None,
    ) -> requests.Response:
        """Send an HTTP request and translate failures."""

        method = method.upper()

        url = f"{self.base_url}/{endpoint.lstrip('/')}"

        # M09: Generate one request ID for the logical request
        request_id = str(uuid4())

        # M07: Combine session headers and request-specific headers
        effective_headers = requests.structures.CaseInsensitiveDict(
            self.session.headers
        )

        effective_headers.update(headers or {})

        # M09: Add request ID to outgoing request headers
        effective_headers["X-Request-ID"] = request_id

        # M07: Check whether the HTTP method allows retries
        # If this GET request fails, am I allowed to send it again?
        method_allows_retry = self.retry_policy.can_retry_method(
            method,
            dict(effective_headers),
        )

        max_attempts = self.retry_policy.max_attempts

        # M07: Execute the request with a maximum of three attempts
        for attempt in range(1, max_attempts + 1):

            can_retry = (
                method_allows_retry
                and attempt < max_attempts
            )

            # M09: Record the starting time of this attempt
            started_at = time.perf_counter()

            try:
                #this is where we initiate http communication
                response = self.session.request(
                    method=method,
                    url=url,
                    json=json,
                    headers=dict(effective_headers),
                    timeout=self.timeout,
                    params=params,
                )

            except requests.exceptions.Timeout as error:

                # first we log the failure
                self._log_request(
                    method=method,
                    endpoint=endpoint,
                    status="Timeout",
                    started_at=started_at,
                    request_id=request_id,
                    attempt=attempt,
                )


                # Since this is attempt 1, can_retry is True.

                # The _wait_before_retry() method calculates a delay using retry.py and
                #  waits approximately 0.5 seconds plus jitter.
                # continue goes to the next iteration
                if can_retry:
                    self._wait_before_retry(attempt)
                    continue

                # if after thirdreqiest attempt fails itraises below error
                raise UpstreamTimeout(
                    "Courier request timed out"
                ) from error

             # if suppose connect is unsuccessful it raises below exception
            except requests.exceptions.ConnectionError as error:

                # creatig the logging response
                self._log_request(
                    method=method,
                    endpoint=endpoint,
                    status="ConnectionError",
                    started_at=started_at,
                    request_id=request_id,
                    attempt=attempt,
                )

                if can_retry:
                    self._wait_before_retry(attempt)
                    continue

                raise UpstreamUnavailable(
                    "Unable to connect to the courier server"
                ) from error

            except requests.exceptions.RequestException as error:

                self._log_request(
                    method=method,
                    endpoint=endpoint,
                    status="RequestException",
                    started_at=started_at,
                    request_id=request_id,
                    attempt=attempt,
                )

                raise UpstreamUnavailable(
                    "Courier HTTP request failed"
                ) from error

            # M07: Display the current request attempt
            self._log_request(
                method=method,
                endpoint=endpoint,
                status=response.status_code,
                started_at=started_at,
                request_id=request_id,
                attempt=attempt,
            )

            # M07: Retry eligible HTTP failures
            # checking weather status code is retryable as we are in connection error exception
            # it takes 2 conditions: Are more attempts allowed and Is this particular HTTP status code retryable
            if (
                can_retry
                and self.retry_policy.is_retryable_status(
                    response.status_code
                )
            ):

                #Some servers provide a response header telling the client how long to wait
                retry_after = self._parse_retry_after(
                    response
                )

                response.close()


                # then we send the requestt again
                self._wait_before_retry(
                    attempt=attempt,
                    retry_after=retry_after,
                )

                continue

            # Centralized HTTP error handling
            # This method checks the received HTTP status and raises the appropriate exception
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

        raise UnexpectedResponse(
            "Request attempts exhausted unexpectedly"
        )

    def _wait_before_retry(
        self,
        attempt: int,
        retry_after: int | None = None,
    ) -> None:
        """Calculate and apply the delay before retrying."""

        # M07: Calculate exponential backoff with jitter
        delay = self.retry_policy.calculate_delay(
            attempt=attempt,
            retry_after=retry_after,
        )

        logger.info(
            "waiting %.2fs before retry",
            delay,
        )

        # Execute the injected sleep function
        self._sleep(delay)

    def create_shipment(  #Book a shipment throught the FastShip API
        self,
        request: ShipmentRequest,
        idempotency_key: str,
    ) -> Shipment:

        if not idempotency_key.strip():
            raise BadRequest("Idempotency key is required")

        response = self._request(
            method="POST",
            endpoint="/shipments",
            json=request.to_dict(),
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
                "Invalid shipment response"
            ) from error

    def track(self, awb: str) -> Tracking:
        """Retrieve tracking information for a shipment."""

        # Step 1: Send the GET request
        response = self._request(
            method="GET",
            endpoint=f"/shipments/{awb}",
            expected_status=200,
        )

        data = self._response_data(response)

        try:
            return Tracking.from_dict(data)

        except (
            KeyError,
            ValueError,
            TypeError,
            AttributeError,
        ) as error:
            raise UnexpectedResponse(
                "Invalid tracking response"
            ) from error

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

    def update_address(  #update the addres if the courier
        self,
        awb: str,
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

        except (KeyError, ValueError, TypeError) as error:
            raise UnexpectedResponse(
                "Invalid shipment response"
            ) from error

    def cancel(
        self,
        awb: str,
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

        # Handle Retry-After expressed in seconds
        try:
            seconds = int(value)

            return max(0, seconds)

        except ValueError:
            pass

        # M07: Handle Retry-After expressed as an HTTP date
        try:
            retry_time = parsedate_to_datetime(value)

            if retry_time.tzinfo is None:
                retry_time = retry_time.replace(
                    tzinfo=timezone.utc
                )

            now = datetime.now(timezone.utc)

            seconds_remaining = (
                retry_time - now
            ).total_seconds()

            return max(
                0,
                math.ceil(seconds_remaining),
            )

        except (ValueError, TypeError, OverflowError):
            return None

    def _raise_for_error(  #this function is used to receive response and check weather it is success or failure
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
            message = (
                f"HTTP {status}: "
                f"{response.reason or 'Request failed'}"
            )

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

            if (
                method.upper() == "DELETE"
                and code == "ALREADY_PICKED_UP"
            ):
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

                    if (
                        isinstance(field, str)
                        and isinstance(detail, str)
                    ):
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

    def iter_shipments(            #Added the pagination feature, where we access the data in the form of pages rather than entire data in one page
        self,
        status: str | None = None,
        page_size: int = 100,
    ) -> Iterator[Shipment]:
        """Retrieve shipments lazily using pagination."""

        # Validate the page size before sending the request
        if page_size <= 0:
            raise BadRequest(
                "page_size must be greater than zero"
            )

        # Start pagination from the first page
        page: int | None = 1

        # Continue until the server returns next_page as null
        while page is not None:

            # Prepare the query parameters
            params: dict[str, str | int] = {
                "page": page,
                "page_size": page_size,
            }

            # Add the status filter only when it is provided
            if status is not None:
                params["status"] = status

            # Retrieve the current page
            response = self._request(
                method="GET",
                endpoint="/shipments",
                params=params,
                expected_status=200,
            )

            # Convert the JSON response into a dictionary
            data = self._response_data(response)

            # Extract the shipment list
            items = data.get("items")

            if not isinstance(items, list):
                raise UnexpectedResponse(
                    "Expected a list of shipment items"
                )

            # Retrieve the next page provided by the server
            if "next_page" not in data:
                raise UnexpectedResponse(
                    "Missing next_page in response"
                )

            next_page = data["next_page"]

            if next_page is not None and (
                type(next_page) is not int
                or next_page <= page
            ):
                raise UnexpectedResponse(
                    "Invalid next_page value"
                )

            # Convert each dictionary into a Shipment object
            for item in items:

                try:
                    # converts dictionary into shipment object
                    shipment = Shipment.from_dict(item)

                except (
                    KeyError,
                    ValueError,
                    TypeError,
                    AttributeError,
                ) as error:

                    raise UnexpectedResponse(
                        "Invalid shipment in page response"
                    ) from error

                # Return one shipment and pause execution
                yield shipment

            # Move to the next page
            page = next_page

    def _safe_log_path(
        self,
        endpoint: str,
    ) -> str:
        """Prepare a request path for safe logging."""

        path = urlsplit(endpoint).path

        token = self.session.headers.get(
            "Authorization",
            "",
        ).removeprefix("Bearer ")

        if token:
            path = path.replace(token, "********")

        path = re.sub(
            r"(?<!\d)\d{10,}(?!\d)",
            "********",
            path,
        )

        return path

    def _log_request(
        self,
        method: str,
        endpoint: str,
        status: int | str,
        started_at: float,
        request_id: str,
        attempt: int,
    ) -> None:
        """Log safe diagnostic information for an HTTP attempt."""

        duration_ms = (
            time.perf_counter() - started_at
        ) * 1000

        logger.info(
            "method=%s path=%s status=%s "
            "duration_ms=%.2f request_id=%s attempt=%d",
            method,
            self._safe_log_path(endpoint),
            status,
            duration_ms,
            request_id,
            attempt,
        )

    def close(self) -> None:
        """Release network resources owned by the session."""

        self.session.close()
