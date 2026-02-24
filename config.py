import os

# --- Database Config ---
# We will store the database in the root folder so it's easy to find.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "tenders.db")

# --- Scoring Profile ---
# Feel free to update these as the company profile changes
COMPANY_PROFILE = {
    "min_project_value": 5000000,  # e.g., 50 Lakhs
    "preferred_states": ["Maharashtra", "Gujarat", "Karnataka", "Delhi"],
    "work_type": ["Construction", "IT Services", "Manpower", "Consultancy"]
}

# --- Telegram Config ---
TELEGRAM_TOKEN = "8446459675:AAFfij8DKtKS9ygNg8q8wRsQs4ngYAmuVRg"
CHAT_ID = "571818584"
