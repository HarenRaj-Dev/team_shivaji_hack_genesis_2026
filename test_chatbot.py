import os
import sys
from chatbot_engine import get_chatbot_chain
from langchain_community.vectorstores import Chroma
from langchain_openai import OpenAIEmbeddings

# Simple test script
def test_chatbot():
    print("🤖 Testing Chatbot Initialization...")
    
    # Check if Vector DB exists
    if not os.path.exists("./chroma_db"):
        print("❌ Error: 'chroma_db' directory not found. Please run 'ingest.py' first.")
        return

    try:
        result = get_chatbot_chain()
        if result:
            chain, is_demo = result
            print("✅ Chatbot Chain Initialized Successfully!")
            
            # Test a query
            query = "How do I reset my password?"
            print(f"❓ Query: {query}")
            
            # Note: This will make a real API call if the key is valid.
            try:
                response = chain.invoke({"question": query})
                print(f"💡 Answer: {response['answer']}")
                print("✅ End-to-End Test Passed!")
            except Exception as e:
                print(f"⚠️  API Call Failed (Expected if key is invalid): {e}")
        else:
            print("❌ Failed to initialize chain (get_chatbot_chain returned None).")
            
    except Exception as e:
        print(f"❌ Critical Error during initialization: {e}")

if __name__ == "__main__":
    test_chatbot()
