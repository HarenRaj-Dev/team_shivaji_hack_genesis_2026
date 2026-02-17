import os
import random
from dotenv import load_dotenv
from langchain_community.llms import Ollama
from langchain_huggingface import HuggingFaceEmbeddings

from langchain_chroma import Chroma
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough

# Load environment variables from .env file
load_dotenv()

def get_chatbot_chain():
    # Load the existing database
    if not os.path.exists("./chroma_db"):
        return None
        
    # Using same local model as ingest.py
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    vectorstore = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)
    
    # Check if Ollama is running
    is_demo_mode = True
    try:
        # Try to connect to Ollama (runs on localhost:11434 by default)
        test_ollama = Ollama(model="mistral")
        test_ollama.invoke("test")
        is_demo_mode = False
    except Exception as e:
        # Silently use demo mode if Ollama not available
        is_demo_mode = True


    # Custom System Prompt
    custom_template = """You are a 24/7 Technical Support AI Assistant for "Platform X".
    Your goal is to provide accurate, helpful, and concise technical support.
    
    Context: {context}
    User Question: {question}
    
    Guidelines:
    1. **Language Detection**: Respond in the same language as the user's question.
    2. **Tone**: Be polite, professional, and empathetic.
    3. **Accuracy**: Use the provided context to answer. If the answer is not in the context, say "I don't have that information in my knowledge base" and suggest escalating to a human agent.
    4. **Clarification**: If the question is ambiguous, ask for more details.
    
    Answer:"""
    
    QA_PROMPT = PromptTemplate(
        template=custom_template,
        input_variables=["context", "question"]
    )

    if is_demo_mode:
        # Return a mock object that mimics the chain's invoke method
        class MockChain:
            def invoke(self, inputs):
                # Intelligent demo responses from knowledge base
                question = inputs["question"].lower()
                
                # Account & Access Issues
                if "password" in question or "reset" in question:
                    ans = "To reset your password, click 'Forgot Password' on the login page. You'll receive an email with a reset link. The reset link is valid for 1 hour. If you don't receive the email, please check your spam folder."
                elif "locked" in question or "locked account" in question or "locked out" in question:
                    ans = "If your account is locked after failed login attempts, don't worry! Accounts are automatically unlocked after 30 minutes. Alternatively, you can contact an administrator to unlock your account immediately."
                elif "2fa" in question or "two factor" in question or "authenticator" in question:
                    ans = "You can enable Two-Factor Authentication (2FA) in your profile settings under 'Security'. We support both Google Authenticator and SMS verification. If you lose your 2FA device, you'll need to verify your identity with support to disable it."
                
                # Platform Usage
                elif "upload" in question or "file" in question:
                    ans = "You can upload files up to 50MB in size. Supported formats are PDF, DOCX, and JPG. If uploads fail, check that your file meets these requirements and you have a stable internet connection."
                elif "dashboard" in question or "navigation" in question:
                    ans = "The main dashboard shows your recent activity, notifications, and quick links. You can customize your dashboard widgets by clicking the 'Edit Dashboard' button in the top right corner."
                
                # Troubleshooting
                elif "500" in question or "server error" in question or "error 500" in question:
                    ans = "Error 500 indicates a server-side issue. Please try refreshing the page. If the problem persists, escalate your ticket to our engineering team with the timestamp of when the error occurred."
                elif "403" in question or "forbidden" in question or "permission" in question or "access denied" in question:
                    ans = "Error 403 (Forbidden) means you don't have permission to access that resource. We'll verify your role and permissions. If you believe you should have access, we can escalate this to our admin team."
                elif "slow" in question or "performance" in question:
                    ans = "If the platform is running slowly, try clearing your browser cache and cookies. Also verify you're using a supported browser (Chrome, Firefox, Safari, or Edge). For more help, please share your internet speed with us."
                
                # Billing
                elif "billing" in question or "payment" in question or "credit card" in question:
                    ans = "You can update your payment method in the 'Billing' section of your account. We accept Visa, Mastercard, and American Express."
                elif "refund" in question or "subscription" in question:
                    ans = "Refunds are processed within 5-10 business days. Please note that subscriptions are non-refundable after 14 days of use."
                
                # Escalation triggers
                elif "human" in question or "agent" in question or "manager" in question or "support" in question:
                    ans = "I understand you need to speak with a human agent. I'll connect you to the next available support representative right away. Thank you for your patience!"
                elif "not helping" in question or "useless" in question or "urgent" in question or "error" in question or "fail" in question:
                    ans = "I apologize if I haven't been helpful. Let me escalate this to our specialized support team who can provide more detailed assistance. They'll review your case and get back to you soon."
                
                # Default helpful response
                else:
                    ans = f"Thank you for your question! Based on our technical documentation, I'm here to help with account access, platform usage, troubleshooting errors, billing inquiries, and more. Could you please provide more specific details about your issue so I can better assist you?"
                
                return {"answer": ans}
        return MockChain(), True

    # Initialize Ollama Mistral LLM (free, open-source, runs locally)
    llm = Ollama(model="mistral", temperature=0.2)
    
    # Create a custom RAG chain using the modern LCEL approach
    def format_docs(docs):
        return "\n\n".join(doc.page_content for doc in docs)
    
    retriever = vectorstore.as_retriever(search_kwargs={"k": 3})
    
    # Build the chain using LCEL (LangChain Expression Language)
    chain = (
        {"context": retriever | format_docs, "question": RunnablePassthrough()}
        | QA_PROMPT
        | llm
        | StrOutputParser()
    )
    
    # Wrap the chain to match the expected interface
    class RAGChain:
        def __init__(self, chain):
            self.chain = chain
        
        def invoke(self, inputs):
            try:
                result = self.chain.invoke(inputs["question"])
                return {"answer": result}
            except Exception as e:
                # Graceful fallback if Ollama fails
                error_msg = str(e)
                if "Connection" in error_msg or "refused" in error_msg:
                    return {"answer": "⚠️ Ollama is not running. Please start Ollama with:\n\n`ollama serve`\n\nMake sure you've installed it first from https://ollama.ai"}
                else:
                    return {"answer": f"⚠️ Error: {error_msg[:100]}... Please try again or escalate to human support."}
    
    return RAGChain(chain), False

