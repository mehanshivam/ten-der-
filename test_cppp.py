
import requests
from bs4 import BeautifulSoup

url = "https://eprocure.gov.in/cppp/latestactivetendersnew"
# Modern headers are crucial for NIC sites
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.5",
    "Upgrade-Insecure-Requests": "1"
}

try:
    print(f"Fetching {url}...")
    # Increase timeout for govt sites
    response = requests.get(url, headers=headers, timeout=20)
    print(f"Status Code: {response.status_code}")
    
    if response.status_code == 200:
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Try to find THE table
        tables = soup.find_all('table')
        print(f"Total tables found: {len(tables)}")
        
        main_table = None
        # Heuristic: Find the table with the most rows
        max_rows = 0
        for t in tables:
            rows = t.find_all('tr')
            if len(rows) > max_rows:
                max_rows = len(rows)
                main_table = t
        
        if main_table:
            print(f"Found main table with {max_rows} rows.")
            rows = main_table.find_all('tr')
            
            # Print headers (Row 0)
            headers_cells = rows[0].find_all(['th', 'td'])
            print("Headers:", [h.get_text(strip=True) for h in headers_cells])
            
            # Print first data row (Row 1)
            if len(rows) > 1:
                data_cells = rows[1].find_all('td')
                print("Row 1:", [d.get_text(strip=True) for d in data_cells])
                
                # Check for detail links
                links = rows[1].find_all('a')
                for link in links:
                    print(f"Link found: {link.get('href')}")
        else:
            print("No substantial table found.")
            
    else:
        print("Failed to fetch page.")

except Exception as e:
    print(f"Error: {e}")
