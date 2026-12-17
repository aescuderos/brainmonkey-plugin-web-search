import base64
import json
import sys
from html.parser import HTMLParser
from urllib.parse import parse_qs, urlencode, urlparse


def call(name, arguments):
    print(json.dumps({"call": name, "arguments": arguments}, ensure_ascii=False), flush=True)
    return json.loads(json.loads(sys.stdin.readline())["response"])


def decode_result_url(url):
    parsed = urlparse(url)
    if (parsed.hostname in ("duckduckgo.com", "www.duckduckgo.com") or not parsed.netloc) and parsed.path == "/l/":
        url = parse_qs(parsed.query).get("uddg", [""])[0]
    parsed = urlparse(url)
    return url if parsed.scheme in ("http", "https") and parsed.hostname else None


class DuckDuckGoParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.results = []
        self.in_link = False
        self.in_snippet = False

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = attrs.get("class", "").split()
        if tag == "a" and "result-link" in classes:
            self.results.append({"title": "", "url": attrs.get("href", ""), "snippet": ""})
            self.in_link = True
        elif tag == "td" and "result-snippet" in classes and self.results:
            self.in_snippet = True

    def handle_endtag(self, tag):
        if tag == "a":
            self.in_link = False
        elif tag == "td":
            self.in_snippet = False

    def handle_data(self, data):
        if self.in_link:
            self.results[-1]["title"] += data
        elif self.in_snippet:
            self.results[-1]["snippet"] += data

    def normalized_results(self):
        results = []
        for result in self.results:
            url = decode_result_url(result["url"])
            title = " ".join(result["title"].split())
            if url and title:
                results.append({"title": title, "url": url, "snippet": " ".join(result["snippet"].split())[:500]})
        return results


arguments = json.loads(sys.stdin.readline())["arguments"]
query = arguments.get("consulta")
if not isinstance(query, str) or not query.strip() or len(query) > 300:
    raise ValueError("The search query must contain 1 to 300 characters.")
url = "https://lite.duckduckgo.com/lite/?" + urlencode({"q": query.strip()})
reply = call("http_get", {"url": url})
data = bytearray()
while len(data) < reply["size"]:
    part = call("binary_chunk", {"handle": reply["handle"], "offset": len(data)})
    chunk = base64.b64decode(part["data"], validate=True)
    if not chunk:
        raise ValueError("The web response ended unexpectedly.")
    data.extend(chunk)
parser = DuckDuckGoParser()
parser.feed(data.decode(reply["charset"], errors="replace"))
results = parser.normalized_results()[:5]
if not results:
    raise ValueError("DuckDuckGo returned no recognizable results; it may have blocked the search or changed its format.")
if reply["mode"] == "console":
    result = results
else:
    pages, errors = [], []
    seen = set()
    if not reply["auto_read"]:
        errors.append("Automatic page reading is disabled.")
    attempts = 0
    for item in results if reply["auto_read"] else []:
        if attempts >= 2:
            break
        url = item.get("url")
        if not isinstance(url, str) or url in seen:
            continue
        seen.add(url)
        outcome = call("try_read_page", {"url": url})
        if "page" in outcome:
            pages.append(outcome["page"])
            attempts += 1
        else:
            errors.append(outcome["error"])
            if not outcome["blocked"]:
                attempts += 1
    result = {"resultados": results, "paginas": pages, "errores": errors}
print(json.dumps({"result": result}, ensure_ascii=False), flush=True)
