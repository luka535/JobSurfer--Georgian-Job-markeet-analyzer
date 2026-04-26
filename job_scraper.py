import requests
from bs4 import BeautifulSoup
import time
import random
import re
import json
import trafilatura
from tqdm import tqdm
from urllib.parse import urljoin

BASE_URL = "https://jobs.ge/?page=1&q=&cid=6"
HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Referer': 'https://jobs.ge/',
    'Accept-Language': 'en-US,en;q=0.9'
}

def get_job_links():
    """Scrapes the main jobs.ge page to get individual job URLs."""
    print(f"\nConnecting to {BASE_URL}...")
    try:
        response = requests.get(BASE_URL, headers=HEADERS, timeout=10)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')
        job_links = []
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            if "view=jobs&id=" in href:
                full_link = urljoin(BASE_URL, href)
                if full_link not in job_links:
                    job_links.append(full_link)
        
        return job_links

    except Exception as e:
        print(f"Critical Error: {e}")
        return []

def scrape_external_page(url):
    """Uses Trafilatura to extract clean main content from external job sites."""
    if url == "None" or not url.startswith("http"):
        return "No external link to scrape."
    
    try:
        downloaded = trafilatura.fetch_url(url)
        if downloaded:
            text = trafilatura.extract(downloaded)
            if text:
                return text
                
        response = requests.get(url, headers=HEADERS, timeout=8)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')
        
        text_blocks = soup.find_all(['p', 'li', 'span'])
        if text_blocks:
            ext_text = " ".join([block.get_text(strip=True) for block in text_blocks])
        else:
            ext_text = soup.get_text(separator=' ', strip=True)
            
        clean_ext_text = ' '.join(ext_text.split())
        return clean_ext_text if clean_ext_text else "Page requires JavaScript to render."
        
    except requests.exceptions.Timeout:
        return "External site timed out."
    except Exception as e:
        return f"Blocked or Error: {e}"

def scrape_job_details(url, depth=0):
    """Scrapes the jobs.ge job page and extracts structured data."""
    try:
        time.sleep(random.uniform(1.0, 2.0))
        response = requests.get(url, headers=HEADERS, timeout=10)
        response.encoding = 'utf-8' 
        soup = BeautifulSoup(response.text, 'html.parser')
        
        if depth == 0:
            redirect_url = None
            for a in soup.find_all('a', href=True):
                text = a.get_text(strip=True)
                href = a['href']
                if "ინგლისურ" in text or "English" in text or "სრული ტექსტი" in text:
                    if "view=jobs" in href:
                        redirect_url = urljoin(url, href)
                        break
            if redirect_url:
                return scrape_job_details(redirect_url, depth=1)

        title_tag = soup.find('b') 
        title = title_tag.get_text(strip=True) if title_tag else "Unknown Title"
        
        raw_text = soup.get_text(separator='\n', strip=True)
        lines = raw_text.split('\n')
        
        company = "Unknown"
        deadline = "Unknown"
        
        comp_match = re.search(r'(?:მომწოდებელი|Provided By):\s*([^\n]+)', raw_text)
        if comp_match:
            company = comp_match.group(1).strip()
            
        dead_match = re.search(r'(?:ბოლო ვადა|Deadline):\s*([^\n]+)', raw_text)
        if dead_match:
            deadline = dead_match.group(1).strip()

        description_start = 0
        description_end = len(lines)
        
        for i, line in enumerate(lines):
            if "ბოლო ვადა:" in line or "Deadline:" in line:
                description_start = i + 1 
        for i in range(description_start, len(lines)):
            if "ყველა ვაკანსია" in lines[i] or "All Jobs" in lines[i] or "ამ ორგანიზაციის ყველა განცხადება" in lines[i]:
                description_end = i
                break
                
        clean_description = ' '.join(lines[description_start:description_end]).strip()

        external_link = "None"
        all_urls_in_text = re.findall(r'(https?://[^\s"\'\]\)]+)', clean_description)
        real_app_links = [l for l in all_urls_in_text if "jobs.ge" not in l]
        
        if real_app_links:
            external_link = real_app_links[0] 

        external_content = scrape_external_page(external_link)

        return {
            "title": title,
            "company": company,
            "deadline": deadline,
            "jobs_ge_url": url,
            "external_link": external_link,
            "description": clean_description,
            "external_content": external_content
        }
        
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return None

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
    scraped_jobs = []
    
    print("\nStarting Extraction...")
    for link in tqdm(links_to_scrape, desc="Surfing", unit="job"):
        job_data = scrape_job_details(link, depth=0)
        if job_data: 
            scraped_jobs.append(job_data)
            
    print("\nSaving data to JSON...")
    with open("market_data.json", "w", encoding="utf-8") as file:
        json.dump(scraped_jobs, file, ensure_ascii=False, indent=4)
            
    print(f"\nDONE SURFING! Successfully saved {len(scraped_jobs)} jobs to 'market_data.json'.")

if __name__ == "__main__":
    main()