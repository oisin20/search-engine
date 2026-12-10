import re
import os
import requests
from urllib.parse import urldefrag, urljoin
from bs4 import BeautifulSoup
from whoosh.index import create_in
from whoosh.fields import *
import time

#store everything we'll need
root = "https://docs.python.org/3/"
agenda = [root]
visited = set()
schema = Schema(url=ID(stored=True, unique=True),
                title=TEXT(stored=True), content=TEXT(stored=True))

# Create an index in the directory indexdr
os.makedirs("indexdir", exist_ok=True)
ix = create_in("indexdir", schema)
writer = ix.writer()


#main loop
while agenda and len(visited) < 10: #keep low for testing
    url, _ = urldefrag(agenda.pop(0))
    if url in visited or not url.startswith(root):
        continue
    visited.add(url)

    try:
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=10)
        if r.status_code != 200:
            continue
    except requests.RequestException:
        continue

    if "text/html" not in r.headers.get("content-type", ""): #skip non html pages
        continue

    #clean the page contents    
    soup = BeautifulSoup(r.text, "html.parser")
    for tag in soup(["script", "style"]):
        tag.decompose()
    title = soup.title.string.strip() if soup.title and soup.title.string else url
    content = soup.get_text(" ", strip=True)
    writer.update_document(url=url, title=title, content=content)

    #search for links, clean and add to agenda
    for a in soup.find_all("a", href=True):
        link, _ = urldefrag(urljoin(url, a["href"]))
        if link.startswith(root) and link not in visited:
            agenda.append(link)
    
    time.sleep(0.5)  #pause to not stress server
#save
writer.commit()

#check
print(f"Indexed {len(visited)} pages.")
print(content[:200])

    