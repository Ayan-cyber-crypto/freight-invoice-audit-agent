from backend.llms.extractor import contract_chain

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

result = contract_chain.invoke(
    {
        "contract_text": contract_text
    }
)

print(result)