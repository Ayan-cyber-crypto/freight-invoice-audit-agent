from backend.llms.extractor import extract_data
from backend.llms.prompt import contract_prompt
from backend.llms.schemas import ContractSchema

contract_text = """
Contract ID: CTR-2026-001

Carrier Name: BlueLine Logistics Pvt Ltd

Shipper Name: ABC Manufacturing Pvt Ltd

Origin: Chennai

Destination: Bengaluru

Service Type: Full Truck Load

Rate per Kilogram: 12

Minimum Charge: 4500

Fuel Surcharge: 8

GST: 18

Maximum Weight: 1000

Late Delivery Penalty: 1000

Payment Terms: Net 30 Days
"""

result = extract_data(
    contract_text,
    contract_prompt,
    ContractSchema
)

print(result)