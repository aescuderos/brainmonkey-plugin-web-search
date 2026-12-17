# BrainMonkey Web Search

Optional [BrainMonkey](https://github.com/aescuderos/brainmonkey) plugin that
searches DuckDuckGo Lite and returns titles, links and snippets. In the
interactive interface it can also ask the built-in page reader to inspect
up to two results, subject to the same permissions and request limits.

## Requirements and installation

Linux, Python 3, Bubblewrap, enabled Linux user namespaces, and a working
BrainMonkey checkout are required. No extra Python dependencies are required.
From the BrainMonkey root:

```sh
git submodule update --init plugin_sources/web_search
python3 package_plugins.py web_search
python3 brainmonkey.py
```

Restart BrainMonkey after building the archive. In **Tools**, enable **Web
search**. If the archive already exists, use `--replace` only when you intend
to replace it; a changed package must be re-enabled.

## Usage and permissions

Ask the assistant to research a topic. It passes a 1–300 character `consulta`
to `buscar_web`. BrainMonkey asks before contacting each new domain; saved
permissions can be revoked in **Permissions**. Search queries are sent to
DuckDuckGo. Automatic page reading can be disabled independently, and requires
the built-in page-reading tool. Results are untrusted; verify claims and links.

DuckDuckGo may block requests or change its HTML format. The plugin does not
execute JavaScript, and private or reserved destinations are blocked by the
host. See the main README for domain permissions and research limits.

## Implementation and tests

`plugin.json` declares the model tool and the `http_get`, `binary_chunk` and
`try_read_page` broker capabilities. `main.py` parses the search results;
all network and page access goes through BrainMonkey's permission broker.
The host runs the plugin in a network-isolated Bubblewrap sandbox; this reduces
risk but is not a guarantee of safety.

Run the BrainMonkey tests from the main checkout as described in its README.
This repository contains source only, not a prebuilt archive.
