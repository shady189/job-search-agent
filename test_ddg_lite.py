import requests
from bs4 import BeautifulSoup
import json
def search(query, max_results=5):
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
    data = {"q": query}
    try:
        res = requests.post("https://html.duckduckgo.com/html/", data=data, headers=headers)
        soup = BeautifulSoup(res.text, "html.parser")
        results = []
        for a in soup.find_all("a", class_="result__url"):
            results.append({"url": a.get("href"), "title": a.text.strip()})
            if len(results) >= max_results:
                break
        return json.dumps(results)
    except Exception as e:
        return f"Error: {e}"
print(search("Distributed Systems & GenAI architect jobs"))
