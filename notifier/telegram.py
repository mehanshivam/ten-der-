import requests
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import TELEGRAM_TOKEN, CHAT_ID

def notify_tenders(tender_data, score):
    """
    Sends a formatted message to Telegram about a high-scoring tender.
    """
    # Prevent crashing if tokens aren't configured yet
    if not TELEGRAM_TOKEN or TELEGRAM_TOKEN == "YOUR_TELEGRAM_BOT_TOKEN_HERE":
        print("      [!] Telegram Token not configured. Skipping alert.")
        return
        
    if not CHAT_ID or CHAT_ID == "YOUR_CHAT_ID_HERE":
        print("      [!] Telegram Chat ID not configured. Skipping alert.")
        return

    # Format the message beautifully
    value_str = f"₹{tender_data.get('value', 0):,}"
    
    msg = (
        f"🚨 <b>HIGH VALUE TENDER ALERT!</b> 🚨\n\n"
        f"<b>Title:</b> {tender_data.get('title', 'N/A')}\n"
        f"<b>Score:</b> {score}/70 🔥\n"
        f"<b>Location:</b> {tender_data.get('city', 'N/A')}, {tender_data.get('state', 'N/A')}\n"
        f"<b>Value:</b> {value_str}\n"
        f"<b>Deadline:</b> {tender_data.get('deadline_date', 'N/A')}\n\n"
        f"<i>Link / ID:</i> {tender_data.get('tender_id', 'N/A')}"
    )
    
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    payload = {
        "chat_id": CHAT_ID,
        "text": msg,
        "parse_mode": "HTML"
    }

    try:
        response = requests.post(url, json=payload)
        response.raise_for_status()
        print(f"      [✈️] Telegram Alert Sent!")
    except Exception as e:
        print(f"      [!] Failed to send Telegram alert: {e}")

if __name__ == "__main__":
    # Test execution
    mock_data = {
        "title": "Provision of IT Services Mock",
        "state": "Maharashtra",
        "city": "Mumbai",
        "value": 6000000,
        "deadline_date": "2026-03-10",
        "tender_id": "TND-98281"
    }
    notify_tenders(mock_data, 70)
