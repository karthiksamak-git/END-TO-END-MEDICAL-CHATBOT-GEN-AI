<picture><img src=".github/cover.svg" width="100%" alt="Reference chatbot"></picture>

**Medical reference chatbot** is a retrieval experiment for exploring PDF passages. Flask receives a question, Pinecone retrieves related text and Groq generates a response from that context.

[Ingestion](store_index.py) · [Text processing](src/helper.py) · [Flask routes](app.py) · [Prompt module](src/prompt.py)

> This is a demonstration with unverified generated responses. Keep patient information and confidential records out of the application.

## How retrieval works

| Stage | Implementation |
| --- | --- |
| Read | Load PDF documents from `Data/` and split text into 500-character chunks with a 20-character overlap. |
| Embed | Use `all-MiniLM-L6-v2` to produce 384-dimensional vectors. |
| Index | Write the chunks and vectors to the Pinecone index named `medical-bot`. |
| Retrieve | Search for five similar chunks and provide them to the answer generator. |

## Local setup

Use an isolated Python environment and a test Pinecone project. The indexing script writes document text to an external service. Use only documents you have permission to process and upload.

```sh
python -m venv .venv
```

Activate the environment with `source .venv/bin/activate` or `.\.venv\Scripts\Activate.ps1` in PowerShell. Then install the [dependencies](requirements.txt).

```sh
python -m pip install -r requirements.txt
```

Set `PINECONE_API_KEY` and `GROQ_API_KEY` in the local process environment. Verify that the configured index belongs to the test project. Run `python store_index.py` only when preparing a new index with approved documents. Repeated ingestion can duplicate records.

Start the local server with `python -m flask --app app run --host 127.0.0.1 --port 8080`. Open `http://127.0.0.1:8080/`.

## Check the integration

Inspect `GET /status`, then submit a question using the form. The browser sends a `msg` field to `POST /get`. Compare the reply to an original passage and test an unrelated question. Check the index name and vector dimensions if retrieval is empty.

## Interface examples

![Home screen](https://github.com/user-attachments/assets/8992793b-c9ea-4708-8e96-a063cf9cdbf9)

![Question and generated answer](https://github.com/user-attachments/assets/3fb26791-0ffc-483d-8a6e-9d54c03ef33b)

![Out-of-scope question](https://github.com/user-attachments/assets/b0471abc-0f7b-40f5-8bb6-31f319713720)
