
import requests
import base64

# The ID we found: 13550294 (from MTM1NTAyOTQ=)
tender_id = "13550294"
base64_id = "MTM1NTAyOTQ="

urls_to_test = [
    f"https://eprocure.gov.in/eprocure/app?page=FrontEndTenderDetails&service=page&tnid={tender_id}",
    f"https://eprocure.gov.in/eprocure/app?component=%24DirectLink&page=FrontEndTenderDetails&service=direct&session=T&sp=S{tender_id}",
    f"https://eprocure.gov.in/cppp/tendersfullview/{base64_id}",
    f"https://eprocure.gov.in/cppp/tender/{base64_id}",
    # Also valid CPPP permalink format I've seen before:
    f"https://eprocure.gov.in/eprocure/app?component=%24DirectLink&page=FrontEndTenderDetails&service=direct&sp=S{base64_id}" # With base64
]

headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
    # Sometimes Referer matters
    "Referer": "https://eprocure.gov.in/"
}

print(f"Testing links for ID: {tender_id}")

for url in urls_to_test:
    try:
        print(f"Testing: {url}")
        res = requests.get(url, headers=headers, timeout=10, allow_redirects=True)
        print(f"Status: {res.status_code}")
        if res.status_code == 200 and "Invalid Url" not in res.text:
            print("SUCCESS! This looks like a valid page.")
        else:
            print("Failed or contained Invalid Url.")
    except Exception as e:
        print(f"Error: {e}")
