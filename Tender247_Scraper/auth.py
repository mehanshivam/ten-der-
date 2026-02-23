import os
import time
from playwright.sync_api import Playwright, Page, BrowserContext
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

LOGIN_ID = os.getenv("TENDER247_LOGIN_ID")
PASSWORD = os.getenv("TENDER247_PASSWORD")
HEADLESS = os.getenv("HEADLESS", "false").lower() == "true"
RECORD_VIDEO = os.getenv("RECORD_VIDEO", "false").lower() == "true"

def login(playwright: Playwright) -> tuple[BrowserContext, Page]:
    """
    Launches browser, logs in, and returns (context, page).
    """
    browser = playwright.chromium.launch(headless=HEADLESS)
    
    # Create context with video recording if enabled
    context_args = {}
    if RECORD_VIDEO:
        video_dir = os.path.join(os.getcwd(), "recordings")
        os.makedirs(video_dir, exist_ok=True)
        context_args["record_video_dir"] = video_dir
        context_args["record_video_size"] = {"width": 1280, "height": 720}
        
    context = browser.new_context(**context_args)
    page = context.new_page()

    # --- Register Popup Handler ---
    # This automatically handles the "Submit Your Feedback" popup whenever it appears
    def handle_feedback_popup():
        print("[*] (Handler) Feedback popup detected!")
        try:
             # Try clicking "ASK ME LATER"
             page.locator("text=ASK ME LATER").click()
             print("[*] (Handler) Clicked 'ASK ME LATER'")
        except:
             print("[!] (Handler) Failed to click 'ASK ME LATER', trying generic close...")
             page.keyboard.press("Escape")

    page.add_locator_handler(
        page.locator("text=SUBMIT YOUR FEEDBACK"),
        handle_feedback_popup
    )
    # ------------------------------

    print("[*] Navigating to Tender247 homepage...")
    page.goto("https://www.tender247.com/", timeout=60000)
    
    try:
        page.click("text=Sign Up/log in", timeout=10000)
    except:
        print("[!] 'Sign Up/log in' not found. Checking if already logged in...")
        if page.is_visible("text=Logout") or page.is_visible("text=Sign Out"):
             return context, page

    page.wait_for_selector("input[placeholder='Email Id*']", state="visible")
    
    print("[*] Entering credentials...")
    page.fill("input[placeholder='Email Id*']", LOGIN_ID)
    page.fill("input[placeholder='Password*']", PASSWORD)
    
    print("[*] Submitting...")
    page.click("button:has-text('SUBMIT')")
    
    try:
        page.wait_for_url("**/dashboard**", timeout=20000)
        print("[+] Login Successful (URL detected).")
    except:
        if page.is_visible("text=Logout") or page.is_visible("text=Hi,"):
            print("[+] Login Successful (Element detected).")
        elif "Invalid" in page.content():
            raise Exception("Login Failed: Invalid Credentials")
        else:
             print("[?] Login state uncertain, proceeding...")

    return context, page
