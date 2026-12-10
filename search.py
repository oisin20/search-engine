from flask import Flask, render_template_string, request
from whoosh.index import open_dir
from whoosh.qparser import MultifieldParser

#create the flask app
app = Flask(__name__)

#open the index built by the crawler
ix = open_dir("indexdir")

#simple page template for now
PAGE_HTML = """
<form action="/search" method="get">
  <input name="q" value="{{ q }}" placeholder="Search..." autofocus>
  <button>Search</button>
</form>

{% for h in hits %}
  <div>
   <h3><a href="{{ h.url }}">{{ h.title }}</a></h3>
    <p>{{ h.content[:200] }}</p>
  </div>
{% endfor %}

{% if q and not hits %}<p>No results.</p>{% endif %}
"""

#home page, just empty search bar
@app.get("/")
def home():
    return render_template_string(PAGE_HTML, q="", hits=[])

#search page
@app.get("/search")
def search():
    #get the search text from the url
    q = request.args.get("q", "").strip()
    hits = []
    if q:
        with ix.searcher() as searcher:
            #search both title and content fields
            query = MultifieldParser(["title", "content"], ix.schema).parse(q)
            #hits into dicts so they can be used
            hits = [h.fields() for h in searcher.search(query, limit=20)]
    return render_template_string(PAGE_HTML, q=q, hits=hits)


if __name__ == "__main__":
    app.run(debug=True)