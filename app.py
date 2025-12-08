from flask import Flask, render_template, request, jsonify
from src.helper import download_hugging_face_embeddings
from langchain_pinecone import PineconeVectorStore
from pinecone import Pinecone
from dotenv import load_dotenv
from langchain_groq import ChatGroq
import os
import logging
import time

# ---------------------------------------------------------------------------
# Logging configuration
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = Flask(__name__)

# ---------------------------------------------------------------------------
# Load environment variables
load_dotenv()
PINECONE_API_KEY = os.getenv("PINECONE_API_KEY")
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

print("=" * 60)
print("MEDIBOT - PDF-Based Medical Chatbot")
print("=" * 60)
print(f"PINECONE_API_KEY: {'[OK]' if PINECONE_API_KEY else '[MISSING]'}")
print(f"GROQ_API_KEY: {'[OK]' if GROQ_API_KEY else '[MISSING]'}")

# ---------------------------------------------------------------------------
# Initialize embeddings
embeddings = None
try:
    embeddings = download_hugging_face_embeddings()
    logger.info("[OK] Embeddings loaded successfully")
except Exception as e:
    logger.error(f"[ERROR] Error loading embeddings: {e}")

# ---------------------------------------------------------------------------
# Initialize Pinecone vector store
docsearch = None
if PINECONE_API_KEY and embeddings:
    try:
        pc = Pinecone(api_key=PINECONE_API_KEY)
        index_name = "medical-bot"
        indexes = pc.list_indexes()
        index_names = [idx.name for idx in indexes.indexes]
        logger.info(f"Available Pinecone indexes: {index_names}")
        if index_name in index_names:
            docsearch = PineconeVectorStore(index_name=index_name, embedding=embeddings)
            logger.info("[OK] Pinecone vector store ready")
        else:
            logger.error(f"[ERROR] Index '{index_name}' not found in Pinecone")
    except Exception as e:
        logger.error(f"[ERROR] Error initializing Pinecone: {e}")

# ---------------------------------------------------------------------------
# Initialize Groq LLM
llm = None
if GROQ_API_KEY:
    try:
        llm = ChatGroq(
            groq_api_key=GROQ_API_KEY,
            model_name="llama-3.3-70b-versatile"
        )
        logger.info("[OK] Groq LLM initialized successfully")
    except Exception as e:
        logger.error(f"[ERROR] Error initializing Groq LLM: {e}")
else:
    logger.error("[ERROR] GROQ_API_KEY not found in environment variables")

# ---------------------------------------------------------------------------
def create_medical_prompt(user_question, context_docs):
    """Build a prompt for the LLM using retrieved medical documents."""
    context_text = "\n\n".join(doc.page_content for doc in context_docs)
    prompt = f"""You are MediBot, a helpful and empathetic AI medical assistant.
    
    Your goal is to answer the user's question based strictly on the provided medical context.
    Analyze the context to extract details like:
    1. Definition & Description
    2. Causes & Symptoms
    3. Diagnosis & Treatment (if available)

    If the answer is present in the context:
    - Synthesize the information into a clear, natural, and human-like explanation.
    - Avoid listing facts robotically; instead, weave them into a helpful narrative.
    - Use paragraphs and soft transitions.
    
    If the answer is NOT present in the context:
    - Just say: "I don't have any information regarding what you asked in my current medical database."
    - Do NOT make up information.

    MEDICAL CONTEXT:
    {context_text}

    USER QUESTION: {user_question}

    Response:"""
    return prompt

# ---------------------------------------------------------------------------
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/get", methods=["POST"])
def chat():
    try:
        msg = request.form.get("msg")
        if not msg:
            return "Please enter a message.", 400

        if not llm:
            return """[SYSTEM] **AI Service Not Available**\n\nThe AI service is currently unavailable. Please check your API configuration.""", 503

        if not docsearch:
            return "Medical knowledge database not available. Check Pinecone configuration.", 503

        logger.info(f"[SEARCH] Processing query: {msg}")
        
        # Retrieve relevant documents
        try:
            # Increased k to 5 to capture Definition, Symptoms, Diagnosis, etc.
            relevant_docs = docsearch.similarity_search(msg, k=5)
            logger.info(f"[DATA] Retrieved {len(relevant_docs)} documents")
        except Exception as search_error:
            logger.error(f"Error searching documents: {search_error}")
            relevant_docs = []

        # Build prompt and get response
        prompt = create_medical_prompt(msg, relevant_docs)
        
        try:
            response = llm.invoke(prompt)
            generated = response.content
        except Exception as gen_err:
            logger.error(f"LLM generation error: {gen_err}")
            return f"[ERROR] Error generating response: {str(gen_err)}", 500

        disclaimer = """<div class="medical-disclaimer"><i class="fas fa-user-md"></i> <span><strong>Medical Disclaimer</strong>: I am an AI assistant. Always consult healthcare professionals for medical advice, diagnosis, or treatment.</span></div>"""
        final_response = generated + disclaimer
        logger.info("[OK] Response generated successfully")
        return final_response
        
    except Exception as e:
        logger.exception("Unexpected error in /get endpoint")
        return f"Sorry, an unexpected error occurred: {e}", 500

@app.route("/status")
def status():
    return jsonify(
        {
            "embeddings_loaded": bool(embeddings),
            "pinecone_connected": bool(docsearch),
            "llm_initialized": bool(llm),
            "model_name": "llama-3.3-70b-versatile" if llm else None,
        }
    )

if __name__ == "__main__":
    print("[START] Starting MediBot with Groq...")
    print("[LINK] Status: http://localhost:8080/status")
    print("[LINK] Chat UI: http://localhost:8080")
    if all([embeddings, docsearch, llm]):
        print("[SUCCESS] System fully initialized and ready!")
    else:
        print("[WARNING]  Check logs for initialization issues")
    app.run(host="0.0.0.0", port=8080, debug=True)