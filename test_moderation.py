"""Quick test to see the actual moderation error"""
from pathlib import Path
from app.moderation.moderator import check_input, MODERATION_RULES_PATH

try:
    print(f"Testing moderation with path: {MODERATION_RULES_PATH}")
    print(f"Path exists: {MODERATION_RULES_PATH.exists()}")
    
    result = check_input(
        "How many completed orders are there?",
        "sales",
        path=MODERATION_RULES_PATH
    )
    
    print(f"Moderation result: {result}")
    print("SUCCESS! Moderation works.")
    
except Exception as e:
    print(f"ERROR: {type(e).__name__}: {e}")
    import traceback
    traceback.print_exc()
