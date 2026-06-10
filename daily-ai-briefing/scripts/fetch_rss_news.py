#!/usr/bin/env python3
"""
Fetch AI news from RSS feeds. Returns structured JSON.
Usage: python3 fetch_rss_news.py [--limit N] [--json]

Reliable sources (tested 2026-06):
  - TechCrunch AI: works
  - Ars Technica: works
  - MIT Tech Review: works

Unreliable:
  - Google News RSS: SSL timeout from this machine
  - The Verge: SSL timeout
  - CNN: returns JS config garbage, not articles
"""

import urllib.request
import xml.etree.ElementTree as ET
import json
import sys
import re
from datetime import datetime

FEEDS = {
    "TechCrunch AI": "https://techcrunch.com/category/artificial-intelligence/feed/",
    "Ars Technica": "https://feeds.arstechnica.com/arstechnica/technology-lab",
    "MIT Tech Review": "https://www.technologyreview.com/feed/",
    "AI News": "https://www.artificialintelligence-news.com/feed/",
}

AI_KEYWORDS = [
    'ai', 'artificial intelligence', 'gpt', 'openai', 'claude', 'gemini', 'llm',
    'machine learning', 'deepmind', 'anthropic', 'meta ai', 'copilot', 'chatbot',
    'large language model', 'generative ai', 'ai model', 'neural', 'transformer',
    'trump', 'executive order', 'regulation', 'nvidia', 'gpu', 'training',
    'reasoning', 'agent', 'multimodal', 'diffusion', 'stable diffusion',
]

CATEGORY_KEYWORDS = {
    'policy': ['policy', 'regulation', 'law', 'sue', 'executive order', 'ban', 'congress', 'eu ai act'],
    'models': ['model', 'gpt', 'claude', 'gemini', 'llama', 'release', 'update', 'launch', 'reasoning'],
    'applications': ['healthcare', 'medical', 'education', 'business', 'enterprise', 'product', 'launch'],
    'research': ['research', 'study', 'paper', 'discovery', 'breakthrough', 'benchmark'],
    'market': ['stock', 'market', 'investment', 'funding', 'ipo', 'valuation', 'raise', 'billion'],
    'safety': ['safety', 'ethics', 'bias', 'privacy', 'alignment', 'danger', 'risk', 'vulnerability'],
}


def fetch_feed(name, url, timeout=10):
    """Fetch and parse a single RSS feed."""
    try:
        req = urllib.request.Request(url, headers={
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
        })
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            data = resp.read()
        tree = ET.fromstring(data)
        items = tree.findall('.//item')
        results = []
        for item in items:
            title = ''
            description = ''
            link = ''
            pub_date = ''
            for child in item:
                tag = child.tag.split('}')[-1] if '}' in child.tag else child.tag
                if tag == 'title' and child.text:
                    title = child.text.strip()
                elif tag == 'description' and child.text:
                    description = child.text.strip()[:200]
                elif tag == 'link' and child.text:
                    link = child.text.strip()
                elif tag == 'pubDate' and child.text:
                    pub_date = child.text.strip()
            if title:
                results.append({
                    'title': title,
                    'description': description,
                    'link': link,
                    'source': name,
                    'pub_date': pub_date,
                })
        return results
    except Exception as e:
        print(f"[WARN] {name}: {e}", file=sys.stderr)
        return []


def categorize(title):
    """Assign category based on title keywords."""
    title_lower = title.lower()
    for cat, keywords in CATEGORY_KEYWORDS.items():
        if any(kw in title_lower for kw in keywords):
            return cat
    return 'models'  # default


def is_ai_related(title):
    """Check if title is AI-related."""
    title_lower = title.lower()
    return any(kw in title_lower for kw in AI_KEYWORDS)


def main():
    limit = 15
    output_json = False
    for arg in sys.argv[1:]:
        if arg == '--json':
            output_json = True
        elif arg.startswith('--limit'):
            limit = int(arg.split('=')[1]) if '=' in arg else int(sys.argv[sys.argv.index(arg) + 1])

    all_news = []
    for name, url in FEEDS.items():
        items = fetch_feed(name, url)
        all_news.extend(items)

    # Filter for AI-related
    ai_news = [n for n in all_news if is_ai_related(n['title'])]

    # Deduplicate by title
    seen = set()
    unique = []
    for n in ai_news:
        if n['title'] not in seen:
            seen.add(n['title'])
            n['category'] = categorize(n['title'])
            unique.append(n)

    # Sort by category
    unique.sort(key=lambda x: x['category'])
    unique = unique[:limit]

    if output_json:
        print(json.dumps(unique, ensure_ascii=False, indent=2))
    else:
        print(f"Found {len(unique)} AI-related news items:\n")
        for i, n in enumerate(unique, 1):
            print(f"{i}. [{n['source']}] {n['title']}")
            if n['description']:
                desc = re.sub(r'<[^>]+>', '', n['description'])[:100]
                print(f"   {desc}")
            print()

    return unique


if __name__ == '__main__':
    main()
