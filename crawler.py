import re
import requests
from urllib.parse import urldefrag, urljoin
from bs4 import BeautifulSoup

#store everything we'll need
root = "https://docs.python.org/3/"
agenda = [root]
visited = set()
index = {}

#clean text
def tokenize(text: str) -> list[str]:
    return re.findall(r"\b\w+\b", text.lower())

#main loop
while agenda:
    url = agenda.pop()

    if url in visited:
        continue
    visited.add(url) #add to visited so no repeat visits

    try:
        r = requests.get(
            url,
            headers={"User-Agent": "Mozilla/5.0"},
            timeout=15,
        )
    except requests.RequestException as exc: #handle exceptions
        print("Request failed:", url, exc)
        continue

    print("Get", r.status_code, r.url)
    if r.status_code != 200:
        continue

    # find links to crawl
    soup = BeautifulSoup(r.content, "html.parser")
    for link in soup.select("a[href]"):
        target, _ = urldefrag(urljoin(r.url, link["href"]))
        if target == root or target.startswith(root + "/"):
            if target not in visited and target not in agenda: #add link to list if not already
                agenda.append(target) 
                

    # extract visible text and index unique words 
    text_soup = BeautifulSoup(r.text, "html.parser")
    for tag in text_soup(["script", "style", "noscript"]):
        tag.decompose()

    text = text_soup.get_text(separator=" ", strip=True)
    unique_words = set(tokenize(text))

    for word in unique_words:
        index.setdefault(word, []).append(r.url) #add to index

#test
print(len(index))
for word, urls in list(index.items())[:5]:
    print(word, urls[:2])