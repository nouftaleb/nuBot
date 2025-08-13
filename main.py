from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse
import pandas as pd
import os
from datetime import datetime

app = FastAPI()

# Load environment variables or use defaults
EXCEL_PATH = os.getenv("EXCEL_PATH", "policy_data.xlsx")
LOG_PATH = os.getenv("LOG_PATH", "query_log.csv")

# Load HR policy data
df = pd.read_excel(EXCEL_PATH)

# Root route for homepage
@app.get("/", response_class=HTMLResponse)
def read_root():
    return """
    <html>
        <head><title>Leo Bot Backend</title></head>
        <body>
            <h2>✅ Leo Bot is Live!</h2>
            <p>FastAPI backend is running on Render.</p>
            <p>Use <code>/api/messages</code> to connect from Azure Bot Framework.</p>
        </body>
    </html>
    """

# Bot endpoint for Azure
@app.post("/api/messages")
async def handle_message(req: Request):
    data = await req.json()
    user_query = data.get("text", "").lower()

    # Match query against keywords
    matched_row = None
    for _, row in df.iterrows():
        keywords = str(row.get("Keywords", "")).lower().split(",")
        if any(keyword.strip() in user_query for keyword in keywords):
            matched_row = row
            break

    # Prepare response
    if matched_row is not None:
        response_text = matched_row.get("Answer", "Answer not found.")
        category = matched_row.get("Category", "Unknown")
    else:
        response_text = "Sorry, I couldn't find an answer for that."
        category = "Unmatched"

    # Log query
    log_entry = {
        "timestamp": datetime.now().isoformat(),
        "query": user_query,
        "response": response_text,
        "category": category
    }

    log_df = pd.DataFrame([log_entry])
    if os.path.exists(LOG_PATH):
        log_df.to_csv(LOG_PATH, mode="a", header=False, index=False)
    else:
        log_df.to_csv(LOG_PATH, index=False)

    return {"text": response_text}
