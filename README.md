# End-to-End Medical Chatbot

This is a medical chatbot application built with Flask, LangChain, Pinecone, and Groq.

## Prerequisites

- Python 3.8 or higher
- Git

## Setup Instructions

1.  **Clone the repository** (or open the project folder in your IDE).

2.  **Create a virtual environment** (Recommended):
    ```bash
    python -m venv .venv
    ```
    - **Windows**: `.venv\Scripts\activate`
    - **Mac/Linux**: `source .venv/bin/activate`

3.  **Install dependencies**:
    ```bash
    pip install -r requirements.txt
    ```

4.  **Environment Configuration**:
    - Create a `.env` file in the root directory.
    - Add your API keys:
      ```env
      PINECONE_API_KEY=your_pinecone_api_key
      GROQ_API_KEY=your_groq_api_key
      ```

5.  **Run the Application**:
    ```bash
    python app.py
    ```

6.  **Access the Chatbot**:
    - Open your browser and go to [http://localhost:8080](http://localhost:8080).
