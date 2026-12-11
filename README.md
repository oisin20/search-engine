# Quick Search

A search engine designed to crawl webpages. Created using Whoosh for indexing and Flask for the app.

## Setup

```
pip install -r requirements.txt
```

## Usage

1. Set 'root' and 'MAX_PAGES' at the top of crawler.py, then run the crawler to build the index:

   ```
   python crawler.py
   ```

2. Start the app:

   ```
   python search.py
   ```

3. Open http://127.0.0.1:5000 in your browser and search the root website.

Restart the app after every crawl, since each crawl replaces the index.

## Notes

- Pages without a detectable date can't be sorted by date.
- Background photo is my own, please don't use without permission.