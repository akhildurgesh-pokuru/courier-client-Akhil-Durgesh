"""Courier client package."""

from courier_client.client import FastShipClient
from courier_client.errors import CourierError, ShipmentNotFound
from courier_client.models import (
    Shipment,
    ShipmentRequest,
    Tracking,
    TrackingEvent,
)

__all__ = [
    "FastShipClient",
    "Shipment",
    "ShipmentRequest",
    "Tracking",
    "TrackingEvent",
    "CourierError",
    "ShipmentNotFound",
]