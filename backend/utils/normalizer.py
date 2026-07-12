import re

def normalize_invoice_number(invoice_number: str) -> str:
    if invoice_number is None:
        return ""

    invoice_number = invoice_number.upper()
    invoice_number = re.sub(r'[^A-Z0-9]', '', invoice_number)

    return invoice_number