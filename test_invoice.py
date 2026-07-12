from backend.llms.extractor import extract_data
from backend.llms.prompt import invoice_prompt
from backend.llms.schemas import InvoiceSchema

invoice_text = """
Invoice Number: INV-2026-1001

Invoice Date: 05 July 2026

Carrier Name: BlueLine Logistics Pvt Ltd

Shipment ID: SHP-2026-501

Origin: Chennai

Destination: Bengaluru

Shipment Weight: 520

Transportation Charge: 6240

Fuel Surcharge: 499.20

GST: 1213.06

Total Amount: 7952.26

Payment Due: 04 August 2026
"""

result = extract_data(
    invoice_text,
    invoice_prompt,
    InvoiceSchema
)

print(result)