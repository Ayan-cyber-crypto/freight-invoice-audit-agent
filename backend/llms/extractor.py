from langchain_ollama import ChatOllama

from backend.llms.prompt import (
    contract_prompt,
    invoice_prompt,
    shipment_prompt
)

from backend.llms.schemas import (
    ContractSchema,
    InvoiceSchema,
    ShipmentSchema
)

# Local LLM running through Ollama
llm = ChatOllama(
    model="qwen2.5:1.5b",
    temperature=0.5
)


def extract_data(document_text, prompt, schema):
    """
    Generic function to extract structured data
    from any logistics document.
    """

    structured_llm = llm.with_structured_output(schema)

    chain = prompt | structured_llm

    result = chain.invoke(
        {
            "document_text": document_text
        }
    )

    return result


def extract_contract(document_text):
    return extract_data(
        document_text=document_text,
        prompt=contract_prompt,
        schema=ContractSchema
    )


def extract_invoice(document_text):
    return extract_data(
        document_text=document_text,
        prompt=invoice_prompt,
        schema=InvoiceSchema
    )


def extract_shipment(document_text):
    return extract_data(
        document_text=document_text,
        prompt=shipment_prompt,
        schema=ShipmentSchema
    )