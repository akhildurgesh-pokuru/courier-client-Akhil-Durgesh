
"""Custom exceptions for the courier client."""


class CourierError(Exception):
    """Base exception for all courier-related errors."""


class BadRequest(CourierError):
    """Raised when the server receives an invalid request."""


class AuthenticationError(CourierError):
    """Raised when authentication or authorization fails."""


class ShipmentNotFound(CourierError):
    """Raised when the requested shipment does not exist."""


class ConflictError(CourierError):
    """Raised when an operation conflicts with shipment state."""


class CancellationNotAllowed(ConflictError):
    """Raised when a shipment cannot be cancelled."""


class ValidationFailed(CourierError):
    """Raised when shipment data fails server validation."""

    def __init__(
        self,
        message: str,
        field_errors: dict[str, str] | None = None,
    ) -> None:
        self.field_errors = field_errors or {}

        details = "; ".join(
            f"{field}: {error}"
            for field, error in self.field_errors.items()
        )

        super().__init__(details or message)


class RateLimited(CourierError):
    """Raised when the API request limit is exceeded."""

    def __init__(
        self,
        message: str,
        retry_after: int | None = None,
    ) -> None:
        self.retry_after = retry_after

        if retry_after is not None:
            message = f"{message}, retry after {retry_after}s"

        super().__init__(message)


class ServerError(CourierError):
    """Raised when the courier server experiences a failure."""


class UpstreamTimeout(CourierError):
    """Raised when the courier request times out."""


class UpstreamUnavailable(CourierError):
    """Raised when communication with the courier fails."""


class UnexpectedResponse(CourierError):
    """Raised when the API returns an unexpected response."""
