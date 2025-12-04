import re
from collections import Counter

def analyze_market_v6(file_path):
    print(f" Running Analysis on {file_path}...")
    
    try:
        with open(file_path, "r", encoding="utf-8") as f:
            raw_data = f.read()
    except FileNotFoundError:
        print("File not found! Make sure you ran JobSurfer first and the file exists exists.")
        return

    raw_jobs = re.split(r'={10,}', raw_data)
    unique_jobs = []
    seen_ids = set()

    for entry in raw_jobs:
        if len(entry.strip()) < 50: continue

        url_match = re.search(r'URL:\s*(.*)', entry)
        job_url = url_match.group(1).strip() if url_match else None
        
        title_match = re.search(r'TITLE:\s*(.*)', entry)
        title = title_match.group(1).strip() if title_match else "Unknown Title"

        signature = job_url if job_url else (title + entry[:20])

        if signature not in seen_ids:
            seen_ids.add(signature)
            unique_jobs.append({
                "title": title,
                "content": entry.lower(), 
                "raw": entry
            })

    print(f"Total Unique Jobs Analyzed: {len(unique_jobs)}\n")
    role_counter = Counter()
    tech_counter = Counter()    
    tech_stack_defs = {
        "SQL": [r'\bsql\b', r'\bmysql\b', r'\bpostgresql\b', r'\bmysql\b'],
        "Python": [r'\bpython\b', r'\bdjango\b', r'\bflask\b', r'\bpandas\b', r'\bfastapi\b'],
        "Java/Spring": [r'\bjava\b', r'\bspring\b', r'\bjakarta\b', r'\bjvm\b'],
        "C#/.NET": [r'\bc#', r'\.net\b', r'\bdotnet\b', r'\basp\.net\b'],
        "JavaScript/TS": [r'\bjavascript\b', r'\btypescript\b', r'\bnode\.?js\b', r'\bjs\b'],
        "PHP": [r'\bphp\b', r'\blaravel\b', r'\bsymfony\b'],
        "C++": [r'\bc\+\+', r'\bcpp\b'],
        "Go/Golang": [r'\bgolang\b', r'\bgo\s?lang\b'], 
        "React": [r'\breact\b', r'\breact\.?js\b', r'\bnext\.?js\b'],
        "Angular": [r'\bangular\b'],
        "Vue": [r'\bvue\b', r'\bnuxt\b'],
        "Flutter/Dart": [r'\bflutter\b', r'\bdart\b'],
        "iOS/Swift": [r'\bios\b', r'\bswift\b'],
        "Android/Kotlin": [r'\bandroid\b', r'\bkotlin\b'],
        "AWS/Cloud": [r'\baws\b', r'\bazure\b', r'\bgoogle cloud\b', r'\bgcp\b'],
        "Docker/K8s": [r'\bdocker\b', r'\bkubernetes\b', r'\bk8s\b'],
        "Excel/PowerBI": [r'\bexcel\b', r'\bpower\s?bi\b'],
        "1C": [r'\b1c\b', r'1ს']
    }

    junior_roles = []
    junior_keywords = ["junior", "intern", "internship", "trainee", "student", "start", "entry level", "სტაჟიორი", "სტაჟირება", "უმცროსი", "დამწყები"]
    senior_keywords = ["senior", "lead", "head", "უფროსი", "წამყვანი", "მენეჯერი"]


    for job in unique_jobs:
        t = job['title'].lower()
        c = job['content']
        full_text = t + " " + c 
        assigned = False

        for tech, patterns in tech_stack_defs.items():
            if any(re.search(p, full_text) for p in patterns):
                tech_counter[tech] += 1

        if any(k in t for k in junior_keywords) and not any(s in t for s in senior_keywords):
            junior_roles.append(job['title'])
   
        if any(x in t for x in ["technician", "cabling", "installator", "atm", "paybox", "hardware", "მემონტაჟე", "ინსტალატორი", "ტექნიკოსი"]):
            role_counter["Hardware & Field Technician"] += 1
            assigned = True
        
        elif any(x in t for x in ["support", "helpdesk", "admin", "specialist", "network", "it", "მხარდაჭერა", "სპეციალისტი"]):
            if "manager" in t or "sales" in t or "project" in t:
                role_counter["Product & Business"] += 1
            else:
                role_counter["IT Support & Infrastructure"] += 1
            assigned = True

        elif any(x in t for x in ["data", "ai ", "analyst", "intelligence", "learning", "sql", "bi ", "მონაცემთა"]):
            if "business" in t: 
                role_counter["Product & Business"] += 1
            else:
                role_counter["Data, AI & Analytics"] += 1
            assigned = True

        elif any(x in t for x in ["qa", "quality", "test", "automation"]):
            role_counter["QA & Testing"] += 1
            assigned = True

        elif any(x in t for x in ["devops", "cloud", "sre", "linux"]):
            role_counter["DevOps & Cloud"] += 1
            assigned = True

        elif any(x in t for x in ["frontend", "react", "angular", "vue", "ios", "android", "mobile", "flutter", "ui/ux", "design"]):
            role_counter["Frontend, Mobile & Design"] += 1
            assigned = True

        elif any(x in t for x in ["developer", "engineer", "software", "java", ".net", "php", "python", "node", "c#", "დეველოპერი"]):
            role_counter["Software Engineering (Backend/Fullstack)"] += 1
            assigned = True

        elif any(x in t for x in ["manager", "owner", "product", "agile", "scrum"]):
            role_counter["Product & Business"] += 1
            assigned = True
        
        elif any(x in t for x in ["lecturer", "teacher", "professor", "მასწავლებელი", "ლექტორი"]):
            role_counter["Academic & Training"] += 1
            assigned = True

        if not assigned:
            role_counter["Other"] += 1

    total = len(unique_jobs)
    
    print("="*60)
    print(f" (Number of jobs mentioning these skills)")
    print("="*60)
    
    sorted_tech = tech_counter.most_common()
    for tech, count in sorted_tech:
        print(f"{tech:<20} | {count:3} jobs |")

    print("\n" + "="*60)
    print(f"JOB ROLE BREAKDOWN")
    print("="*60)
    
    for cat, count in role_counter.most_common():
        percent = (count / total) * 100
        print(f"{cat:<35} | {count:3} | {percent:4.1f}%")

    print("\n" + "="*60)
    print(f"JUNIOR ROLES ({len(junior_roles)})")
    print("="*60)
    for r in sorted(list(set(junior_roles))):
        print(f" -> {r}")

if __name__ == "__main__":
    analyze_market_v6("market_data.txt")