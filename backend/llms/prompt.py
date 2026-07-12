from langchain_core.prompts import ChatPromptTemplate

contract_prompt = ChatPromptTemplate.from_template("""
You are a logistics contract analysis expert.

Extract the following information from the carrier contract.

Return ONLY valid JSON.

Fields:
- contract_id
- carrier_name
- shipper_name
- origin
- destination
- service_type
- rate_per_kg
- minimum_charge
- fuel_surcharge
- gst
- maximum_weight
- late_delivery_penalty
- payment_terms

Carrier Contract:

{document_text}
""")

invoice_prompt = ChatPromptTemplate.from_template("""
You are a freight invoice analysis expert.

Extract the following information from the freight invoice.

If a field is missing, return null.

Return ONLY valid JSON.

Fields:
- invoice_number
- invoice_date
- carrier_name
- shipment_id
- origin
- destination
- shipment_weight
- transportation_charge
- fuel_surcharge
- gst
- total_amount
- payment_due

Document:

{document_text}
""")


shipment_prompt = ChatPromptTemplate.from_template("""
You are a shipment record analysis expert.

Extract the following information from the shipment record.

If a field is not present in the document, return null.
Do not guess or invent values.

Return ONLY valid JSON.

Fields:
- shipment_id
- carrier_name
- origin
- destination
- dispatch_date
- delivery_date
- actual_weight
- vehicle_number
- packages
- status
- receiver_name

Document:

{document_text}
""")