from core.llm import ask_gemini

response = ask_gemini(
    "Explain what a data analyst does in 2 simple sentences."
)

print(response)