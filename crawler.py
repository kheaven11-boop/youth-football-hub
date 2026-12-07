import json
from datetime import datetime
import requests
from bs4 import BeautifulSoup

SOURCES = [
    {"org": "한국유소년축구연합회(KYFF)", "url": "https://kyff.kr/association_news", "region": "보은"},
    {"org": "한국유소년축구교육원", "url": "https://www.nyses.or.kr/", "region": "보은"},
]

KEYWORDS = ["유소년", "U12", "U-12", "스토브", "대회", "전지훈련", "동계"]

def detect_region(title: str, default_region: str) -> str:
    for r in ["거창", "보은", "포천", "양양", "영덕", "진안", "서귀포"]:
        if r in title:
            return r
    return default_region

def detect_category(title: str) -> str:
    if "스토브" in title:
        return "스토브리그"
    if "전지훈련" in title or "동계" in title:
        return "동계훈련"
    return "대회"

def collect_events():
    headers = {"User-Agent": "Mozilla/5.0"}
    events = []
    seen = set()
    idx = 1

    for src in SOURCES:
        try:
            resp = requests.get(src["url"], headers=headers, timeout=12)
            resp.raise_for_status()
            soup = BeautifulSoup(resp.text, "html.parser")

            for a in soup.select("a"):
                title = " ".join(a.get_text(" ", strip=True).split())
                if not (6 <= len(title) <= 120):
                    continue
                if not any(k.lower() in title.lower() for k in KEYWORDS):
                    continue

                href = a.get("href", "")
                if href.startswith("/"):
                    base = "/".join(src["url"].split("/")[:3])
                    href = base + href
                elif href and not href.startswith("http"):
                    href = src["url"].rstrip("/") + "/" + href.lstrip("/")

                key = f"{title}|{href}"
                if key in seen:
                    continue
                seen.add(key)

                region = detect_region(title, src["region"])
                events.append({
                    "id": idx,
                    "category": detect_category(title),
                    "status": "모집중",
                    "hasU12": True,
                    "org": src["org"],
                    "title": title,
                    "region": region,
                    "venue": f"{region} 일원",
                    "eventDate": "공고 원문 확인",
                    "recruitPeriod": "모집 공고 확인",
                    "ageGroup": "U-12 포함 유소년",
                    "fee": "공고 기준 안내",
                    "contact": src["org"],
                    "totalTeams": 24,
                    "currentTeams": 0,
                    "url": href or src["url"],
                    "crawled_at": datetime.now().strftime("%Y-%m-%d %H:%M")
                })
                idx += 1
        except Exception as e:
            print(f"[수집 오류 - {src['org']}] {e}")

    return events

if __name__ == "__main__":
    crawled = collect_events()
    data = {
        "updated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "count": len(crawled),
        "events": crawled
    }
    with open("events_data.json", "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    print(f"총 {len(crawled)}건 저장 완료")
