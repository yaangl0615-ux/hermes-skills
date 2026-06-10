# CNN Lite Scraping Pitfalls

## The Problem

CNN Lite (`https://lite.cnn.com`) returns a "lightweight" HTML page, but it still contains ~100KB of inline JSON configuration for:
- Ad targeting (prebid, rubicon, appnexus, etc.)
- Feature flags (ENABLE_AI_*, ENABLE_VIDEO_*, etc.)
- SSAI (server-side ad insertion) configs
- Experiment variants
- Analytics endpoints

This JSON contains many strings that match AI-related keywords:
- `"ENABLE_AI_ARTICLE_SUMMARY":true`
- `"AI_ELASTIC_QUERY_PROVIDER":"mlBedrock"`
- `"mw-ai-article-summary-2026-01"`

A naive regex like `grep -i "AI"` will capture tons of config noise.

## Example of Bad Output

```
📜 政策法规
--------------------
1. Trump signs executive order asking for access to new AI models before they launch
   来源: CNN
2. GOOGLE_TAG_MANAGER":true,"ENABLE_UNDERSCORED_HUMAN_BOT_CONFIG":true,"ENABLE_LIVESTORY_METER":true...
   来源: CNN  <-- THIS IS JSON CONFIG, NOT NEWS
```

## Severity

**HIGH**: As of 2026-06-04, the `ai_daily_news.py` script is fundamentally broken because of this issue. The CNN scraper outputs ~100KB of JavaScript ad configuration JSON as "news". Only 1 out of ~8 "news items" was actual news content. The script needs a complete rewrite — use HN API instead (see `references/hn-api-news-fetch.md`).

## Solution

### Recommended: Don't use CNN scraping at all

Switch to HN Algolia + Firebase APIs. See `references/hn-api-news-fetch.md` for implementation.

### If CNN scraping is still needed:

### Approach 1: Length + Pattern Filtering
```python
def is_news_item(text):
    # News titles are typically 50-200 chars
    if len(text) < 50 or len(text) > 500:
        return False
    
    # JSON config lines contain these patterns
    json_indicators = ['"', '{', '}', '://', 'true', 'false', 'null', 
                       'ENABLE_', 'DEBUG', 'ACCOUNT_ID', 'COOKIE_']
    if any(indicator in text for indicator in json_indicators):
        return False
    
    return True
```

### Approach 2: Extract from `<a>` Tags Only
```python
import re

def extract_headlines(html):
    # Only extract text from anchor tags with href
    pattern = r'<a[^>]*href="[^"]*"[^>]*>([^<]{20,200})</a>'
    matches = re.findall(pattern, html)
    return [m.strip() for m in matches if is_news_item(m)]
```

### Approach 3: Use CNN API Instead
CNN has a content API at `https://content.api.cnn.com` but requires an access key. Not recommended for quick scraping.

## Testing

```bash
# Bad: captures config
curl -s "https://lite.cnn.com" | grep -i "AI" | head -20

# Better: extract headlines only
curl -s "https://lite.cnn.com" | grep -oE '<a[^>]*>[^<]{20,}</a>' | sed 's/<[^>]*>//g' | grep -i "AI"
```

## Last Updated
2026-06-02 — Initial documentation from daily AI briefing setup
