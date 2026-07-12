from langchain_core.prompts import ChatPromptTemplate
from backend.llms.extractor import llm

prompt = ChatPromptTemplate.from_template("""
You are a logistics expert.

Determine whether these two invoice numbers refer to the same invoice.

Invoice 1: {invoice1}
Invoice 2: {invoice2}

Reply with ONLY YES or NO.
""")

chain = prompt | llm

def is_same_invoice(invoice1, invoice2):
    response = chain.invoke({
        "invoice1": invoice1,
        "invoice2": invoice2
    })

    return response.content.strip().upper() == "YES"