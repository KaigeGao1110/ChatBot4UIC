import requests
from bs4 import BeautifulSoup
import json
import time

# URL 列表
urls = [
    "https://admissions.uic.edu",
    "https://admissions.uic.edu/apply-now",
    "https://admissions.uic.edu/contact-us",
    # ... (可繼續補上其他 URL)
]

# User-Agent 設定（模擬瀏覽器）
headers = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
}

# 儲存結果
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
            "content": content[:5000]  # 限制字數避免太大
        })

        time.sleep(2)

    except Exception as e:
        print(f"Failed to fetch {url}: {e}")
        results.append({
            "url": url,
            "title": "ERROR",
            "content": f"Failed to fetch: {e}"
        })

# 儲存為 JSON 檔案
with open("uic_knowledge.json", "w", encoding="utf-8") as f:
    json.dump(results, f, ensure_ascii=False, indent=2)

print("✅ 完成！資料已儲存為 uic_knowledge.json")