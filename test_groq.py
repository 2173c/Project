from langchain_groq import ChatGroq

API_KEY = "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"

llm = ChatGroq(
    groq_api_key=API_KEY,
    model_name="llama3-70b-8192"   # ✅ UPDATED MODEL
)

response = llm.invoke("Hello")
print(response.content)