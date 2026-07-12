from backend.parser.pdf_parser import extract_text_from_pdf

text = extract_text_from_pdf("uploads/contracts/contract.pdf")

print(text)