
"""Courier client package."""

from courier_client.client import FastShipClient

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
    TrackingEvent,
)

from courier_client.retry import RetryPolicy

__all__ = [
    "FastShipClient",
    "Address",
    "Shipment",
    "ShipmentRequest",
    "Tracking",
    "TrackingEvent",
    "CourierError",
    "BadRequest",
    "AuthenticationError",
    "ShipmentNotFound",
    "ConflictError",
    "CancellationNotAllowed",
    "ValidationFailed",
    "RateLimited",
    "ServerError",
    "UpstreamTimeout",
    "UpstreamUnavailable",
    "UnexpectedResponse",
    "RetryPolicy",
]
