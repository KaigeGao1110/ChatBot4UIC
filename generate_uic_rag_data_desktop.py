
import requests
from bs4 import BeautifulSoup
import json
import time

urls = [
    "https://admissions.uic.edu",
    "https://admissions.uic.edu/apply-now",
    "https://admissions.uic.edu/contact-us",
    "https://admissions.uic.edu/graduate-professional",
    "https://admissions.uic.edu/undergraduate",
    "https://admissions.uic.edu/undergraduate/tuition-financial-aid",
    "https://applygrad.uic.edu/portal/programs",
    "https://business.uic.edu",
    "https://business.uic.edu/graduate-programs",
    "https://business.uic.edu/graduate-programs/master-of-science-in-accounting",
    "https://business.uic.edu/graduate-programs/master-of-science-in-business-analytics",
    "https://business.uic.edu/graduate-programs/master-of-science-in-finance",
    "https://business.uic.edu/graduate-programs/master-of-science-in-management-information-systems",
    "https://business.uic.edu/graduate-programs/master-of-science-in-marketing",
    "https://business.uic.edu/graduate-programs/mba",
    "https://business.uic.edu/about",
    "https://catalog.uic.edu",
    "https://catalog.uic.edu/ucat/academic-calendar/",
    "https://catalog.uic.edu/ucat/colleges-depts/business/",
    "https://catalog.uic.edu/ucat/colleges-depts/engineering/",
    "https://catalog.uic.edu/ucat/degree-programs/",
    "https://catalog.uic.edu/ucat/admissions/graduate-admissions/",
    "https://cs.uic.edu/graduate",
    "https://cs.uic.edu/graduate/admissions",
    "https://cs.uic.edu/graduate/ms-cs-program",
    "https://cs.uic.edu/graduate/phd-program",
    "https://engineering.uic.edu",
    "https://engineering.uic.edu/about/college-leadership/",
    "https://engineering.uic.edu/admissions/graduate/",
    "https://engineering.uic.edu/admissions/undergraduate/",
    "https://engineering.uic.edu/coe-departments/",
    "https://engineering.uic.edu/graduate/overview/",
    "https://engineering.uic.edu/graduate/programs/",
    "https://engineering.uic.edu/undergraduate/majors-and-minors/",
    "https://engineering.uic.edu/student-affairs/academic-advising/",
    "https://grad.uic.edu",
    "https://grad.uic.edu/admissions",
    "https://grad.uic.edu/admissions/checklist/",
    "https://grad.uic.edu/admissions/deadlines/",
    "https://grad.uic.edu/about/contact-us/",
    "https://jobs.uic.edu",
    "https://las.uic.edu",
    "https://las.uic.edu/academics/undergraduate-programs/",
    "https://las.uic.edu/faculty-staff-resources/",
    "https://my.uic.edu",
    "https://uic.edu",
    "https://uic.edu/admissions-aid/",
    "https://uic.edu/academics/programs-of-study/",
    "https://uic.edu/about/",
    "https://uic.edu/campus-life/student-resources/",
    "https://uic.edu/student-life",
    "https://uic.edu/student-life/student-services/",
    "https://uic.edu/health-and-wellness/",
    "https://uic.edu/schools-colleges/",
    "https://uic.edu/schools-colleges/business/",
    "https://uic.edu/schools-colleges/engineering/",
    "https://uic.edu/schools-colleges/liberal-arts-sciences/",
    "https://admissions.uic.edu/international",
    "https://admissions.uic.edu/visit",
    "https://admissions.uic.edu/explore-uic",
    "https://admissions.uic.edu/international/english-proficiency",
    "https://admissions.uic.edu/apply-now/international",
    "https://admissions.uic.edu/undergraduate/application-process",
    "https://admissions.uic.edu/undergraduate/freshman",
    "https://admissions.uic.edu/undergraduate/transfer",
    "https://admissions.uic.edu/undergraduate/freshman/requirements",
    "https://admissions.uic.edu/undergraduate/freshman/apply",
    "https://admissions.uic.edu/undergraduate/transfer/requirements",
    "https://admissions.uic.edu/undergraduate/transfer/apply",
    "https://grad.uic.edu/programs",
    "https://grad.uic.edu/programs/masters",
    "https://grad.uic.edu/programs/phd",
    "https://grad.uic.edu/financial-support",
    "https://grad.uic.edu/graduate-student-handbook",
    "https://grad.uic.edu/diversity",
    "https://grad.uic.edu/programs/masters/msba",
    "https://grad.uic.edu/programs/mba",
    "https://catalog.uic.edu/ucat/registration-records/",
    "https://catalog.uic.edu/ucat/academic-standing/",
    "https://catalog.uic.edu/ucat/degree-programs/bsba/",
    "https://catalog.uic.edu/ucat/degree-programs/msba/",
    "https://catalog.uic.edu/ucat/degree-programs/mba/",
    "https://catalog.uic.edu/gcat/graduate-college/",
    "https://catalog.uic.edu/gcat/grad-business/",
    "https://catalog.uic.edu/gcat/grad-engineering/",
    "https://catalog.uic.edu/gcat/grad-computer-science/",
    "https://catalog.uic.edu/gcat/grad-statistics/",
    "https://catalog.uic.edu/gcat/grad-marketing/",
    "https://catalog.uic.edu/gcat/grad-finance/",
    "https://catalog.uic.edu/gcat/grad-information-systems/",
    "https://business.uic.edu/faculty/",
    "https://business.uic.edu/news/",
    "https://business.uic.edu/contact/",
    "https://business.uic.edu/advising/",
    "https://business.uic.edu/undergraduate/",
    "https://business.uic.edu/undergraduate/programs/",
    "https://business.uic.edu/undergraduate/advising/"
]

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

results = []

for url in urls:
    try:
        print(f"Processing {url}")
        res = requests.get(url, headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        title = soup.title.string.strip() if soup.title else "No Title"
        texts = soup.find_all(["p", "li", "h1", "h2", "h3"])
        content = "\n".join(t.get_text(strip=True) for t in texts if t.get_text(strip=True))

        results.append({
            "url": url,
            "title": title,
            "content": content[:5000]
        })

        time.sleep(2)

    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        results.append({
            "url": url,
            "title": "ERROR",
            "content": f"Failed to fetch: {e}"
        })

with open(r"C:/Users/q9517/Desktop/uic_knowledge.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("完成！資料已儲存為 uic_knowledge.json（桌面）")
