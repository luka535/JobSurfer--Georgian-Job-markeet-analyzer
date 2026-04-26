# 🏄‍♂️ JobsSurfer - Automated Job Market Aggregator & AI Matchmaker

JobsSurfer is a Python-based data collection and analysis pipeline designed to scrape, clean, and process job postings from the Georgian tech market (`Jobs.ge`).

I originally built this project to make data-driven decisions for my own career path by identifying high-demand technologies versus fading trends. Recently, the tool was upgraded to extract deeper content from external application sites and export structured JSON data - creating a strong dataset for AI/LLM-driven job matching.

## 🚀 Features

- **Smart Scraper Engine (`job_scraper.py`)**: Automates job listing scraping, including pagination, translations, and raw data extraction.
- **Deep External Scraping**: Uses `trafilatura` to visit external application links and extract the main content (bypassing navbars, footers, and cookie banners).
- **AI-Optimized Output**: Saves data in a highly structured `market_data.json` format, making it easy for LLMs to analyze the market at scale.
- **Market Analysis (`MarketAnalyzer.py`)**: Filters jobs by keywords (for example, "Python", "Junior", "Intern") to generate demand insights.
- **Anti-Blocking Mechanisms**: Uses randomized rate-limiting (jitter) and header management for stable scraping sessions.

## 🛠️ Tech Stack

- **Language**: Python 3.x
- **Web Scraping**: BeautifulSoup4 (HTML parsing), Trafilatura (deep text extraction), Requests
- **Data Processing**: JSON, Pandas (data manipulation and analysis), `re` (regex pattern matching)
- **Utilities**: `tqdm` (CLI progress visualization), `urljoin`

## ⚙️ How to Run

### 1) Clone the repository

```bash
git clone https://github.com/luka535/JobSurfer--Georgian-Job-markeet-analyzer.git
cd JobSurfer--Georgian-Job-markeet-analyzer
```

### 2) Install dependencies

```bash
pip install -r requirements.txt
```

### 3) Run the scraper

To fetch the latest data from the web and generate the JSON dataset:

```bash
python job_scraper.py
```

### 4) Run the analyzer

To parse the data and see market stats/trends:

```bash
python MarketAnalyzer.py
```

## 🧠 AI Matchmaking Workflow

Instead of reading hundreds of jobs manually, you can use the generated `market_data.json` with ChatGPT (GPT-4o) or Claude (Sonnet 3.5) to find the best jobs for your resume.

1. Open ChatGPT or Claude.
2. Upload the `market_data.json` file.
3. Copy the prompt below, fill in your details inside brackets `[]`, and send it.

<details>
<summary><b>Click here to view the AI Master Prompt</b></summary>

You are an expert tech recruiter and career advisor. I am providing you with a JSON file containing newly scraped job listings. Translate any local languages to English internally for your analysis.

Here is my profile:
- Name: [Your Name]
- Education: [Your Degree / Expected Graduation Year]
- Target Roles: [e.g., Backend Developer, Data Engineer, Junior Python Developer]
- Core Tech Stack: [e.g., Python, FastAPI, React, SQL, Docker]
- Experience Level: [e.g., Junior / Advanced Student / 2 years experience]
- Dealbreakers: [e.g., I only want remote or hybrid. Ignore roles that require PHP.]

Your Task:
Analyze every single job in the attached JSON file against my profile. Ignore jobs that hit my dealbreakers. Provide the output in the following format:

1. Top Matches (Ranked 1 to 3)  
For the best 3 jobs, provide: Title & Company, Match Score (out of 100%), Why it's a fit, Skill Gaps, and the Application Link.

2. The "Stretch" Goal  
Find 1 job that I am slightly underqualified for, but would be a great career stepping stone. Explain why I should apply anyway.

3. Actionable Next Steps  
Based on the JSON data, what is 1 specific technology appearing frequently that I should learn right now to make myself more hirable?

</details>

## 📊 Key Findings

Based on an analysis of active listings:

- **Top Demand**: SQL and DevOps roles dominate the current market.
- **Java vs. Python**: High demand for Java Enterprise (Spring Boot) in banking sectors; Python is highly prevalent in Data/AI and automation roles.
- **Junior Opportunities**: Multiple active internship/junior openings were identified, often hidden behind generic titles.

## 🔜 Future Improvements

- Implement PostgreSQL integration to store job history permanently.
- Add Matplotlib for visual data representation (bar charts of tech stacks).
- Automate daily runs using Celery and Redis.
- Use Power BI for advanced visualization.

---

Created by Luka Gorgadze