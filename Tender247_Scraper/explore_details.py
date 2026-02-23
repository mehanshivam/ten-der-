import time
import os
from playwright.sync_api import sync_playwright
from auth import login

def explore_details():
    with sync_playwright() as p:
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

            print("[*] Locating first clickable title...")
            # Use broad selector for cursor-pointer elements
            clickables = page.locator("span.cursor-pointer").all()
            candidate_titles = []
            
            for el in clickables:
                txt = el.inner_text().strip()
                if len(txt) > 20 and "Bid Value" not in txt and "EMD" not in txt:
                    print(f"[*] Found candidate title: {txt[:30]}...")
                    candidate_titles.append(el)
            
            if len(candidate_titles) > 1:
                target_element = candidate_titles[1] # Try 2nd one
                print(f"[*] Clicking title (2nd attempt): {target_element.inner_text()[:30]}...")
                target_element.click()
                
                # Wait for navigation or modal
                # It might open in a new tab? Or same tab?
                # We'll check for popup event or URL change
                try:
                    # Check if a new page is opened (Target=_blank is common)
                    with context.expect_page(timeout=5000) as new_page_info:
                        print("[*] Waiting for new page...")
                    new_page = new_page_info.value
                    print(f"[*] New page opened: {new_page.url}")
                    new_page.wait_for_load_state()
                    page_to_scrape = new_page
                except:
                    print("[*] No new page detected, checking current page URL change...")
                    try:
                        page.wait_for_url("**/tender-details/**", timeout=10000) # Guessing URL pattern
                        print(f"[*] Navigated to: {page.url}")
                        page_to_scrape = page
                    except:
                        print("[!] URL did not change to tender-details. Maybe modal?")
                        page_to_scrape = page
                
                # Report Findings on Detail Page
                print("\n[--- Detail Page Exploration ---]")
                print(f"URL: {page_to_scrape.url}")
                page_to_scrape.screenshot(path="detail_page_view.png")
                
                # Save HTML for inspection
                with open("detail_debug.html", "w", encoding="utf-8") as f:
                    f.write(page_to_scrape.content())
                print("Saved detailed HTML to detail_debug.html")

                # Try to click "Documents" or "Tender Documents" tab
                doc_tab = page_to_scrape.locator("text=Documents").first
                if doc_tab.is_visible():
                    print("[*] Clicking 'Documents' tab...")
                    doc_tab.click()
                    time.sleep(3) # Wait for tab load
                    page_to_scrape.screenshot(path="detail_page_docs_tab.png")
                    
                    # Save HTML AFTER clicking tab
                    with open("detail_docs_debug.html", "w", encoding="utf-8") as f:
                        f.write(page_to_scrape.content())
                    print("Saved detailed HTML (after tab click) to detail_docs_debug.html")

                # Look for downloadables AGAIN after clicking tab
                # Updated to include spans (found "Download All Documents" span in debug html)
                downloads = page_to_scrape.locator("a[href$='.pdf'], a:has-text('Download'), button:has-text('Download'), span:has-text('Download')").all()
                
                print(f"Found {len(downloads)} potential download links/buttons/spans:")
                for d in downloads:
                    txt = d.inner_text().strip() or "No Text"
                    tag = d.evaluate("el => el.tagName")
                    print(f" - Tag: {tag} | Text: {txt}")
                
                # Check for "Documents" tab
                if page_to_scrape.is_visible("text=Documents"):
                    print("[*] 'Documents' tab/section found.")
                
            else:
                print("[!] Clickable title not found in card.")
                # print(card.inner_html()[:500]) # card is not defined anymore

        except Exception as e:
            print(f"[!] Error: {e}")
            page.screenshot(path="explore_error.png")
        
        finally:
            context.close()

if __name__ == "__main__":
    explore_details()
