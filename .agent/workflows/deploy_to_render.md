---
description: Deploy the Medical Chatbot to Render.com
---
# Deploying to Render.com

Render is a cloud platform that allows you to easily deploy web applications.

## Prerequisites

1.  **GitHub Account**: Ensure you have a GitHub account.
2.  **Render Account**: Sign up at [dashboard.render.com](https://dashboard.render.com).

## Steps

1.  **Push to GitHub**:
    - Ensure your latest code (including `Procfile` and updated `requirements.txt`) is pushed to your GitHub repository.
    ```bash
    git add .
    git commit -m "Prepare for deployment"
    git push origin main
    ```

2.  **Create New Web Service on Render**:
    - Go to your Render Dashboard.
    - Click **New +** and select **Web Service**.
    - Connect your GitHub account if you haven't already.
    - Select your repository (`END-TO-END-MEDICAL-CHATBOT-GEN-AI`).

3.  **Configure Service**:
    - **Name**: Give your service a name (e.g., `medical-chatbot`).
    - **Region**: Choose the one closest to you.
    - **Branch**: `main` (or your default branch).
    - **Runtime**: `Python 3`.
    - **Build Command**: `pip install -r requirements.txt`.
    - **Start Command**: `gunicorn app:app`.

4.  **Environment Variables**:
    - Scroll down to "Environment Variables".
    - Click **Add Environment Variable** for each key in your `.env` file:
        - Key: `PINECONE_API_KEY`, Value: `(Your Pinecone API Key)`
        - Key: `GROQ_API_KEY`, Value: `(Your Groq API Key)`
        - *Note: Do not include quotes around the values in Render.*

5.  **Deploy**:
    - Click **Create Web Service**.
    - Render will start building your app. Watch the logs for any errors.

6.  **Share**:
    - Once the deploy is successful, you will see a URL (e.g., `https://medical-chatbot.onrender.com`).
    - Share this link with your friend!

## Alternative: Temporary Sharing with Ngrok

If you want to share it *immediately* without a full deployment:

1.  Install ngrok.
2.  Run your app locally: `python app.py`
3.  In a new terminal, run: `ngrok http 8080`
4.  Copy the forwarding URL and share it.
