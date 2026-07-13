# ingest.py
import pandas as pd
from langchain_community.vectorstores import Chroma
from langchain_google_genai import GoogleGenAIEmbeddings
from langchain_core.documents import Document

# Load the dataset
df = pd.read_csv("schemes.csv")

documents = []
for idx, row in df.iterrows():
    # Construct a complete semantic text blob for each scheme
    text_content = f"Scheme Name: {row['scheme_name']}\nCategory: {row['schemeCategory']}\nDetails: {row['details']}\nEligibility Criteria: {row['eligibility']}"
    
    # Keep metadata for hard-filtering later
    metadata = {"source_id": idx, "name": str(row['scheme_name'])}
    documents.append(Document(page_content=text_content, metadata=metadata))

# Generate embeddings and store locally in ChromaDB
embeddings = GoogleGenAIEmbeddings(model="models/embedding-001")
vector_store = Chroma.from_documents(documents, embeddings, persist_directory="./chroma_db")
print("Vector database successfully initialized!")