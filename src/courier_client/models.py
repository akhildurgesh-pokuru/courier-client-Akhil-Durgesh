from dataclasses import dataclass
from decimal import Decimal
from datetime import date, datetime
from typing import Any


#data classes provides automatic __init__, get set methods
@dataclass
class ShipmentRequest:    #creating shipment request model, send by the user
    order_id : str
    consignee : str
    phone : str
    pincode : str
    weight_g : int
    cod_amount : Decimal

    def to_dict(self) -> dict[str, str | int]:    #convert to python dictionary
        return{
            "order_id": self.order_id,
            "consignee": self.consignee,
            "phone": self.phone,
            "pincode": self.pincode,
            "weight_g": self.weight_g,
            "cod_amount": str(self.cod_amount),
        }


@dataclass
class Shipment:          #creating a shipment response model, returned to user
    awb : str
    status : str
    eta : date

    @classmethod     # binds a method to the class itself rather than to a specific object instance
    def from_dict(cls, data : dict[str,str]) -> "Shipment":    #this method converts dictionary to python object
        return cls(
            awb = data["awb"],
            status = data["status"],
            eta = date.fromisoformat(data["eta"])     #fromisoformat -> the data returned by api is string, so we convert it into python date object
        )


@dataclass
class TrackingEvent:         #Represents one event in shipping journey
    ts: datetime
    location: str
    note: str

    @classmethod
    def from_dict(cls, data: dict[str, str]) -> "TrackingEvent":
        """Convert an event dictionary into a TrackingEvent."""

        return cls(
            ts=datetime.fromisoformat(data["ts"]),
            location=data["location"],
            note=data["note"],
        )


@dataclass
class Tracking:
    """Represents the complete tracking information."""

    awb: str
    status: str
    events: list[TrackingEvent]

    @classmethod
    def from_dict(
        cls,
        data: dict[str, Any],
    ) -> "Tracking":
        """Convert an API response into a Tracking object."""

        events: list[TrackingEvent] = []

        for event_data in data["events"]:
            event = TrackingEvent.from_dict(event_data)
            events.append(event)

        return cls(
            awb=data["awb"],
            status=data["status"],
            events=events,
        )

    @property
    def last_event(self) -> str:
        """Return the latest tracking event."""

        if not self.events:
            return "No tracking events available"

        latest = max(
            self.events,
            key=lambda event: event.ts,
        )

        return f"{latest.note} at {latest.location}"


@dataclass
class Address:            # Represent shipping delivery address
    line1 : str
    city : str
    pincode : str

    def to_dict(self) -> dict[str,str]:
        return{
            "line1": self.line1,
            "city": self.city,
            "pincode": self.pincode,
        }


