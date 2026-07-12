from pydantic import BaseModel
from typing import Optional


class ContractSchema(BaseModel):
    contract_id: Optional[str] = None
    carrier_name: Optional[str] = None
    shipper_name: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    service_type: Optional[str] = None
    rate_per_kg: Optional[float] = None
    minimum_charge: Optional[float] = None
    fuel_surcharge: Optional[float] = None
    gst: Optional[float] = None
    maximum_weight: Optional[float] = None
    late_delivery_penalty: Optional[float] = None
    payment_terms: Optional[str] = None
    expected_delivery_days: Optional[int] = None


class InvoiceSchema(BaseModel):
    invoice_number: Optional[str] = None
    invoice_date: Optional[str] = None
    carrier_name: Optional[str] = None
    shipment_id: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    shipment_weight: Optional[float] = None
    transportation_charge: Optional[float] = None
    fuel_surcharge: Optional[float] = None
    gst: Optional[float] = None
    total_amount: Optional[float] = None
    payment_due: Optional[str] = None
    late_delivery_penalty: Optional[float] = None


class ShipmentSchema(BaseModel):
    shipment_id: Optional[str] = None
    carrier_name: Optional[str] = None
    origin: Optional[str] = None
    destination: Optional[str] = None
    dispatch_date: Optional[str] = None
    delivery_date: Optional[str] = None
    actual_weight: Optional[float] = None
    vehicle_number: Optional[str] = None
    packages: Optional[int] = None
    status: Optional[str] = None
    receiver_name: Optional[str] = None