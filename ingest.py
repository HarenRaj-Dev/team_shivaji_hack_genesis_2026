import os
from langchain_community.document_loaders import PyPDFLoader, DirectoryLoader, TextLoader
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import CharacterTextSplitter
from langchain_chroma import Chroma
from dotenv import load_dotenv

load_dotenv()

def build_vector_db():
    # 1. Load documents from the /docs folder
    if not os.path.exists('./docs'):
        os.makedirs('./docs')
        
    pdf_loader = DirectoryLoader('./docs/', glob="./*.pdf", loader_cls=PyPDFLoader)
    txt_loader = DirectoryLoader('./docs/', glob="./*.txt", loader_cls=TextLoader)
    
    documents = pdf_loader.load() + txt_loader.load()
    if not documents:
        print("⚠️ No documents found in ./docs/")
        return

    # 2. Split text into manageable chunks
    text_splitter = CharacterTextSplitter(chunk_size=1000, chunk_overlap=100)
    docs = text_splitter.split_documents(documents)

    # 3. Create Vector Store (ChromaDB)
    # Using a local embedding model (free, no API key required)
    embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
    
    # Robustly clear existing db if possible
    if os.path.exists("./chroma_db"):
        import shutil
        try:
            shutil.rmtree("./chroma_db", ignore_errors=True)
        except Exception:
            pass
        
    vectorstore = Chroma.from_documents(

        documents=docs, 
        embedding=embeddings, 
        persist_directory="./chroma_db"
    )
    print("✅ Knowledge base built and saved to ./chroma_db using local embeddings!")


if __name__ == "__main__":
    build_vector_db()