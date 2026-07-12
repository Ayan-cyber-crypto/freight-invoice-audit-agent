from backend.llms.extractor import llm

result=llm.invoke("Explain fine tuning in 2 to 3 lines in simple words")

print(result.content  )