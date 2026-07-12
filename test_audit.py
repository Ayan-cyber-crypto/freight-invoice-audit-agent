from backend.audit.audit_engine import AuditEngine
from backend.llms.schemas import (
    ContractSchema,
    InvoiceSchema,
    ShipmentSchema
)

contract = ContractSchema(
    contract_id="CTR001",
    carrier_name="BlueLine Logistics",
    shipper_name="ABC Manufacturing",
    origin="Chennai",
    destination="Bengaluru",
    service_type="FTL",
    rate_per_kg=12,
    minimum_charge=4500,
    fuel_surcharge=8,
    gst=18,
    maximum_weight=1000,
    late_delivery_penalty=1000,
    payment_terms="Net 30 Days"
)

invoice = InvoiceSchema(
    invoice_number="INV1001",
    invoice_date="05 July 2026",
    carrier_name="BlueLine Logistics",
    shipment_id="SHP001",
    origin="Chennai",
    destination="Bengaluru",
    shipment_weight=520,
    transportation_charge=6240,
    fuel_surcharge=499.2,
    gst=1213.06,
    total_amount=7952.26,
    payment_due="04 August 2026"
)

shipment = ShipmentSchema(
    shipment_id="SHP001",
    carrier_name="BlueLine Logistics",
    origin="Chennai",
    destination="Bengaluru",
    dispatch_date="02 July 2026",
    delivery_date="03 July 2026",
    actual_weight=505,
    vehicle_number="TN09AB1234",
    packages=20,
    status="Delivered",
    receiver_name="Rajesh Kumar"
)

audit = AuditEngine(contract, invoice, shipment)

# print(audit.check_weight())
# print(audit.check_transportation_charge())

results=audit.run_audit()

for result in results:  
  print(result)