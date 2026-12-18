
from langchain_config import llm_chain

# Test query
query = "What are the latest developments in artificial intelligence?"

# Generate research suggestions
response = llm_chain.invoke({"query": query})

print("\nResearch Suggestions:\n")
print(response)
