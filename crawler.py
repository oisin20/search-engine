import os
import requests
from urllib.parse import urldefrag, urljoin
from bs4 import BeautifulSoup
from whoosh.index import create_in
from whoosh.fields import *
import time
from datetime import datetime
from htmldate import find_date


#store everything we'll need
root = "https://docs.python.org/3/tutorial/ß"
agenda = [root]
visited = set()
schema = Schema(url=ID(stored=True, unique=True),
                title=TEXT(stored=True), content=TEXT(stored=True),
                                                      publish_date=DATETIME(stored=True, sortable=True))

#max pages crawler will visit 
MAX_PAGES= 200

# Create an index in the directory indexdr
os.makedirs("indexdir", exist_ok=True)
ix = create_in("indexdir", schema)
writer = ix.writer()

#create a session with 
session = requests.Session()
session.headers.update({
    "User-Agent": "StudentSearchProject/1.0 (https://github.com/oisin20/search-engine)",
    "Accept": "text/html",
})

#main loop
while agenda and len(visited) < MAX_PAGES: 
    url, _ = urldefrag(agenda.pop(0))
    if url in visited or not url.startswith(root):
        continue
    visited.add(url)

    try:
        r = session.get(url, timeout=10)
        if r.status_code != 200: #handle error
            continue
    except requests.RequestException:
        continue

    if "text/html" not in r.headers.get("content-type", ""): #skip non html pages
        continue

    #clean the page contents    
    soup = BeautifulSoup(r.text, "html.parser")

    #search for links, clean and add to agenda
    for a in soup.find_all("a", href=True):
        link, _ = urldefrag(urljoin(url, a["href"]))
        if link.startswith(root) and link not in visited:
            agenda.append(link)

    #get content
    for tag in soup(["script", "style"]):
        tag.decompose()
    title = soup.title.get_text(strip=True) if soup.title else url #get title else use url
    content = soup.get_text(" ", strip=True)


    #get the date for later filtering
    doc = dict(url=url, title=title, content=content)
    try:
        date = find_date(r.text, original_date=True) #find the earliest date instead of latest
        if date:
            doc["publish_date"] = datetime.strptime(date, "%Y-%m-%d") #convert string to dattime
    
    except Exception: #skip if no date found
        pass



    writer.update_document(**doc)

    
    time.sleep(0.5)  #pause to not stress server
#save
writer.commit()


    