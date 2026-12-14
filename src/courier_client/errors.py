"""Custom exceptions for the courier client."""


class CourierError(Exception):
    """Base exception for all courier-related errors."""


class ShipmentNotFound(CourierError):
    """Raised when the requested shipment does not exist."""