from dataclasses import dataclass
from decimal import Decimal
from datetime import date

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

    @classmethod
    def from_dict(cls, data : dict[str,str]) -> "Shipment":    #this method converts dictionary to python object
        return cls(
            awb = data["awb"],
            status = data["status"],
            eta = date.fromisoformat(data["eta"])     #fromisoformat -> the data returned by api is string, so we convert it into python date object
        )
    
