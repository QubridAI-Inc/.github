"""Writes Qubrid's GitHub and Hugging Face pages from the live data on www.qubrid.com.

    python3 update.py profile  DIR    profile/README.md and huggingface/README.md
    python3 update.py cookbook DIR    README.md and MODELS.md

Stops without changing a file if the site's data looks wrong, so an outage can't empty a page.
"""
import json
import re
import sys
import urllib.request
import xml.etree.ElementTree as ET
from datetime import date
from pathlib import Path

SITE = "https://www.qubrid.com"
API = "https://api.qubrid.com/api/v1"
GITHUB = "https://github.com/QubridAI-Inc"

# Older versions, left out of these pages. They are still on the website.
OLDER = set("""qwen3.5-plus qwen3.5-397b-a17b qwen3.5-plus-2026-02-15 qwen3.5-plus-2026-04-20 qwen3.5-27b qwen3.5-35b-a3b
qwen3.5-122b-a10b qwen3.5-flash qwen3.5-flash-2026-02-23 qwen3.6-flash qwen-flash qwen-flash-2025-07-28 qwen3-coder-flash
qwen3-coder-flash-2025-07-28 qwen3-vl-plus qwen-plus qwen-plus-2025-12-01 qwen-plus-latest qwen-plus-2025-07-14
qwen-plus-2025-04-28 qwen-plus-2025-01-25 qwen-max glm-5 kimi-k2.5""".split())
VARIANT = re.compile(r"highspeed|prime|legal|preview|fast|\d{4}$|embedding|ocr", re.I)

COMMON_WORDS = set("a an and the of to for in on with vs is how what why your guide complete developer api pricing cost per 1m "
                   "tokens benchmarks official independent results ultimate best open source model models ai".split())


def get(url):
    request = urllib.request.Request(url, headers={"User-Agent": "qubrid-pages-update"})
    with urllib.request.urlopen(request, timeout=30) as reply:
        return reply.read().decode()


def text(value):
    """Plain text that can't break a table, add HTML or start a link."""
    return re.sub(r"\s+", " ", re.sub(r"[<>|`\[\]]", "", str(value))).strip()


def money(value):
    return "$" + (f"{value:.3f}".rstrip("0").ljust(4, "0") if value < 0.1 else f"{value:.2f}")


def load_models():
    models = []
    for m in json.loads(get("https://api.qubrid.com/api/public/models"))["models"]:
        price = m.get("price") or {}
        if not m.get("available") or price.get("input") is None:
            continue
        if not re.fullmatch(r"[\w./:-]{2,120}", m["api_model_id"]) or not re.fullmatch(r"[a-z0-9.-]{2,100}", m["slug"]):
            raise SystemExit(f"Unexpected model ID or address: {m['api_model_id']!r}")
        if m["api_model_id"] not in OLDER:
            models.append(m)
    if len(models) < 30:
        raise SystemExit(f"Only {len(models)} models came back, so nothing was changed.")
    return sorted(models, key=lambda m: (m.get("released_on") or "", m["name"]), reverse=True)


def load_site():
    """The introduction and the main links, from llms.txt, and the newest blog posts, from the feed."""
    llms = get(SITE + "/llms.txt")
    usage = re.search(r"^Usage is prepaid.*$", llms, re.M)
    start = llms.split("## Start here", 1)[-1].split("\n## ", 1)[0]
    links = re.findall(r"^- \[([^\]]+)\]\((https://www\.qubrid\.com/[\w/.-]+)\)(?:: (.+))?$", start, re.M)
    atom = "{http://www.w3.org/2005/Atom}"
    posts = []
    feed = get(SITE + "/feed/atom")
    if "<!DOCTYPE" in feed or "<!ENTITY" in feed:
        raise SystemExit("The blog feed isn't a plain feed, so nothing was changed.")
    for entry in ET.fromstring(feed).iter(atom + "entry"):
        link = entry.find(atom + "link").get("href", "")
        if re.fullmatch(r"https://www\.qubrid\.com/blog/[\w-]+", link):
            posts.append((entry.findtext(atom + "published") or entry.findtext(atom + "updated"), text(entry.findtext(atom + "title")), link))
    if not usage or len(links) < 4 or not posts:
        raise SystemExit("The site's introduction, links or blog posts are missing, so nothing was changed.")
    newest, seen = [], set()
    for post in sorted(posts, reverse=True):          # one post per subject: each names its model in the address
        subject = set(re.findall(r"[a-z0-9.]+", post[2].rsplit("/", 1)[1])) - COMMON_WORDS
        if len(subject & seen) < 2 and len(newest) < 4:
            newest.append(post)
            seen |= subject
    return text(usage[0]), links, newest


def context(tokens):
    if not tokens:
        return ""
    return f"{tokens / 1_000_000:.0f}M" if tokens >= 950_000 else f"{round(tokens / 1024) if tokens % 1024 == 0 else round(tokens / 1000)}K"


def prices(m):
    return money(m["price"]["input"]), money(m["price"]["output"]) if m["price"].get("output") else "-"


def popular(models):
    """The chat models with free calls, then the newest model of each maker."""
    chat = [m for m in models if not VARIANT.search(m["slug"]) and "embeddings" not in m["capabilities"]]
    rows, makers = [m for m in chat if m.get("free_calls") and "safety" not in m["slug"]], set()
    makers.update(m["maker"] for m in rows)
    for m in chat:
        if m["maker"] not in makers:
            makers.add(m["maker"])
            rows.append(m)
    return rows[:8]


def popular_table(models):
    lines = ["| Model | Made by | Context | Input / output per 1M tokens | Model ID |", "|---|---|---|---|---|"]
    for m in popular(models):
        free = f" ({m['free_calls']} free calls)" if m.get("free_calls") else ""
        lines.append(f"| [{text(m['name'])}]({SITE}/models/{m['slug']}){free} | {text(m['maker'])} | {context(m['context_tokens'])} "
                     f"| {' / '.join(prices(m))} | `{m['api_model_id']}` |")
    return "\n".join(lines)


QUICKSTART = f'''Qubrid's API works with the OpenAI SDK. Change the base URL and the key, and keep your code.

```python
import os
from openai import OpenAI

client = OpenAI(
    base_url="{API}",
    api_key=os.environ["QUBRID_API_KEY"],
)

reply = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[{{"role": "user", "content": "Write a haiku about GPUs."}}],
)
print(reply.choices[0].message.content)
```'''


def main_links(links):
    return "\n".join(f"- [{text(name)}]({url})" + (f": {text(about)}" if about else "") for name, url, about in links)


def blog(posts):
    return "\n".join(f"- [{title}]({url})" for _, title, url in posts)


def profile(models, usage, links, posts):
    makers = len({m["maker"] for m in models})
    top = f"[Website]({SITE}) · [Models]({SITE}/models) · [Docs]({SITE}/docs) · [Pricing]({SITE}/pricing) · [Get an API key]({SITE}/console)"
    body = f'''## Start in two minutes

{QUICKSTART}

{usage}

## Popular models

{popular_table(models)}

[See all {len(models)} current models from {makers} makers]({GITHUB}/qubrid-cookbook/blob/main/MODELS.md)

## Code to copy

The [Qubrid Cookbook]({GITHUB}/qubrid-cookbook) has short, complete examples: chat, streaming, tool calling, JSON output, RAG, embeddings and images.

## Explore

{main_links(links)}

## New on the blog

{blog(posts)}

Questions? [Discord](https://discord.com/invite/Btsqxa6ZnQ) · [X](https://x.com/Qubrid_AI) · [Contact us]({SITE}/contact)
'''
    raw = "https://raw.githubusercontent.com/QubridAI-Inc/.github/main/profile"
    github = f'''<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="{raw}/qubrid-dark.png">
  <img src="{raw}/qubrid-light.png" alt="Qubrid AI" width="320">
</picture>

### One API for open and frontier AI models, and the NVIDIA GPU servers to run your own

{top}

</div>

{body}'''
    hugging_face = f'''---
title: Qubrid AI
colorFrom: yellow
colorTo: red
sdk: static
pinned: false
short_description: One API for AI models, plus NVIDIA GPU servers
tags:
- qubrid-ai
- inference
- openai-compatible
- llm
- gpt-oss
- nemotron
- qwen
- deepseek
- gpu-servers
---

# Qubrid AI

**One API for open and frontier AI models, and the NVIDIA GPU servers to run your own.**

{top}

{body.replace("Questions? ", f"Questions? [GitHub]({GITHUB}) · ")}'''
    return {"profile/README.md": github, "huggingface/README.md": hugging_face}


def cookbook(models, usage, links, posts):
    readme = f'''# Qubrid Cookbook: OpenAI-compatible API examples

Short, complete examples for calling open and frontier AI models through one OpenAI-compatible API: GPT-OSS, Nemotron, Qwen, DeepSeek, Kimi, GLM, MiniMax and more. Each file runs on its own, with no framework.

[Get an API key]({SITE}/console) · [Models and prices](MODELS.md) · [Docs]({SITE}/docs) · [Discord](https://discord.com/invite/Btsqxa6ZnQ)

## Set up

1. Create a key in the [console]({SITE}/console). {usage}
2. Put it in your environment: `export QUBRID_API_KEY="your key"`
3. Install the OpenAI SDK: `pip install openai` or `npm install openai`. The cURL examples need nothing else.

## Examples

| What it does | Python | JavaScript | cURL |
|---|---|---|---|
| Ask a model a question | [chat.py](python/chat.py) | [chat.mjs](javascript/chat.mjs) | [chat.sh](curl/chat.sh) |
| Show the answer as it is written | [stream.py](python/stream.py) | [stream.mjs](javascript/stream.mjs) | [stream.sh](curl/stream.sh) |
| Let the model call your functions | [tools.py](python/tools.py) | [tools.mjs](javascript/tools.mjs) | |
| Get answers as JSON you can trust | [json_output.py](python/json_output.py) | | |
| Answer questions from your documents (RAG) | [rag.py](python/rag.py) | | |
| Compare text by meaning (embeddings) | [embeddings.py](python/embeddings.py) | [embeddings.mjs](javascript/embeddings.mjs) | [embeddings.sh](curl/embeddings.sh) |
| Ask about an image | [vision.py](python/vision.py) | [vision.mjs](javascript/vision.mjs) | [vision.sh](curl/vision.sh) |
| Compare models on speed and cost | [compare_models.py](python/compare_models.py) | | |

Everything except the image example works with the free calls of a new account.

## Popular models

{popular_table(models)}

[All {len(models)} current models, with prices and model IDs](MODELS.md)

## Switch from OpenAI or OpenRouter

Change two lines, and set `model` to a [Qubrid model ID](MODELS.md):

```python
client = OpenAI(
    base_url="{API}",
    api_key=os.environ["QUBRID_API_KEY"],
)
```

More: [coming from OpenRouter]({SITE}/openrouter-alternative) · [use Qubrid in Cursor]({SITE}/docs/cursor) · [in Continue]({SITE}/docs/continue) · [API reference]({SITE}/docs/api-reference)

## Read more

{blog(posts)}

Found a problem, or missing an example? Open an issue. Licensed under [MIT](LICENSE).
'''
    lines = [f'''# AI model API prices, context and model IDs

{len(models)} current models on Qubrid's OpenAI-compatible API, newest first. This list is updated every day from [qubrid.com]({SITE}/models), which also has older versions.

Prices are in US dollars per 1 million tokens. Some models cost more for long inputs; the model's page has the details.

| Model | Made by | Released | Open weights | Context | Input | Output | Model ID |
|---|---|---|---|---|---|---|---|''']
    for m in models:
        before, after = prices(m)
        lines.append(f"| [{text(m['name'])}]({SITE}/models/{m['slug']}) | {text(m['maker'])} | {text(m.get('released_on') or '')} | "
                     f"{'Yes' if m.get('open_weights') else 'No'} | {context(m['context_tokens'])} | {before} | {after} | `{m['api_model_id']}` |")
    return {"README.md": readme, "MODELS.md": "\n".join(lines) + "\n"}


def main():
    page, folder = sys.argv[1], Path(sys.argv[2])
    build = {"profile": profile, "cookbook": cookbook}[page]
    for name, content in build(load_models(), *load_site()).items():
        path = folder / name
        changed = not path.exists() or path.read_text() != content
        if changed:
            path.write_text(content)
        print(f"{date.today()} {name}: {'updated' if changed else 'no change'}")


if __name__ == "__main__":
    main()
