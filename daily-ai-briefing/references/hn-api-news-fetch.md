# Hacker News API for AI News Fetching

## Why HN API?

HN is a curated tech community. AI news naturally surfaces with community voting. The API is:
- Structured JSON (no scraping)
- No authentication needed
- Fast and reliable (Firebase + Algolia)
- Good coverage of AI/model releases, policy, safety

## API 1: HN Firebase API (Top Stories)

Best for: getting the current front page filtered by AI keywords.

```python
import urllib.request, json

# Step 1: Get top story IDs (returns ~500 IDs)
req = urllib.request.Request("https://hacker-news.firebaseio.com/v0/topstories.json")
top_ids = json.loads(urllib.request.urlopen(req, timeout=15).read())

# Step 2: Fetch individual stories (top 80 is usually enough)
ai_keywords = [
    "ai", "gpt", "llm", "openai", "anthropic", "google", "gemini", "claude",
    "machine learning", "neural", "deepseek", "mistral", "gemma", "model",
    "agent", "copilot", "cursor", "chatbot", "grok", "nvidia", "gpu",
    "vllm", "transformer", "inference", "training", "hallucination",
    "alignment", "safety", "regulation"
]

stories = []
for sid in top_ids[:80]:
    try:
        req2 = urllib.request.Request(f"https://hacker-news.firebaseio.com/v0/item/{sid}.json")
        with urllib.request.urlopen(req2, timeout=5) as resp2:
            item = json.loads(resp2.read())
            title = item.get("title", "")
            if any(kw in title.lower() for kw in ai_keywords):
                stories.append({
                    "title": title,
                    "points": item.get("score", 0),
                    "url": item.get("url", ""),
                    "comments": item.get("descendants", 0),
                })
    except:
        pass

stories.sort(key=lambda x: -x["points"])
```

**Pros**: Gets the actual front page, community-curated, no rate limits.
**Cons**: Slower (80 individual HTTP calls), only shows what's currently trending.

## API 2: HN Algolia API (Search)

Best for: keyword search across recent stories, supplementing Firebase.

```python
import urllib.request, json, re

# Search for AI-related stories
queries = ["AI", "LLM", "ChatGPT", "Claude", "Gemma", "Grok", "Copilot", "vLLM"]
all_stories = []

for q in queries:
    try:
        url = f"https://hn.algolia.com/api/v1/search?query={q}&tags=story&hitsPerPage=15&numericFilters=points>30"
        req = urllib.request.Request(url)
        with urllib.request.urlopen(req, timeout=15) as resp:
            raw = resp.read().decode('utf-8', errors='replace')
            raw = re.sub(r'[\x00-\x1f\x7f-\x9f]', ' ', raw)  # Clean control chars
            data = json.loads(raw)
            for hit in data.get("hits", []):
                if hit.get("created_at", "") >= "2026-06-01":  # Date filter
                    all_stories.append({
                        "title": hit.get("title", ""),
                        "points": hit.get("points", 0),
                        "url": hit.get("url", ""),
                        "comments": hit.get("num_comments", 0),
                    })
    except:
        pass

# Deduplicate
seen = set()
unique = []
for s in sorted(all_stories, key=lambda x: -x["points"]):
    if s["title"] not in seen:
        seen.add(s["title"])
        unique.append(s)
```

**Pros**: Search by keyword, date filtering, sort by points, broader coverage.
**Cons**: May return older stories without date filter, JSON control characters possible.

## API 3: Targeted Topic Searches

Best for: filling gaps in specific categories (regulation, safety, specific companies).

```python
targeted_queries = [
    "AI regulation", "AI safety", "OpenAI", "Anthropic Claude",
    "Google AI", "AI startup funding", "AI agent"
]
```

Use `numericFilters=created_at_i>TIMESTAMP` for precise date filtering.

## Category Keyword Mapping

| Category | Filter Keywords |
|----------|----------------|
| Policy/Regulation | policy, regulation, law, sue, executive order, ban, congress |
| Model Updates | model, gpt, claude, gemini, llama, release, launch, gemma, grok, deepseek |
| Applications | healthcare, education, business, enterprise, coding, copilot, agent |
| Research | research, study, paper, breakthrough, math, physics, science |
| Market | stock, market, investment, funding, IPO, chip, GPU, shortage |
| Safety/Ethics | safety, ethics, bias, privacy, alignment, hack, vulnerability, worm |

## Performance Notes

- Firebase API: ~1-2s for top IDs + ~30-60s for 80 individual fetches
- Algolia API: ~1-2s per query, ~10-15s for 8 queries
- Total: ~30-75s for a full report
- No rate limiting observed on either API

## Last Verified

2026-06-04 — Both APIs working reliably, CNN scraping completely broken.
