import os
import sys

# Add root folder to sys.path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from config import COMPANY_PROFILE

def score_tender(tender_data):
    """
    Scores a tender based on the configured COMPANY_PROFILE.
    Returns an integer score. Higher is a better match.
    """
    score = 0
    
    # 1. Value Matching
    tender_value = tender_data.get("value", 0)
    if tender_value >= COMPANY_PROFILE.get("min_project_value", 0):
        score += 20
        print(f"      [+] Value Match! (+20)")
        
    # 2. State Matching
    tender_state = tender_data.get("state", "")
    if tender_state and tender_state in COMPANY_PROFILE.get("preferred_states", []):
        score += 20
        print(f"      [+] State Match: {tender_state} (+20)")
        
    # 3. Category / Title Matching
    # In a real scenario you'd extract 'work_category', but we can just check the title/department
    tender_title = tender_data.get("title", "").lower()
    tender_dept = tender_data.get("department", "").lower()
    search_text = f"{tender_title} {tender_dept}"
    
    matched_types = []
    for w_type in COMPANY_PROFILE.get("work_type", []):
        if w_type.lower() in search_text:
            matched_types.append(w_type)
            
    if matched_types:
        score += 30
        print(f"      [+] Type Match: {', '.join(matched_types)} (+30)")
        
    return score
