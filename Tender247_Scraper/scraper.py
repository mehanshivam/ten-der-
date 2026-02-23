import csv
import time
import re
import os
import shutil
from playwright.sync_api import sync_playwright
from auth import login

def scrape_tenders():
    with sync_playwright() as p:
        # 1. Login
        context, page = login(p)
        
        try:
            # 2. Navigate
            print("[*] Navigating to Tender List...")
            page.goto("https://www.tender247.com/keyword/all-tenders", timeout=60000)
            
            print("[*] Waiting for content...")
            try:
                page.wait_for_selector("text=Bid Value", timeout=30000)
            except:
                if page.is_visible("text=Loading"):
                    page.wait_for_selector("text=Loading", state="hidden", timeout=30000)
                    page.wait_for_selector("text=Bid Value", timeout=30000)
            
            # 3. Extract Data
            tenders = []
            
            print("[*] Locating tender cards via ID anchor...")
            # We use the unique "T247 ID-" text to find each card
            id_elements = page.locator("text=T247 ID-").all()
            print(f"[*] Found {len(id_elements)} ID anchors.")

            seen_ids = set()

            for i, id_el in enumerate(id_elements[:15]): # Limit to 15
                try:
                    # Traversal: Go up until we find the row/card, but STOP if we hit the main list 
                    # (which would contain multiple IDs).
                    card = id_el
                    valid_card = None
                    
                    # Heuristic: Go up levels. 
                    # If text contains >1 "T247 ID-", we went too high or are in a weird container.
                    # We want the highest container that has EXACTLY 1 "T247 ID-".
                    
                    current = id_el
                    for _ in range(6):
                        parent = current.locator("..")
                        if parent.count() == 0: break
                        
                        txt = parent.inner_text()
                        id_count = txt.count("T247 ID-")
                        
                        if id_count == 1:
                            # This is a good candidate (contains only this card)
                            valid_card = parent
                            current = parent
                        elif id_count > 1:
                            # We went too high, stop using this parent. 
                            # The previous 'valid_card' was the correct one.
                            break
                        else:
                            # id_count == 0? Should be impossible since we started from it.
                            current = parent
                    
                    if not valid_card:
                        # Fallback
                        valid_card = id_el.locator("xpath=./ancestor::div[3]")

                    full_text = valid_card.inner_text()
                    
                    # ID Extraction
                    tender_id = "N/A"
                    id_match = re.search(r"T247 ID-\s*(\d+)", full_text)
                    if id_match:
                        tender_id = id_match.group(1)
                    
                    if tender_id in seen_ids:
                        continue
                    seen_ids.add(tender_id)

                    # Title Extraction
                    # Look for links. The title is usually the longest link text or first bold link.
                    title = "N/A"
                    link = "N/A"
                    
                    if i == 0:
                        print(f"    [DEBUG] Card {i} HTML Snippet saved to card_debug.html")
                        html_snip = valid_card.inner_html()
                        with open("card_debug.html", "w", encoding="utf-8") as f:
                            f.write(html_snip)

                    
                    # Title Extraction logic (attempt to find any href)
                    links = valid_card.locator("a").all()
                    
                    potential_titles = []
                    for l in links:
                        ltxt = l.inner_text().strip()
                        lhref = l.get_attribute("href")
                        
                        if lhref and "javascript" not in lhref and len(ltxt) > 15:
                             potential_titles.append((ltxt, lhref))
                    
                    if potential_titles:
                        # Sort by length descending, usually title is longest
                        potential_titles.sort(key=lambda x: len(x[0]), reverse=True)
                        title = potential_titles[0][0]
                        link = "https://www.tender247.com" + potential_titles[0][1] if potential_titles[0][1].startswith("/") else potential_titles[0][1]
                    elif links:
                         # Fallback
                         title = links[0].inner_text().strip()[:50] + "..."
                         href_attr = links[0].get_attribute("href")
                         link = "https://www.tender247.com" + href_attr if href_attr and href_attr.startswith("/") else (href_attr or "N/A")

                    tenders.append({
                        "id": tender_id,
                        "title": title,
                        "link": link,
                        "snippet": full_text[:100].replace("\n", " ")
                    })
                    print(f"    -> Scraped: ID {tender_id} | {title[:40]}...")

                except Exception as e:
                    print(f"    [!] Error scraping card {i}: {e}")

            # 4. Save
            if tenders:
                with open("tenders_scraped.csv", "w", newline="", encoding="utf-8") as f:
                    writer = csv.DictWriter(f, fieldnames=tenders[0].keys())
                    writer.writeheader()
                    writer.writerows(tenders)
                print(f"\n[+] Saved {len(tenders)} unique tenders to tenders_scraped.csv")
            else:
                print("\n[!] No tenders found.")
                page.screenshot(path="scrape_fail_final.png")

        except Exception as e:
            print(f"[!] Error: {e}")
            page.screenshot(path="scrape_error_final.png")
            
        finally:
            # Handle Video
            video_path = None
            if page:
                try:
                    video_path = page.video.path()
                    page.close()
                    context.close()
                except: pass
            
            if video_path and os.path.exists(video_path):
                 target_dir = os.path.join(os.getcwd(), "recordings")
                 os.makedirs(target_dir, exist_ok=True)
                 new_path = os.path.join(target_dir, "scraped_process.webm")
                 
                 # Remove if exists
                 if os.path.exists(new_path):
                     os.remove(new_path)
                     
                 shutil.move(video_path, new_path)
                 print(f"\n[*] Video recording saved to: {new_path}")

if __name__ == "__main__":
    scrape_tenders()
