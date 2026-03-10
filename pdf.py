import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# 讀取你之前產出的清理後 JSON
with open("uic_knowledge_cleaned.json", "r", encoding="utf-8") as f:
    data = json.load(f)

pdf_links = []

headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

for item in data:
    try:
        res = requests.get(item["url"], headers=headers, timeout=10)
        soup = BeautifulSoup(res.text, "html.parser")
        for a in soup.find_all("a", href=True):
            href = a["href"]
            if href.lower().endswith(".pdf"):
                full_url = urljoin(item["url"], href)
                pdf_links.append({
                    "page_url": item["url"],
                    "pdf_url": full_url
                })
    except Exception as e:
        print(f"錯誤：{item['url']} - {e}")

# 輸出結果
with open("uic_pdf_links.json", "w", encoding="utf-8") as f:
    json.dump(pdf_links, f, ensure_ascii=False, indent=2)

print(f"已找到 {len(pdf_links)} 筆 PDF 附件連結，儲存於 uic_pdf_links.json")

import json

# 讀取原始 JSON 檔案
with open("uic_knowledge.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# 過濾條件：去除 Page Not Found 或內容過短的項目
cleaned = [
    item for item in data
    if "not found" not in item["title"].lower()

]

# 儲存為新檔案
with open("uic_knowledge_cleaned.json", "w", encoding="utf-8") as f:
    json.dump(cleaned, f, ensure_ascii=False, indent=2)

print(f"完成！已清除 {len(data) - len(cleaned)} 筆無效資料，共保留 {len(cleaned)} 筆有效內容。")

import requests
from io import BytesIO
from PyPDF2 import PdfReader
import json

# 載入你先前產生的 PDF 附件清單
with open("uic_pdf_links.json", "r", encoding="utf-8") as f:
    pdf_list = json.load(f)

extracted_docs = []

# 嘗試逐筆下載並解析 PDF
for entry in pdf_list:
    pdf_url = entry["pdf_url"]
    try:
        print(f"正在下載：{pdf_url}")
        response = requests.get(pdf_url, timeout=15)
        if response.status_code == 200:
            reader = PdfReader(BytesIO(response.content))
            text = "\n".join(page.extract_text() for page in reader.pages if page.extract_text())
            if text.strip():
                extracted_docs.append({
                    "url": pdf_url,
                    "source_page": entry["page_url"],
                    "content": text[:10000]  # 限制長度避免過大
                })
    except Exception as e:
        print(f"錯誤：{pdf_url} - {e}")

# 輸出為 JSON 檔案
with open("uic_pdf_documents.json", "w", encoding="utf-8") as f:
    json.dump(extracted_docs, f, ensure_ascii=False, indent=2)

print(f"完成！共儲存 {len(extracted_docs)} 筆 PDF 文字資料")
