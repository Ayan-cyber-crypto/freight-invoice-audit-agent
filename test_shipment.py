from backend.llms.extractor import extract_data
from backend.llms.prompt import shipment_prompt
from backend.llms.schemas import ShipmentSchema

shipment_text = """
Shipment ID: SHP-2026-501

Carrier Name: BlueLine Logistics Pvt Ltd

Origin: Chennai

Destination: Bengaluru

Dispatch Date: 02 July 2026

Delivery Date: 03 July 2026

Actual Weight: 505

Vehicle Number: TN09AB1234

Packages: 20

Status: Delivered

Receiver Name: Rajesh Kumar
"""

result = extract_data(
    shipment_text,
    shipment_prompt,
    ShipmentSchema
)

print(result)