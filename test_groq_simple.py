from llm.groq_client import get_llm

try:
    llm = get_llm()
    response = llm.invoke("Hello, this is a test message")
    print("✅ Groq API is working!")
    print("Response:", response.content)
except Exception as e:
    print("❌ Groq API Error:", str(e))