# engine.py
from pydantic import BaseModel, Field
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI, GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Chroma

# Define the user profile structure our parser agent must extract
class UserProfile(BaseModel):
    state: str = Field(description="State of residence in India.")
    annual_income: int = Field(description="Annual family income in INR as an integer.")
    occupation: str = Field(description="Current profile state (e.g., Student, Farmer, Disabled).")

# Corrected class initializations
llm = ChatGoogleGenerativeAI(model="gemini-1.5-flash", temperature=0.1)
embeddings = GoogleGenerativeAIEmbeddings(model="models/embedding-001")
vector_store = Chroma(persist_directory="./chroma_db", embedding_function=embeddings)

def run_agentic_recommendation(user_message: str, history: str):
    # Agent Step 1: Parse structural values out of conversation text
    parser_prompt = ChatPromptTemplate.from_template(
        "Extract core user attributes from this context conversation history:\n\n{history}\nLatest message: {msg}"
    )
    parsing_engine = parser_prompt | llm.with_structured_output(UserProfile)
    profile = parsing_engine.invoke({"history": history, "msg": user_message})

    # Agent Step 2: Retrieve candidate matches from RAG knowledge base
    retriever = vector_store.as_retriever(search_kwargs={"k": 4})
    matched_docs = retriever.invoke(user_message)
    context_data = "\n\n".join([d.page_content for d in matched_docs])

    # Agent Step 3: Evaluate criteria and compile structural output
    evaluator_prompt = ChatPromptTemplate.from_template("""
    You are an expert Government Verification Agent. Compare the Citizen profile parameters with the Official Scheme Documents context text.
    
    Citizen Profile:
    - State: {state}
    - Income: Rs. {income}
    - Occupation: {occupation}
    
    Official Scheme Documents:
    {context}
    
    Output a detailed response listing only the schemes they qualify for. Explain the exact reasoning why they fit, or why they were excluded.
    """)
    
    evaluator = evaluator_prompt | llm
    result = evaluator.invoke({
        "state": profile.state, 
        "income": profile.annual_income,
        "occupation": profile.occupation, 
        "context": context_data
    })
    
    return result.content