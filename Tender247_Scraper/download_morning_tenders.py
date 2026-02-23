import time
import os
import datetime
from playwright.sync_api import sync_playwright
from auth import login

# Setup Date-Stamped Directory
TODAY = datetime.date.today().isoformat() # YYYY-MM-DD
DOWNLOAD_BASE = os.path.join(os.getcwd(), "downloads")
TARGET_DIR = os.path.join(DOWNLOAD_BASE, TODAY)

if not os.path.exists(TARGET_DIR):
    os.makedirs(TARGET_DIR)
    print(f"[*] Created download directory: {TARGET_DIR}")
else:
    print(f"[*] Using existing download directory: {TARGET_DIR}")

def download_morning_tenders():
    with sync_playwright() as p:
        context, page = login(p)
        
        try:
            print("[*] Navigating to dashboard/list...")
            page.goto("https://www.tender247.com/keyword/all-tenders", timeout=60000)
            
            # Wait for content
            try:
                page.wait_for_selector("text=Bid Value", timeout=30000)
            except:
                if page.is_visible("text=Loading"):
                    page.wait_for_selector("text=Loading", state="hidden", timeout=30000)
                    page.wait_for_selector("text=Bid Value", timeout=30000)

            # Filter for "Morning" tenders
            print("[*] Selecting 'Morning' tab...")
            try:
                # Based on screenshot, it says "Morning ( 30 )"
                # We'll look for text containing "Morning"
                morning_tab = page.locator("li:has-text('Morning')").first
                if not morning_tab.is_visible():
                     morning_tab = page.locator("a:has-text('Morning')").first
                
                morning_tab.click()
                print("[*] Clicked 'Morning' tab. Waiting for update...")
                time.sleep(5) # Wait for AJAX refresh
                
                # Check if filter applied (optional, but good for robustness)
                
            except Exception as e:
                print(f"[!] Could not select 'Morning' tab: {e}")
                
            print("[*] Starting Batch Download (Target: 30)...")
            
            # We need to loop 30 times.
            # Since the list is dynamic and we return to it, we'll index repeatedly.
            # We assume pagination might be needed if 30 doesn't fit.
            # But let's assume standard view for now and try to find logic for next page if needed.
            
            processed_count = 0
            target_count = 30
            
            # Strategy:
            # 1. Capture all candidate elements on current page.
            # 2. Iterate through them.
            # 3. If we run out of candidates on page and processed < target, try "Next".
            
            while processed_count < target_count:
                # Refresh candidates list on every iteration (DOM changes on back nav)
                page.wait_for_selector("span.cursor-pointer", timeout=30000)
                all_clickables = page.locator("span.cursor-pointer").all()
                
                # Filter valid titles
                candidates = []
                for el in all_clickables:
                    txt = el.inner_text().strip()
                    if len(txt) > 20 and "Bid Value" not in txt and "EMD" not in txt:
                        candidates.append(el)
                
                print(f"[*] Found {len(candidates)} candidates on this page.")
                
                # If we've processed all on this page, we might need to go to next page?
                # Actually, "candidates" contains ALL items on the page.
                # We need to pick the one corresponding to 'processed_count' index relative to the page?
                # No, if we navigate back, the list is reset (usually page 1).
                # So we need to:
                #   Navigate to Page X if needed.
                #   Pick Item Y from that page.
                
                # Handling pagination + back navigation is tricky.
                # Simplest approach: Use `nth(i)` but across pages?
                # If we go back, we are at Page 1.
                # So:
                #   Page 1 has items 0-19.
                #   Page 2 has items 20-39.
                
                # Calculate current page and index
                current_page_idx = processed_count // 20 # Assuming 20 per page? Or 50?
                # Let's verify items per page. Often 20 or 50.
                
                # Dynamic Approach:
                # Locate the (processed_count % items_per_page) item.
                # For now, let's just try to hit index 'processed_count'.
                # IF index >= len(candidates), we need to click Next Page.
                
                if processed_count >= len(candidates):
                    print("[*] Need to go to next page...")
                    # Try to find pagination "Next" or page number
                    # This part is speculative without seeing pagination HTML.
                    # Usually "text=Next" or "a[aria-label='Next']"
                    try:
                        next_btn = page.locator("text=Next").first
                        if next_btn.is_visible():
                             next_btn.click()
                             time.sleep(5)
                             continue # Loop back to re-scan candidates
                        else:
                             print("[!] End of list reached (no Next button).")
                             break
                    except:
                        print("[!] Pagination failed.")
                        break

                target_el = candidates[processed_count] # Use the absolute index if we are on one long scroll?
                # Wait, if we use pagination, 'processed_count' keeps increasing (0..29).
                # But on Page 2, the 'candidates' list indices are 0..19 again.
                # So we need 'local_index = processed_count % len(candidates)' ONLY if we know page size is constant.
                # But 'len(candidates)' changes.
                
                # Safer: 
                # If processed_count < len(candidates), we are on the right page (Page 1 has >30 items?).
                # If processed_count >= len(candidates), we need to paginate.
                
                # If we paginate, we need to subtract previous pages' counts?
                # This is complex to robustly automate blindly.
                
                # ALTERNATIVE: Open in New Tabs?
                # If we open in new tabs, the main list stays intact!
                # This is MUCH better.
                
                # Let's try opening in new tab (Ctrl+Click or context.expect_page).
                
                print(f"\n[--- Processing Tender #{processed_count+1} ---]")
                title_text = target_el.inner_text().strip()[:30]
                print(f"[*] Opening: {title_text}...")

                # Force open in new tab to preserve list state
                with context.expect_page() as new_page_info:
                    # Windows/Linux: Control+Click, Mac: Meta+Click
                    # Playwright modifiers
                    target_el.click(modifiers=["Meta" if os.name == "posix" else "Control"]) 
                    # Note: Sometimes click modifiers don't force new tab in SPAs.
                    # If that fails, we fall back to normal click + go_back.
                
                try:
                    detail_page = new_page_info.value
                    detail_page.wait_for_load_state()
                except:
                     # If new tab failed, it did normal nav.
                     print("[!] New tab failed. Using normal nav.")
                     target_el.click()
                     detail_page = page
                
                # --- Detail Page Action ---
                try:
                    # 1. Click Documents Tab
                    doc_tab = detail_page.locator("text=Documents").first
                    doc_tab.wait_for(state="visible", timeout=10000)
                    doc_tab.click()
                    time.sleep(2)

                    # 2. Click "Download All"
                    download_btn = detail_page.locator("span:has-text('Download All Documents')").first
                    if download_btn.is_visible():
                        with detail_page.expect_download(timeout=60000) as download_info:
                            download_btn.click()
                        
                        download = download_info.value
                        fname = download.suggested_filename
                        save_path = os.path.join(TARGET_DIR, f"Tender_{processed_count+1}_{fname}")
                        download.save_as(save_path)
                        print(f"[+] Downloaded: {save_path}")
                    else:
                        print("[!] Download button not found.")
                
                except Exception as e:
                    print(f"[!] Error on detail page: {e}")
                
                # Close tab if new
                if detail_page != page:
                    detail_page.close()
                else:
                    page.go_back()
                    page.wait_for_selector("text=Bid Value")
                    # If we went back, we might need to re-click "Morning" tab?
                    # SPAs often reset state.
                    # This is why "New Tab" is critical.
                    # If "New Tab" failed, we have to re-select "Morning".
                    if page.is_visible("text=Morning"):
                         page.locator("li:has-text('Morning')").click()
                         time.sleep(3)

                processed_count += 1
                time.sleep(1) # Courtesy delay

        except Exception as e:
            print(f"[!] Global Error: {e}")
            page.screenshot(path="morning_error.png")
        
        finally:
            context.close()

if __name__ == "__main__":
    download_morning_tenders()
