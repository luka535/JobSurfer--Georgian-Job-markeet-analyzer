import requests
from bs4 import BeautifulSoup
import time
import random
import re
from tqdm import tqdm
from urllib.parse import urljoin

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
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')
        job_links =[]
        
        for link in soup.find_all('a', href=True):
            href = link['href']
            if "view=jobs&id=" in href:
                full_link = urljoin(BASE_URL, href)
                if full_link not in job_links:
                    job_links.append(full_link)
        
        return job_links

    except Exception as e:
        print(f"Critical Error: {e}")
        return[]

def scrape_external_page(url):
    """Best-effort scraper for external application links."""
    if url == "None" or not url.startswith("http"):
        return "No external link to scrape."
    
    try:
        response = requests.get(url, headers=HEADERS, timeout=8)
        response.encoding = 'utf-8'
        soup = BeautifulSoup(response.text, 'html.parser')
        
        text_blocks = soup.find_all(['p', 'li', 'span'])
        if text_blocks:
            ext_text = " ".join([block.get_text(strip=True) for block in text_blocks])
        else:
            ext_text = soup.get_text(separator=' ', strip=True)
            
        clean_ext_text = ' '.join(ext_text.split())
        
        return clean_ext_text[:1000] if clean_ext_text else "Page requires JavaScript to render."
        
    except requests.exceptions.Timeout:
        return "External site timed out."
    except Exception as e:
        return f"Blocked or Error: {e}"

def scrape_job_details(url, depth=0):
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
        
        real_app_links =[l for l in all_urls_in_text if "jobs.ge" not in l]
        
        if real_app_links:
            external_link = real_app_links[0] 

        external_content = scrape_external_page(external_link)

        output = (
            f"TITLE: {title}\n"
            f"COMPANY: {company}\n"
            f"DEADLINE: {deadline}\n"
            f"URL: {url}\n"
            f"EXTERNAL_LINK: {external_link}\n"
            f"--- MAIN CONTENT ---\n{clean_description[:2000]}...\n"
            f"--- EXTERNAL LINK PREVIEW ---\n{external_content}\n"
            + ("=" * 60) + "\n"
        )
        return output
        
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
            content = scrape_job_details(link, depth=0)
            file.write(content)
            
    print("\nDONE SURFING")
    print(f"Data saved to 'market_data.txt'.")

if __name__ == "__main__":
    main()