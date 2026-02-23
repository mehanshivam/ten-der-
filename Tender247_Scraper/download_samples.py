import time
import os
from playwright.sync_api import sync_playwright
from auth import login

DOWNLOAD_DIR = os.path.join(os.getcwd(), "downloads")

def download_samples():
    if not os.path.exists(DOWNLOAD_DIR):
        os.makedirs(DOWNLOAD_DIR)
        
    with sync_playwright() as p:
        # Enable downloads
        context, page = login(p)
        
        try:
            print("[*] Navigating to list...")
            page.goto("https://www.tender247.com/keyword/all-tenders", timeout=60000)
            
            # Wait for content
            try:
                page.wait_for_selector("text=Bid Value", timeout=30000)
            except:
                if page.is_visible("text=Loading"):
                    page.wait_for_selector("text=Loading", state="hidden", timeout=30000)
                    page.wait_for_selector("text=Bid Value", timeout=30000)

            print("[*] Identifying tenders...")
            # Collect potential clickables (titles)
            # We need to collect them robustly. The list might refresh if we go back.
            # So the strategy is: 
            # 1. Find N titles.
            # 2. Loop N times.
            # 3. Re-locate titles each time because DOM might change/detach.
            
            for i in range(5):
                print(f"\n[--- Processing Tender #{i+1} ---]")
                
                # Re-locate elements to avoid stale references
                clickables = page.locator("span.cursor-pointer").all()
                print(f"DEBUG: Found {len(clickables)} 'span.cursor-pointer' elements.")
                
                candidates = []
                for idx, el in enumerate(clickables):
                    txt = el.inner_text().strip()
                    # print(f"DEBUG element {idx}: '{txt}'") # Uncomment if needed
                    if len(txt) > 20 and "Bid Value" not in txt and "EMD" not in txt:
                        candidates.append(el)
                    elif idx < 5: # Print first few ignored ones
                         print(f"DEBUG Ignored element {idx}: '{txt}'")
                
                print(f"DEBUG: {len(candidates)} candidates passed filters.")
                
                if i >= len(candidates):
                    print("[!] No more tenders found on this page.")
                    # Save HTML for debugging
                    with open("download_debug_list.html", "w", encoding="utf-8") as f:
                        f.write(page.content())
                    print("Saved debug HTML to download_debug_list.html")
                    break
                
                target = candidates[i]
                title_text = target.inner_text().strip()[:30]
                print(f"[*] Clicking: {title_text}...")
                
                # Click triggers navigation.
                # We need to wait for navigation.
                # Using expect_page is safer if it opens a new tab, but typically it opens in same tab or new tab.
                # My previous experiment showed it changed URL.
                
                # Check for new page or URL change
                with context.expect_page() as new_page_info:
                    target.click()
                
                try:
                    detail_page = new_page_info.value
                    detail_page.wait_for_load_state()
                    print(f"[*] Opened new tab: {detail_page.url}")
                except:
                    # Fallback if it opened in same tab (unlikely from logs, but possible)
                    detail_page = page
                    print(f"[*] Staying on same tab (or failed to detect new tab). URL: {detail_page.url}")

                # Now on Detail Page
                # 1. Click Documents Tab
                print("[*] Looking for 'Documents' tab...")
                try:
                    doc_tab = detail_page.locator("text=Documents").first
                    doc_tab.wait_for(state="visible", timeout=5000)
                    doc_tab.click()
                    print("[*] Clicked 'Documents' tab.")
                    time.sleep(2) # Allow content to render
                except:
                    print("[!] 'Documents' tab not found or not clickable.")
                    detail_page.close() if detail_page != page else page.go_back()
                    continue

                # 2. Click "Download All Documents"
                print("[*] Looking for 'Download All Documents' button...")
                try:
                    # Selector from previous step
                    download_btn = detail_page.locator("span:has-text('Download All Documents')").first
                    if download_btn.is_visible():
                        print("[*] Found download button. Clicking...")
                        
                        # Set up download listener on the page that triggers it
                        with detail_page.expect_download(timeout=60000) as download_info:
                            download_btn.click()
                            
                        # Handle Download
                        download = download_info.value
                        path = download.path()
                        suggested_filename = download.suggested_filename
                        save_path = os.path.join(DOWNLOAD_DIR, f"Tender_{i+1}_{suggested_filename}")
                        download.save_as(save_path)
                        print(f"[+] Downloaded: {save_path}")
                        
                    else:
                        print("[!] 'Download All Documents' button not visible.")
                        
                except Exception as e:
                    print(f"[!] Download failed: {e}")

                # Cleanup
                if detail_page != page:
                    detail_page.close()
                else:
                    page.go_back()
                    page.wait_for_selector("text=Bid Value", timeout=30000)

        except Exception as e:
            print(f"[!] Error: {e}")
            page.screenshot(path="download_error_main.png")
        
        finally:
            context.close()

if __name__ == "__main__":
    download_samples()
