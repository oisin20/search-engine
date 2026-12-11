from flask import Flask, render_template_string, request
from whoosh.index import open_dir
from whoosh.qparser import MultifieldParser
from datetime import datetime
from whoosh.query import And, DateRange

#create the flask app
app = Flask(__name__)

#open the index built by the crawler
ix = open_dir("indexdir")

#added my own image for background, skyblue for accents and text
PAGE_HTML = """
<!doctype html>
<title>Quick Search</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>
  body {
    font-family: Arial, Helvetica, sans-serif;
    color: #eef3f6;
    max-width: 700px;
    margin: 0 auto;
    padding: 48px 16px;
    min-height: 100vh;
    background: linear-gradient(#10141899, #101418cc), url("/static/bg.jpg") center / cover fixed #101418;
  }
  h1 { text-align: center; color: #8fd3f4; }

  form { display: flex; gap: 8px; flex-wrap: wrap; align-items: flex-end; }
  input, select, button { padding: 12px 16px; font-size: 1rem; font-family: inherit; border-radius: 24px; border: 1px solid #ffffff33; background: #10141880; color: #fff; outline: none; }
  input { flex: 1; min-width: 200px; }
  input:focus, select:focus { border-color: #8fd3f4; }
  option { color: #000; }
  button { background: #8fd3f4; border-color: #8fd3f4; color: #101418; font-weight: bold; cursor: pointer; }
  button:hover { background: #b8e6fb; }
  .sort { display: flex; flex-direction: column; gap: 4px; font-size: 0.8rem; color: #c3ccd2; }

  .hit { background: #10141899; border: 1px solid #ffffff22; border-radius: 10px; padding: 14px 18px; margin-top: 14px; }
  .hit a { color: #8fd3f4; text-decoration: none; }
  .hit a:hover { text-decoration: underline; color: #b8e6fb; }
  .hit p { margin: 6px 0 0; color: #d3dade; font-size: 0.9rem; }
  .none { text-align: center; color: #c3ccd2; margin-top: 32px; }
</style>

<h1>Quick Search</h1>

<form action="/search">
  <input name="q" value="{{ q }}" placeholder="Search..." autofocus>
  <label class="sort">
    Sort by
    <select name="sort">
      <option value="">Relevance</option>
      <option value="newest" {% if sort == "newest" %}selected{% endif %}>Newest first</option>
      <option value="oldest" {% if sort == "oldest" %}selected{% endif %}>Oldest first</option>
    </select>
  </label>
  <button>Search</button>
</form>

{% for h in hits %}
  <div class="hit">
    <h3><a href="{{ h.url }}">{{ h.title }}</a></h3>
    {% if h.publish_date %}<small>{{ h.publish_date.strftime("%d %b %Y") }}</small>{% endif %}
    <p>{{ h.content[:150] }}...</p>
  </div>
{% endfor %}

{% if q and not hits %}<p class="none">No search results found</p>{% endif %}
"""

#home page, just empty search bar
@app.get("/")
def home():
    return render_template_string(PAGE_HTML, q="", date="", hits=[])

#search page
@app.get("/search")
def search():
    q = request.args.get("q", "").strip()
    sort = request.args.get("sort", "")   #sorting by date
    hits = []
    if q:
        with ix.searcher() as searcher:
            query = MultifieldParser(["title", "content"], ix.schema).parse(q)
            if sort == "newest":
                results = searcher.search(query, limit=20, sortedby="publish_date", reverse=True)
            elif sort == "oldest":
                results = searcher.search(query, limit=20, sortedby="publish_date")
            else:
                results = searcher.search(query, limit=20)   #relevance
            hits = [h.fields() for h in results]   
    return render_template_string(PAGE_HTML, q=q, sort=sort, hits=hits)

if __name__ == "__main__":
    app.run(debug=True)