from langchain_core.prompts import ChatPromptTemplate
from backend.llms.extractor import llm
from backend.rag.retriever import retrieve_contract_clauses

# prompt = ChatPromptTemplate.from_template("""
# You are a senior Freight Invoice Audit Expert.

# Your job is to explain the audit result.

# Audit Rule:
# {rule}

# Audit Status:
# {status}

# Expected Value:
# {expected}

# Actual Value:
# {actual}

# Difference:
# {difference}

# Relevant Contract Clause:
# {contract_clause}

# Instructions:

# 1. Your explanation MUST agree with the audit status.

# 2. If status is PASSED:
#    - Explain why the invoice satisfies the contract.
#    - Mention the matching values.

# 3. If status is FAILED:
#    - Explain exactly why it failed.
#    - Mention the expected value.
#    - Mention the actual value.
#    - Mention the difference.
#    - Mention which contract clause is violated.

# 4. If status is SKIPPED:
#    - Explain that required information is missing.

# 5. Never say "passed" when the status is FAILED.

# 6. Never say "failed" when the status is PASSED.

# Write the explanation in 3-5 simple business sentences.
# """)

prompt = ChatPromptTemplate.from_template("""
You are a Freight Invoice Audit Assistant.

Your task is ONLY to explain the audit result.

Audit Rule:
{rule}

Status:
{status}

Reason:
{reason}

Expected Value:
{expected}

Actual Value:
{actual}

Difference:
{difference}

Relevant Contract Clause:
{contract_clause}

Instructions:

1. Explain ONLY using the information provided above.
2. Do NOT calculate any values.
3. Do NOT invent numbers.
4. Do NOT invent contract clauses.
5. Do NOT mention any information that is not provided.
6. If the status is PASSED, explain why it passed.
7. If the status is FAILED, explain why it failed using the given reason.
8. If the status is SKIPPED, explain that the required information is unavailable.
9. Keep the explanation to 2–3 business-friendly sentences.
10. If the contract clause is empty or irrelevant, do not mention it.

Return only the explanation.
""")

chain = prompt | llm


def explain_audit(result):

    # Skip explanation for passed rules
    if result["status"] == "PASSED":
        return "Audit passed successfully."

    documents = retrieve_contract_clauses(result["rule"])

    contract_clause = "\n\n".join(
        doc.page_content
        for doc in documents
    )

    response = chain.invoke(
    {
        "rule": result["rule"],
        "status": result["status"],
        "reason": result.get("message"), 
        "expected": result.get("expected"),
        "actual": result.get("actual"),
        "difference": result.get("difference"),
        "contract_clause": contract_clause
    }
    )

    return response.content