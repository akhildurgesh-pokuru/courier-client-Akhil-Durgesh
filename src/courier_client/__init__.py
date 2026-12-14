"""Courier client package."""

from courier_client.client import FastShipClient
from courier_client.models import Shipment,ShipmentRequest

__all__ = [
    "FastShipClient",
    "Shipment",
    "ShipmentRequest"
    ]