import requests
from bs4 import BeautifulSoup
import time
import random
from tqdm import tqdm  

BASE_URL = "https://jobs.ge/?page=1&q=&cid=6"
HOST = "https://jobs.ge"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://jobs.ge/',
    'Accept-Language': 'en-US,en;q=0.9'
}

def get_job_links():
    print(f"\nConnecting to {BASE_URL}...")
    try:
        response = requests.get(BASE_URL, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        job_links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            if "view=jobs&id=" in href:
                if href.startswith("http"):
                    full_link = href
                else:
                    full_link = HOST + href if href.startswith("/") else HOST + "/" + href
                
                if full_link not in job_links:
                    job_links.append(full_link)
        
        return job_links

    except Exception as e:
        print(f"Critical Error: {e}")
        return []

def scrape_job_details(url):
    try:
        time.sleep(random.uniform(1.0, 2.0))
        response = requests.get(url, headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        
        title_tag = soup.find('b') 
        title = title_tag.get_text(strip=True) if title_tag else "Unknown Title"
        
        text_content = soup.get_text(separator=' ', strip=True)
        clean_text = ' '.join(text_content.split())

        external_link = "None"
        for link in soup.find_all('a', href=True):
            if "pdf" in link['href'] or "http" in link['href']:
                if link['href'] not in url and "jobs.ge" not in link['href']:
                    external_link = link['href']
                    break

        return f"TITLE: {title}\nURL: {url}\nEXTERNAL_LINK: {external_link}\nCONTENT: {clean_text[:2000]}...\n" + ("=" * 50) + "\n"
        
    except Exception as e:
        return f"Error scraping {url}: {e}\n"

def main():
    links = get_job_links()
    
    if not links:
        print("No jobs found. Are you blocked?")
        return

    print(f"Found {len(links)} available jobs.")
    
    try:
        limit = int(input(f"How many jobs to scrape? (Max {len(links)}): "))
    except ValueError:
        limit = 5
    
    links_to_scrape = links[:limit]
    
    print("\nStarting Extraction...")
    with open("market_data.txt", "w", encoding="utf-8") as file:
        for link in tqdm(links_to_scrape, desc="Surfing", unit="job"):
            content = scrape_job_details(link)
            file.write(content)
            
    print("\nDONE SURFING")
    print(f"Data saved to 'market_data.txt'. Upload it to the AI now!")

if __name__ == "__main__":
    main()