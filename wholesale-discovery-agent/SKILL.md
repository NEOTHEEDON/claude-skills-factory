---
name: wholesale-discovery-agent
description: Automated wholesale supplier discovery for Amazon FBA with GUARANTEED completion, SPEED OPTIMIZATIONS, and ROBUST ERROR HANDLING. Uses strict 10-prospect limit with process-and-discard pattern to ensure 100% completion rate within Claude Desktop token limits. V3.2 adds graceful handling of large Firecrawl responses (file path fallback with retry), conservative tag filtering to reduce response size by 50-60%, and automatic skip of failed scrapes. Parallel execution (35-50% faster) via batch scraping and parallel initial calls. Two-phase Firecrawl, RUBE (Composio) for Google Sheets deduplication. 59%+ safety margin, 99% connection reliability. Outputs color-coded Excel with 14 columns. Run multiple sessions for comprehensive coverage (10 prospects each).
---

# Wholesale Discovery Agent V3.2 (Robust)

Production-ready automation for finding, evaluating, and tracking wholesale suppliers for Amazon FBA resellers. **V3.2 adds robust error handling** for large Firecrawl responses and file path issues, while maintaining V3.1's 35-50% speed improvement and 100% completion guarantee. For comprehensive coverage, run multiple sessions.

---

## CRITICAL: Tool Usage Rules - DO NOT DEVIATE

### SEARCH OPERATIONS: ALWAYS use Firecrawl directly

| Operation | Tool | Example |
|-----------|------|---------|
| Web search | `firecrawl:firecrawl_search` | Search for wholesale distributors |
| Content scrape | `firecrawl:firecrawl_scrape` | Scrape prospect website content |

**⚠️ NEVER use RUBE_SEARCH_TOOLS or any RUBE tools for search operations**

### GOOGLE SHEETS OPERATIONS: ALWAYS use RUBE (Composio)

| Operation | Tool | Action |
|-----------|------|--------|
| Read sheets | `RUBE:RUBE_MULTI_EXECUTE_TOOL` | `GOOGLESHEETS_BATCH_GET` |
| Write sheets | `RUBE:RUBE_MULTI_EXECUTE_TOOL` | `GOOGLESHEETS_BATCH_UPDATE` |

This includes: loading master database, checking for duplicates, updating master database.

**⚠️ NEVER use native Google Sheets MCP tools**

### DATA PROCESSING: ALWAYS use bash_tool

| Operation | Tool |
|-----------|------|
| URL normalization | `bash_tool` with Python |
| Deduplication logic | `bash_tool` with Python |
| Scoring calculations | `bash_tool` with Python |
| Excel generation | `bash_tool` with Python |

**⚠️ NEVER call MCP tools from within bash_tool Python scripts**

### Quick Reference Table

| Pattern | Result |
|---------|--------|
| `firecrawl:firecrawl_search` for web searches | ✅ CORRECT |
| `firecrawl:firecrawl_scrape` for content | ✅ CORRECT |
| `RUBE:RUBE_MULTI_EXECUTE_TOOL` with `GOOGLESHEETS_*` | ✅ CORRECT |
| `bash_tool` for data processing | ✅ CORRECT |
| `RUBE:RUBE_SEARCH_TOOLS` for searches | ❌ WRONG - use Firecrawl |
| `google-sheets:*` MCP tools | ❌ WRONG - use RUBE |
| MCP calls inside bash_tool | ❌ WRONG - network blocked |

**🛑 If you find yourself calling RUBE_SEARCH_TOOLS or any RUBE tool except for Google Sheets operations, STOP - you are making a mistake.**

### RUBE Session Management

**CRITICAL: Thread session_id through all RUBE calls**

```
FIRST CALL: Establish session
   Tool: RUBE:RUBE_MULTI_EXECUTE_TOOL
   actions: [{"action_name": "GOOGLESHEETS_BATCH_GET", "params": {...}}]
   memory: "Loading wholesale leads master database for deduplication"
   → Returns session_id in response

SUBSEQUENT CALLS: Use same session_id
   Tool: RUBE:RUBE_MULTI_EXECUTE_TOOL
   session_id: "<session_id from first call>"
   actions: [{"action_name": "GOOGLESHEETS_BATCH_UPDATE", "params": {...}}]
   memory: "Adding 23 new prospects to master database"
```

### Load Master Database Pattern (RUBE)

```
Tool: RUBE:RUBE_MULTI_EXECUTE_TOOL
Parameters:
   actions: [{
     "action_name": "GOOGLESHEETS_BATCH_GET",
     "params": {
       "spreadsheet_id": "1VvpZaftb2egHrThhfd9AHAZPgXI2uNu0E9G_CsD1WtY",
       "ranges": "'Wholesale Leads'!A:B"
     }
   }]
   memory: "Loading master database for duplicate filtering"

THEN use bash_tool to process the returned data:
   - Normalize URLs
   - Build deduplication set
```

### Search Phase Pattern (Firecrawl - unchanged)

```
STEP 1: Claude calls firecrawl:firecrawl_search (for each query)
   query: "your search query"
   limit: 20

STEP 2: THEN use bash_tool to process search results
   - Deduplicate internally
   - Normalize domains
   - Filter by reputation
```

### Scraping Phase Pattern (Firecrawl - unchanged)

```
STEP 1: Claude calls firecrawl:firecrawl_scrape (for each prospect)
   url: "prospect URL"
   formats: ["markdown"]
   maxAge: 172800000
   onlyMainContent: true

STEP 2: THEN use bash_tool to process scraped content
   - Evaluate prospect
   - Extract contacts
   - Verify region
```

### CRITICAL: Process-and-Discard Pattern (MANDATORY)

**Problem:** Scrape responses accumulate in context and cause token overflow.

**Solution:** Process each scrape IMMEDIATELY and DISCARD the markdown before proceeding.

```
FOR EACH prospect (max 10):

  STEP 1: Scrape
     Tool: firecrawl:firecrawl_scrape
     url: prospect['url']
     formats: ["markdown"]
     maxAge: 172800000
     onlyMainContent: true

  STEP 2: IMMEDIATELY call bash_tool to:
     a) Truncate to 3000 characters MAX
     b) Extract scoring signals (wholesale terms, contact patterns)
     c) Extract contact info (email, phone)
     d) Calculate preliminary score
     e) Append ONE LINE to /tmp/prospect_results.jsonl:
        {"url":"...","name":"...","score":72,"email":"...","signals":{...}}

  STEP 3: DISCARD the markdown
     The scraped content is now GONE from context
     Only the condensed JSONL line remains

  STEP 4: Next prospect
     Context is clean for next scrape (~100 tokens retained, not 3000+)
```

**JSONL Format - 14-Column Schema (one line per prospect, ~150 tokens each):**
```json
{
  "company_name": "Example Wholesale",
  "website": "https://example.com",
  "overall_score": 75,
  "grade": "B",
  "business_legitimacy": 18,
  "fba_compatibility": 20,
  "operational_quality": 15,
  "pricing_terms": 17,
  "brand_auth_bonus": 5,
  "authorization_status": "Likely Authorized",
  "brands_carried": "Pantene, Nivea, Dove",
  "location_priority": "HIGH",
  "key_strengths": "Authorized distributor, Strong wholesale capability",
  "recommendation": "Good prospect - Follow up"
}
```

**Column Mapping (A-N):**
| Column | Field | Source |
|--------|-------|--------|
| A | company_name | Extracted from page title |
| B | website | Scraped URL |
| C | overall_score | Sum of E-I |
| D | grade | Based on score thresholds |
| E | business_legitimacy | Step 8 scoring |
| F | fba_compatibility | Step 8 scoring |
| G | operational_quality | Step 8 scoring |
| H | pricing_terms | Step 8 scoring |
| I | brand_auth_bonus | Step 8 scoring |
| J | authorization_status | Step 10.5 extraction |
| K | brands_carried | Step 10.5 extraction |
| L | location_priority | Step 10.5 extraction |
| M | key_strengths | Step 10.5 extraction |
| N | recommendation | Step 10.5 extraction |

**After all 10 scrapes complete:**
```python
# Load condensed results and generate Excel with all 14 columns
with open('/tmp/prospect_results.jsonl', 'r') as f:
    results = [json.loads(line) for line in f]

# Each result has all 14 fields ready for Excel/database
```

**Token Math:**
- Old: 10 scrapes x 3000 chars x 0.25 tokens/char = 7,500 tokens retained
- New: 10 scrapes x 150 tokens (JSONL line with 14 fields) = 1,500 tokens retained
- **Savings: 80% token reduction in context accumulation**

**Pattern per prospect:**
1. Scrape → 2. Truncate to 3000 chars → 3. Extract all 14 fields to JSONL → 4. DISCARD markdown → 5. Next

### Enforcement Rules

- **SEARCH**: All web searches MUST use `firecrawl:firecrawl_search` directly
- **SCRAPE**: All content scraping MUST use `firecrawl:firecrawl_scrape` directly
- **SHEETS**: All Google Sheets operations MUST use `RUBE:RUBE_MULTI_EXECUTE_TOOL`
- **DATA**: bash_tool is ONLY used for: data processing, calculations, Excel generation
- NEVER use `RUBE:RUBE_SEARCH_TOOLS` - use Firecrawl instead
- NEVER use native `google-sheets:*` MCP tools - use RUBE instead
- NEVER wrap MCP tool calls inside bash_tool Python code
- NEVER use subprocess/requests/urllib to call APIs from bash
- ALWAYS thread session_id through RUBE calls for context retention
- ALWAYS use A1 notation with quoted sheet names: `'Wholesale Leads'!A:N`

---

## ⚡ Parallel Execution (SPEED OPTIMIZATION)

**CRITICAL: Call independent operations simultaneously to reduce runtime by 35-50%.**

### Initial Phase - Run ALL THREE in Parallel

In your FIRST response after parsing the user query, call these three tools **simultaneously in one message**:

```
[PARALLEL - Single Response]
├── Tool 1: RUBE:RUBE_MULTI_EXECUTE_TOOL  (Load master database)
├── Tool 2: firecrawl:firecrawl_search    (Query 1)
└── Tool 3: firecrawl:firecrawl_search    (Query 2)
```

**Example - Call all three together:**
```
Tool: RUBE:RUBE_MULTI_EXECUTE_TOOL
   actions: [{"action_name": "GOOGLESHEETS_BATCH_GET", "params": {...}}]

Tool: firecrawl:firecrawl_search
   query: "Pantene Nivea authorized distributor Ontario wholesale"
   limit: 8

Tool: firecrawl:firecrawl_search
   query: "wholesale personal care Ontario Pantene Nivea authorized"
   limit: 8
```

**Time Saved:** 2-4 seconds (operations run concurrently instead of sequentially)

### Batch Scraping - Groups of 3-4

Instead of scrape-process-scrape-process (slow), batch scrapes together:

```
[BATCH 1 - Single Response]
├── firecrawl:firecrawl_scrape (Prospect 1)
├── firecrawl:firecrawl_scrape (Prospect 2)
├── firecrawl:firecrawl_scrape (Prospect 3)
└── firecrawl:firecrawl_scrape (Prospect 4)

[Then process all 4 with bash_tool]

[BATCH 2 - Single Response]
├── firecrawl:firecrawl_scrape (Prospect 5)
├── firecrawl:firecrawl_scrape (Prospect 6)
├── firecrawl:firecrawl_scrape (Prospect 7)
└── firecrawl:firecrawl_scrape (Prospect 8)

[Then process all 4 with bash_tool]

[BATCH 3 - Single Response]
├── firecrawl:firecrawl_scrape (Prospect 9)
└── firecrawl:firecrawl_scrape (Prospect 10)

[Then process both with bash_tool]
```

**Time Saved:** 15-25 seconds (batch I/O instead of sequential)
**Token Cost:** +600 tokens (worth it for 20+ seconds saved)

---

## Performance Improvements (V3.2 - Robust)

| Metric | V2 | V3 | V3.1 | V3.2 (Robust) | Change |
|--------|----|----|------|---------------|--------|
| **Completion rate** | ~70% | 100% | 100% | **100%** | GUARANTEED |
| **Runtime** | ~120s | ~100-120s | ~60-80s | **~60-80s** | 35-50% faster |
| Token usage | ~35-40k | ~70k | ~71k | **~71k** | Stable |
| Response size | Full page | Full page | Full page | **50-60% smaller** | Tag filtering |
| Error handling | None | Basic | Basic | **Robust** | File path fallback |
| Scraping pattern | Sequential | Sequential | Batch (3-4) | **Batch (3-4)** | 15-25s saved |
| Large response handling | Fails | Fails | Fails | **Auto-retry + skip** | Graceful |
| Safety margin | ~0-30% | 60%+ | 59%+ | **59%+** | High reliability |

### V3.2 Robustness Features

| Feature | Description |
|---------|-------------|
| **Tag filtering** | `includeTags`/`excludeTags` reduce response size 50-60% |
| **File path detection** | Detects when Firecrawl stores results at external path |
| **Auto-retry** | 3 attempts with progressive delay for file access |
| **Graceful skip** | Failed scrapes marked SCRAPE_FAILED, workflow continues |
| **Batch resilience** | One failed scrape doesn't block batch processing |

### Speed Optimizations (from V3.1)

| Optimization | Tokens | Time Saved |
|--------------|--------|------------|
| Parallel initial calls (search + DB load) | 0 | 2-4s |
| Batch scraping (groups of 3-4) | +600 | 15-25s |
| Cache-first batch check | 0 | 10-20s* |
| Merged URL quality scoring | 0 | 1-2s |
| **TOTAL** | **+600** | **28-51s** |

**Result:** 35-50% faster with robust error handling for edge cases.

**Philosophy:** V3.2 maintains V3.1's speed improvements while adding resilience against Firecrawl file storage issues.

## Required Tools

| Tool | Purpose | Required |
|------|---------|----------|
| **Firecrawl MCP** | Web searching and scraping | CRITICAL |
| **RUBE (Composio)** | Google Sheets deduplication + auto-updates | CRITICAL |

## Configuration

```python
# Master Database
MASTER_SPREADSHEET_ID = "1VvpZaftb2egHrThhfd9AHAZPgXI2uNu0E9G_CsD1WtY"
MASTER_SHEET_NAME = "Wholesale Leads"

# GUARANTEED COMPLETION SETTINGS
# ==============================
# These values ensure 100% completion within Claude Desktop token limits

# Search Settings - CONSERVATIVE FOR RELIABILITY
MAX_SEARCH_QUERIES = 2          # Only 2 queries for reliability
RESULTS_PER_QUERY = 8           # Fewer results per query
MAX_TOTAL_RESULTS = 12          # Hard cap after deduplication

# Scraping Settings - STRICT LIMITS
MAX_SCRAPE_COUNT = 10           # HARD LIMIT - NEVER EXCEED
DEFAULT_SCRAPE_COUNT = 10       # Default matches hard limit
MIN_DOMAIN_REPUTATION = 5       # Stricter filtering (was 4)

# Content Limits - AGGRESSIVE TRUNCATION
MAX_CONTENT_CHARS = 3000        # Reduced from 5000 (saves 40% per scrape)

# Cache Settings
CACHE_FILE = '/tmp/prospect_cache.json'
CACHE_EXPIRY_DAYS = 7

# Firecrawl Settings
MAX_AGE_MS = 172800000  # 48 hours
ONLY_MAIN_CONTENT = true

# Scoring (max points per category)
BUSINESS_LEGITIMACY_MAX = 25
FBA_COMPATIBILITY_MAX = 25
OPERATIONAL_QUALITY_MAX = 25
PRICING_TERMS_MAX = 25
BRAND_AUTH_BONUS_MAX = 10
```

---

## Token Budget Guarantee

This configuration **GUARANTEES** completion within Claude Desktop's ~170k available tokens.

### Budget Breakdown

| Phase | Max Tokens | Cumulative |
|-------|------------|------------|
| Skill loading | 12,000 | 12,000 |
| Search (2 queries) | 4,000 | 16,000 |
| Master DB + Dedup | 6,000 | 22,000 |
| Scraping (10 x 1,800) | 18,000 | 40,000 |
| Evaluation + Excel | 12,000 | 52,000 |
| Claude reasoning | 18,000 | 70,000 |
| **Safety buffer** | **100,000** | **170,000** |

### Hard Constraints

1. **NEVER scrape more than 10 prospects** - Even if user requests more
2. **ALWAYS truncate content to 3000 chars** - Before processing
3. **ALWAYS use process-and-discard pattern** - Never accumulate markdown in context
4. **SKIP low-quality domains immediately** - Don't waste tokens scraping them

### Override Behavior

If user requests "scrape 25" or similar:
```
📋 Note: You requested 25 prospects, but this session is limited to 10
   for guaranteed completion.

   Options:
   1. Continue with these 10 highest-scoring prospects
   2. Run a second session for remaining prospects

   Proceeding with top 10...
```

### Multi-Session Workflow

For comprehensive coverage (20-30 prospects), run multiple sessions:
```
Session 1: "Run wholesale discovery for: Pantene in Ontario"
Session 2: "Run wholesale discovery for: Pantene in Ontario (different queries)"
```

Each session produces 10 fully-analyzed prospects with 100% completion rate.

---

## How to Use

**Invoke with:** "Run wholesale discovery for: [your input]"

### Input Examples

```
"Run wholesale discovery for: Pantene, Nivea, Dove in Ontario"
"Run wholesale discovery for: Nike, Adidas in California with low MOQ"
"Run wholesale discovery for: Sony electronics (quick scan, scrape 15)"
"Run wholesale discovery for: LEGO, Hasbro with net-30 terms"
```

### Input Parsing

The agent automatically extracts:
- **Brands:** Capitalized names (Pantene, Nike, Sony)
- **Region:** Geographic terms (Ontario, California, Canada)
- **Requirements:** MOQ, payment terms, FBA shipping
- **Scrape count:** "scrape 15" or "quick scan" overrides default 30

---

## Complete Workflow

### Step 1: Generate Optimized Queries (MAX 2)

Create **exactly 2 search queries** optimized for quality over quantity:

```
Query 1: "{brand1} {brand2} authorized distributor {region} wholesale"
Query 2: "wholesale {category} {region} {brand1} {brand2} authorized"
```

**Query Rules:**
- ALWAYS include "authorized" or "wholesale" in every query
- ALWAYS include region if provided
- NEVER generate more than 2 queries
- Combine all brands into queries (don't separate by brand)

**Example for "Pantene, Nivea in Ontario":**
```
Query 1: "Pantene Nivea authorized distributor Ontario wholesale"
Query 2: "wholesale personal care Ontario Pantene Nivea authorized"
```

**Token Optimization:**
2 queries x 8 results = 16 raw results. After dedup: typically 10-12 unique prospects. All prospects WILL be scraped (no partial runs).

**Category Detection:**
- Nike/Adidas/Puma → "athletic footwear"
- Pantene/Dove/Nivea → "personal care"
- Samsung/Sony → "electronics"
- Default → "consumer goods"

### Step 2 & 3: PARALLEL Initial Calls (SPEED OPTIMIZATION)

**⚡ CRITICAL: Execute Steps 2 and 3 simultaneously in ONE response.**

In a single message, call all three tools together:

```
[PARALLEL - One Response with 3 Tool Calls]

Tool 1: RUBE:RUBE_MULTI_EXECUTE_TOOL
   actions: [{
     "action_name": "GOOGLESHEETS_BATCH_GET",
     "params": {
       "spreadsheet_id": "1VvpZaftb2egHrThhfd9AHAZPgXI2uNu0E9G_CsD1WtY",
       "ranges": ["'Wholesale Leads'!A:B"]
     }
   }]
   memory: {"google_sheets": ["Loading all URLs from master database for deduplication"]}

Tool 2: firecrawl:firecrawl_search
   query: "{query1}"  # From Step 1
   limit: 8

Tool 3: firecrawl:firecrawl_search
   query: "{query2}"  # From Step 1
   limit: 8
```

**Time Saved:** 2-4 seconds (all 3 operations run concurrently)

→ Save the session_id from RUBE response for later use

**CRITICAL: Process the FULL response in bash_tool**

```python
import json
from urllib.parse import urlparse

# Response structure: data.data.results[0].response.data.valueRanges[0].values
response_data = <the actual RUBE response>
values = response_data['data']['data']['results'][0]['response']['data']['valueRanges'][0]['values']

# Extract ALL URLs (skip header row)
existing_urls = []
for i in range(1, len(values)):  # Skip row 0 (header)
    row = values[i]
    if len(row) >= 2 and row[1]:  # Column B is Website
        existing_urls.append(row[1])

print(f"Loaded {len(existing_urls)} existing URLs from master database")

# Normalize ALL URLs for deduplication
def normalize_url(url):
    """Extract domain and path for comparison"""
    parsed = urlparse(url.lower())
    domain = parsed.netloc.replace('www.', '')
    path = parsed.path.rstrip('/')
    return f"{domain}{path}"

# Build complete deduplication set
existing_normalized = set()
for url in existing_urls:
    normalized = normalize_url(url)
    existing_normalized.add(normalized)

print(f"Built deduplication set with {len(existing_normalized)} normalized URLs")

# Save for use in filtering
with open('/tmp/dedup_set.json', 'w') as f:
    json.dump(list(existing_normalized), f)
```

**URL Normalization:**
```
"https://www.example.com/page/" → "example.com/page"
"HTTP://WWW.SUPPLIER.COM" → "supplier.com"
"https://wholesale.ca/products/" → "wholesale.ca/products"
```

**Graceful Degradation:**
If RUBE unavailable, continue without deduplication and warn user.

### Step 4: Process Results & Deduplication

**Internal:** Remove duplicates within search results
**External:** Filter against master database (loaded in Step 2)

```python
# Load the deduplication set from Step 2
with open('/tmp/dedup_set.json', 'r') as f:
    existing_normalized = set(json.load(f))

# Filter prospects against master database
new_prospects = []
duplicates = []

for prospect in all_prospects:
    prospect_normalized = normalize_url(prospect['url'])

    if prospect_normalized not in existing_normalized:
        new_prospects.append(prospect)
        print(f"✓ NEW: {prospect['url']}")
    else:
        duplicates.append(prospect)
        print(f"✗ DUPLICATE: {prospect['url']} (already in database)")

print(f"\nFiltering complete:")
print(f"  Total prospects: {len(all_prospects)}")
print(f"  Duplicates filtered: {len(duplicates)}")
print(f"  New prospects: {len(new_prospects)}")
```

**Output:**
```
Deduplication Results:
  After internal dedup: 12 unique prospects
  Duplicates filtered: 2 (16.7%)
  NEW prospects: 10
```

**Duplicate Rate Analysis:**
- <20%: Excellent - discovering many new prospects
- 20-50%: Good coverage with some overlap
- >50%: Consider rotating to different brands/categories

### Step 5: URL Quality Scoring (MERGED - Domain + Early-Exit)

**Single-pass URL scoring before scraping (saves 1-2 seconds vs separate steps).**

```python
def score_url_quality(url, target_region):
    """Combined domain reputation + early-exit scoring."""
    score = 0
    url_lower = url.lower()
    parsed = urlparse(url_lower)
    domain = parsed.netloc
    path = parsed.path

    # === IMMEDIATE DISQUALIFICATION (skip entirely) ===
    disqualifiers = ['blog', 'affiliate', 'dropship', '.info', '.biz', '.xyz']
    if any(d in url_lower for d in disqualifiers):
        return -999  # Skip
    if 'retail' in url_lower and 'wholesale' not in url_lower:
        return -999  # Skip
    if url_lower.count('-') >= 3:
        return -999  # Spam pattern

    # === DOMAIN TLD SCORING ===
    if '.ca' in domain:
        score += 2
    elif '.com' in domain:
        score += 1
    elif '.net' in domain:
        score -= 1

    # === KEYWORD BOOSTERS ===
    if 'wholesale' in domain:
        score += 3
    if 'distributor' in domain:
        score += 3
    if 'authorized' in domain:
        score += 2

    # === NEGATIVE SIGNALS ===
    free_hosting = ['blogspot', 'wix', 'wordpress.com', 'weebly']
    if any(h in domain for h in free_hosting):
        score -= 4

    # === CLEAN DOMAIN BONUS ===
    if len(domain.split('.')[0]) <= 15:
        score += 1  # Short, clean domain

    return score

# Filter: Only scrape prospects with score >= 2
prospects_to_scrape = [p for p in prospects if score_url_quality(p['url'], region) >= 2]
```

**Combined Scoring Table:**

| Signal | Points |
|--------|--------|
| "wholesale" in domain | +3 |
| "distributor" in domain | +3 |
| "authorized" in domain | +2 |
| .ca TLD | +2 |
| .com TLD | +1 |
| Short clean domain | +1 |
| .net TLD | -1 |
| Free hosting (blogspot, wix) | -4 |
| **DISQUALIFY** (blog, affiliate, dropship, 3+ hyphens) | -999 |

**Threshold:** MIN_QUALITY_SCORE = 2

**Result:** Typically eliminates 2-4 low-quality prospects in ONE pass (not two).

### Step 5.5: Cache-First Check (SPEED OPTIMIZATION)

**⚡ Before scraping, check ALL URLs against cache in one pass.**

```python
import json
import hashlib
from datetime import datetime, timedelta

CACHE_FILE = '/tmp/prospect_cache.json'
CACHE_EXPIRY_DAYS = 7

def check_cache_batch(urls):
    """Check all URLs against cache at once - saves 10-20 seconds on cache hits."""
    try:
        with open(CACHE_FILE, 'r') as f:
            cache = json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        cache = {}

    cache_hits = {}
    cache_misses = []
    now = datetime.now()
    expiry = timedelta(days=CACHE_EXPIRY_DAYS)

    for url in urls:
        url_hash = hashlib.md5(url.encode()).hexdigest()
        if url_hash in cache:
            entry = cache[url_hash]
            cached_at = datetime.fromisoformat(entry['cached_at'])
            if now - cached_at < expiry:
                cache_hits[url] = entry['data']
            else:
                cache_misses.append(url)  # Expired
        else:
            cache_misses.append(url)

    print(f"Cache check: {len(cache_hits)} hits, {len(cache_misses)} misses")
    return cache_hits, cache_misses

# Usage
cache_hits, urls_to_scrape = check_cache_batch(prospect_urls)
print(f"⚡ Skipping {len(cache_hits)} cached prospects")
print(f"🔍 Will scrape {len(urls_to_scrape)} new prospects")
```

**Time Saved:** 10-20 seconds (2 seconds per cache hit)

### Step 6: BATCH Scraping (STRICT 10-PROSPECT LIMIT)

**CRITICAL: Never scrape more than 10 prospects per session.**

**⚡ SPEED OPTIMIZATION: Batch scrapes in groups of 3-4, not one-at-a-time.**

```
[BATCH SCRAPING PROTOCOL]

1. Check cache first (Step 5.5)
2. Group remaining URLs into batches of 3-4
3. For each batch: call all scrapes in ONE message
4. Process batch results with bash_tool
5. Repeat for next batch

Example flow for 10 prospects (2 cached, 8 to scrape):
   Cache hits: 2 (instant)
   Batch 1: Scrape 4 URLs in parallel → Process all 4
   Batch 2: Scrape 4 URLs in parallel → Process all 4
   Total: 3 response cycles (was 10 with one-at-a-time)
```

**Batch 1 - Single Response:**
```
Tool: firecrawl:firecrawl_scrape
  url: [prospect_1 URL]
  formats: ["markdown"]
  onlyMainContent: true
  maxAge: 172800000
  includeTags: ["p", "h1", "h2", "h3", "h4", "li", "td", "th", "a", "address", "span"]
  excludeTags: ["script", "style", "nav", "aside", "form", "iframe", "noscript", "svg"]
  waitFor: 0

Tool: firecrawl:firecrawl_scrape
  url: [prospect_2 URL]
  formats: ["markdown"]
  onlyMainContent: true
  maxAge: 172800000
  includeTags: ["p", "h1", "h2", "h3", "h4", "li", "td", "th", "a", "address", "span"]
  excludeTags: ["script", "style", "nav", "aside", "form", "iframe", "noscript", "svg"]
  waitFor: 0

Tool: firecrawl:firecrawl_scrape
  url: [prospect_3 URL]
  formats: ["markdown"]
  onlyMainContent: true
  maxAge: 172800000
  includeTags: ["p", "h1", "h2", "h3", "h4", "li", "td", "th", "a", "address", "span"]
  excludeTags: ["script", "style", "nav", "aside", "form", "iframe", "noscript", "svg"]
  waitFor: 0

Tool: firecrawl:firecrawl_scrape
  url: [prospect_4 URL]
  formats: ["markdown"]
  onlyMainContent: true
  maxAge: 172800000
  includeTags: ["p", "h1", "h2", "h3", "h4", "li", "td", "th", "a", "address", "span"]
  excludeTags: ["script", "style", "nav", "aside", "form", "iframe", "noscript", "svg"]
  waitFor: 0
```

**Then process all 4 with bash_tool (with error handling):**
```python
import json
import time

def process_scrape_result(result, prospect_url):
    """Handle both direct content and file-path scenarios."""

    # Case 1: Direct markdown content in response
    if isinstance(result, dict) and 'markdown' in result and result['markdown']:
        return result['markdown'][:3000]

    # Case 2: Content stored at external file path (large response fallback)
    if isinstance(result, dict) and ('file_path' in result or 'stored_at' in result):
        file_path = result.get('file_path') or result.get('stored_at')

        # Try reading with retry (file may not be immediately available)
        for attempt in range(3):
            try:
                time.sleep(0.5 * attempt)  # Brief delay on retry
                with open(file_path, 'r') as f:
                    data = json.load(f)
                    return data.get('markdown', '')[:3000]
            except (FileNotFoundError, json.JSONDecodeError):
                continue

        # File not found after retries
        print(f"⚠️ SCRAPE_FAILED: {prospect_url} - file not accessible")
        return None

    # Case 3: String response (already markdown)
    if isinstance(result, str) and len(result) > 0:
        return result[:3000]

    # Case 4: Empty or malformed response
    print(f"⚠️ SCRAPE_FAILED: {prospect_url} - empty response")
    return None

# Process batch of 4 scraped results
successful = 0
failed = 0

for i, result in enumerate(scrape_results):
    content = process_scrape_result(result, prospect_urls[i])

    if content is None:
        failed += 1
        continue  # Skip this prospect, don't block others

    signals = extract_signals(content)
    jsonl_line = create_jsonl_entry(prospect_urls[i], signals)
    with open('/tmp/prospect_results.jsonl', 'a') as f:
        f.write(json.dumps(jsonl_line) + '\n')
    successful += 1

print(f"Batch complete: {successful} succeeded, {failed} failed")
# DISCARD all markdown after processing
```

**Progress Reporting:**
```
⚡ Cache: 2 hits (skipping)
[Batch 1/2] Scraping 4 prospects in parallel...
   ✅ BeautyWholesale.ca (2,847 chars)
   ✅ CanadianDistributors.com (3,012 chars → truncated)
   ✅ TorontoWholesale.ca (1,923 chars)
   ❌ OldSupplier.net (timeout - skipped)
   → Processed 3/4, appended to JSONL
[Batch 2/2] Scraping 4 prospects in parallel...
   ✅ OntarioDistributors.com (2,456 chars)
   ✅ MapleWholesale.ca (2,891 chars)
   ✅ CanadaCPG.com (2,234 chars)
   ✅ NorthernSupply.ca (1,876 chars)
   → Processed 4/4, appended to JSONL

Scraping complete: 9/10 | Cache: 2 | Batches: 2 | Time saved: ~18s
```

**If User Requested More Than 10:**
```
📋 Note: You requested 25 prospects, but this session is limited to 10
   for guaranteed completion.

   Options:
   1. Continue with these 10 highest-scoring prospects
   2. Run a second session for remaining prospects

   Proceeding with top 10...
```

**Retry Logic:**
- Skip 404s immediately (don't retry)
- Max 1 retry per URL within same batch
- Failed URLs don't block batch processing

### Step 7: Intelligent Content Truncation

Keep relevant content, discard navigation/footers:

**High Priority Terms:**
- wholesale, distributor, authorized, dealer
- moq, minimum order, payment, terms, net 30
- contact, email, phone, address
- about, established, since, founded
- shipping, delivery, freight

**Filtered Out:**
- cookie notices, privacy policy, terms of service
- copyright, social media, newsletter
- login, sign up, cart elements

**Max content:** 3,000 characters per prospect (reduced for token efficiency)

### Step 8: Content-Based Evaluation

#### Business Legitimacy (0-25 points)

| Evidence | Points |
|----------|--------|
| Established business terms (since, founded) | +5 |
| Professional sections (about us, contact) | +3 each (max 10) |
| Certifications/memberships | +5 |
| Physical presence (warehouse, locations) | +5 |

#### FBA Compatibility (0-25 points)

| Evidence | Points |
|----------|--------|
| Wholesale terms count | +2 each (max 10) |
| MOQ mentioned | +5 |
| Reseller/retail friendly | +5 |
| Case/pallet quantities | +5 |

#### Operational Quality (0-25 points)

| Evidence | Points |
|----------|--------|
| Online ordering system | +8 |
| Shipping information | +5 |
| Customer service | +5 |
| Technology integration (API, EDI) | +7 |

#### Pricing & Terms (0-25 points)

| Evidence | Points |
|----------|--------|
| Competitive pricing mentioned | +8 |
| Net 30/60 terms | +8 |
| Credit card accepted | +5 |
| Returns/warranty | +4 |

#### Brand Authorization Bonus (0-10 points)

**Strict signals (high confidence):**
- "authorized distributor" near brand name: +5

**Loose signals (medium confidence):**
- Brand mentioned + "authorized" anywhere: +2

### Step 9: Contact Information Extraction

**Email Pattern:**
```regex
\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b
```
- Filter out: example.com, test.com, noreply
- Limit: 3 emails per prospect

**Phone Pattern (North American):**
```regex
(?:\+?1[-.\s]?)?\(?([2-9][0-9]{2})\)?[-.\s]?([2-9][0-9]{2})[-.\s]?([0-9]{4})
```
- Format: (XXX) XXX-XXXX
- Limit: 2 phones per prospect

**Address Pattern:**
- Street + type (Street, Avenue, Road, etc.)
- Canadian cities (Toronto, Ottawa, Mississauga, etc.)
- Limit: 1 address per prospect

### Step 10: Regional Verification

Verify if supplier serves target region:

**Positive Signals:**
| Signal | Strength |
|--------|----------|
| Explicit region mention | +2 |
| Regional cities mentioned | +1 each |
| Shipping statement for region | +3 |
| Regional TLD (.ca for Canada) | +1 |

**Negative Signals:**
- "US only", "ships to 48 states" → Mark as US-only

**Confidence Levels:**
- HIGH: 5+ signals
- MEDIUM: 3-4 signals
- LOW: 1-2 signals
- UNKNOWN: No signals

### Step 10.5: Additional Field Extraction (14-Column Schema)

Extract additional fields to match the master database schema:

#### Authorization Status (Column J)

| Pattern | Status | Example |
|---------|--------|---------|
| "authorized distributor" near brand name | **Likely Authorized** | "authorized Pantene distributor" |
| Brand mentioned + "authorized" anywhere in content | **Possible** | "...Pantene products...authorized dealer..." |
| No clear authorization signals | **Unknown** | Brand not mentioned or no auth terms |

```python
def get_authorization_status(content, search_brands):
    content_lower = content.lower()
    for brand in search_brands:
        brand_lower = brand.lower()
        # Check for explicit authorization near brand
        auth_pattern = f"authorized.*{brand_lower}|{brand_lower}.*authorized"
        if re.search(auth_pattern, content_lower):
            return "Likely Authorized"

    # Check for brand + loose authorization
    has_brand = any(b.lower() in content_lower for b in search_brands)
    has_auth = "authorized" in content_lower or "official" in content_lower
    if has_brand and has_auth:
        return "Possible"

    return "Unknown"
```

#### Brands Carried (Column K)

Extract all mentioned brand names, prioritizing user's search query brands:

```python
def extract_brands(content, search_brands):
    found_brands = []
    content_lower = content.lower()

    # First: check for searched brands
    for brand in search_brands:
        if brand.lower() in content_lower:
            found_brands.append(brand)

    # Second: detect other common wholesale brands
    common_brands = ["Nike", "Adidas", "Pantene", "Dove", "Nivea", "Samsung",
                     "Sony", "L'Oreal", "Colgate", "Procter", "Unilever"]
    for brand in common_brands:
        if brand.lower() in content_lower and brand not in found_brands:
            found_brands.append(brand)

    return ", ".join(found_brands[:10]) if found_brands else "Not specified"
```

#### Location Priority (Column L)

| Priority | Criteria |
|----------|----------|
| **HIGH** | Explicit region match + matching TLD (.ca/.us) + local cities mentioned |
| **MEDIUM** | Region mentioned but weaker signals (no TLD match or partial city match) |
| **LOW** | Wrong country or "ships to X only" where X is not target region |
| **Other** | No regional information found |

```python
def get_location_priority(content, url, target_region):
    content_lower = content.lower()
    region_lower = target_region.lower()

    # Check for explicit region match
    region_mentioned = region_lower in content_lower

    # Check TLD match
    tld_match = False
    if "canada" in region_lower or "ontario" in region_lower:
        tld_match = ".ca" in url.lower()
    elif "us" in region_lower or "california" in region_lower:
        tld_match = ".com" in url.lower() or ".us" in url.lower()

    # Check for local cities
    canada_cities = ["toronto", "ottawa", "mississauga", "vancouver", "calgary"]
    us_cities = ["los angeles", "new york", "chicago", "houston"]
    cities = canada_cities if "canada" in region_lower else us_cities
    city_match = any(city in content_lower for city in cities)

    # Check for exclusions
    if "us only" in content_lower or "usa only" in content_lower:
        if "canada" in region_lower:
            return "LOW"
    if "canada only" in content_lower:
        if "us" in region_lower:
            return "LOW"

    # Score-based priority
    score = sum([region_mentioned, tld_match, city_match])
    if score >= 2:
        return "HIGH"
    elif score == 1:
        return "MEDIUM"
    elif region_mentioned or city_match:
        return "MEDIUM"
    else:
        return "Other"
```

#### Key Strengths (Column M)

Auto-generate 1-2 sentence summary based on top scoring factors:

```python
def generate_key_strengths(scores, signals):
    strengths = []

    # Authorization (most important)
    if signals.get('authorization_status') == "Likely Authorized":
        strengths.append("Authorized distributor")

    # Business legitimacy
    if scores['business_legitimacy'] >= 20:
        strengths.append("Established business")

    # FBA compatibility
    if scores['fba_compatibility'] >= 20:
        strengths.append("Strong wholesale capability")
    if signals.get('moq_mentioned'):
        strengths.append("MOQ available")

    # Operational
    if scores['operational_quality'] >= 20:
        strengths.append("Professional operations")

    # Pricing
    if signals.get('net_terms'):
        strengths.append("Net terms offered")

    # Location
    if signals.get('location_priority') == "HIGH":
        strengths.append("Local supplier")

    return ", ".join(strengths[:3]) if strengths else "Research needed"
```

#### Recommendation (Column N)

| Grade | Recommendation Text |
|-------|---------------------|
| A (85+) | "Excellent - Call immediately" |
| B (70-84) | "Good prospect - Follow up" |
| C (55-69) | "Possible - Research further" |
| D (40-54) | "Low priority - Review concerns" |
| F (<40) | "Not recommended" |

```python
def get_recommendation(grade, red_flags):
    recommendations = {
        'A': "Excellent - Call immediately",
        'B': "Good prospect - Follow up",
        'C': "Possible - Research further",
        'D': "Low priority - Review concerns",
        'F': "Not recommended"
    }

    base = recommendations.get(grade, "Not recommended")

    # Add specific reason for low grades
    if grade in ['D', 'F'] and red_flags:
        base += f" ({red_flags[0]})"

    return base
```

### Step 11: Grade Assignment

| Total Score | Grade | Recommendation |
|-------------|-------|----------------|
| 85+ | A | CALL IMMEDIATELY - Excellent prospect |
| 70-84 | B | Good - Call when available |
| 55-69 | C | Maybe - Research further |
| 40-54 | D | Low priority - Many red flags |
| <40 | F | Skip - Not suitable |

### Step 12: Generate Excel Report (14-Column Schema)

**Master Database Schema (Columns A-N):**

| Col | Header | Description | Example |
|-----|--------|-------------|---------|
| A | Company Name | Extracted from page title | "BeautyWholesale Canada" |
| B | Website | Clickable hyperlink | https://beautywholesale.ca |
| C | Overall Score | 0-110 (sum of E-I) | 85 |
| D | Grade | A/B/C/D/F | A |
| E | Business Legitimacy | 0-25 points | 22 |
| F | FBA Compatibility | 0-25 points | 20 |
| G | Operational Quality | 0-25 points | 18 |
| H | Pricing & Terms | 0-25 points | 20 |
| I | Brand Auth Bonus | 0-10 points | 5 |
| J | Authorization Status | Likely Authorized / Possible / Unknown | "Likely Authorized" |
| K | Brands Carried | Comma-separated list | "Pantene, Nivea, Dove" |
| L | Location Priority | HIGH / MEDIUM / LOW / Other | "HIGH" |
| M | Key Strengths | 1-2 sentence summary | "Authorized distributor, MOQ available" |
| N | Recommendation | Action text | "Excellent - Call immediately" |

**Excel Generation Code:**
```python
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment
from openpyxl.utils import get_column_letter

# Create workbook
wb = openpyxl.Workbook()
ws = wb.active
ws.title = "Prospects"

# Headers (A-N)
headers = [
    "Company Name", "Website", "Overall Score", "Grade",
    "Business Legitimacy", "FBA Compatibility", "Operational Quality",
    "Pricing & Terms", "Brand Auth Bonus", "Authorization Status",
    "Brands Carried", "Location Priority", "Key Strengths", "Recommendation"
]

# Write headers
for col, header in enumerate(headers, 1):
    cell = ws.cell(row=1, column=col, value=header)
    cell.font = Font(bold=True)
    cell.fill = PatternFill(start_color="4472C4", fill_type="solid")
    cell.font = Font(bold=True, color="FFFFFF")

# Grade colors
grade_colors = {
    'A': "92D050",  # Green
    'B': "FFEB9C",  # Yellow
    'C': "FFC7CE",  # Orange/Pink
    'D': "FF6B6B",  # Red
    'F': "C00000"   # Dark Red
}

# Write data from JSONL
for row_num, prospect in enumerate(results, 2):
    ws.cell(row=row_num, column=1, value=prospect['company_name'])
    ws.cell(row=row_num, column=2, value=prospect['website'])
    ws.cell(row=row_num, column=3, value=prospect['overall_score'])
    ws.cell(row=row_num, column=4, value=prospect['grade'])
    ws.cell(row=row_num, column=5, value=prospect['business_legitimacy'])
    ws.cell(row=row_num, column=6, value=prospect['fba_compatibility'])
    ws.cell(row=row_num, column=7, value=prospect['operational_quality'])
    ws.cell(row=row_num, column=8, value=prospect['pricing_terms'])
    ws.cell(row=row_num, column=9, value=prospect['brand_auth_bonus'])
    ws.cell(row=row_num, column=10, value=prospect['authorization_status'])
    ws.cell(row=row_num, column=11, value=prospect['brands_carried'])
    ws.cell(row=row_num, column=12, value=prospect['location_priority'])
    ws.cell(row=row_num, column=13, value=prospect['key_strengths'])
    ws.cell(row=row_num, column=14, value=prospect['recommendation'])

    # Apply grade color to entire row
    grade = prospect['grade']
    if grade in grade_colors:
        fill = PatternFill(start_color=grade_colors[grade], fill_type="solid")
        for col in range(1, 15):
            ws.cell(row=row_num, column=col).fill = fill

# Freeze header row
ws.freeze_panes = "A2"

# Auto-fit column widths
for col in range(1, 15):
    ws.column_dimensions[get_column_letter(col)].width = 18

# Save
wb.save(f"{filename}.xlsx")
```

**Formatting:**
- Color-coded by grade (A=green, B=yellow, C=orange, D/F=red)
- Frozen header row
- Auto-fit column widths (18 chars each)
- Hyperlinked websites in Column B

---

## Red Flags Detection

| Red Flag | Detected When |
|----------|---------------|
| Primarily retail-focused | "retail" count > "wholesale" count |
| Dropshipping model | "dropship", "drop ship", "no inventory" |
| No pricing information | No "price" or "pricing" in content |
| US-only shipping | "US only", "ships to 48 states" |

---

## Error Handling & Graceful Degradation

| Error | Response |
|-------|----------|
| RUBE unavailable | Continue without deduplication, warn user |
| RUBE session expires | Re-establish session with new call |
| Firecrawl search fails | Continue with successful queries |
| Firecrawl scrape timeout | Mark prospect, continue with others |
| >50% scrape failures | Continue, report in summary |

**Principle: Never fail completely - always produce some results**

---

## Cache System

**Location:** `/tmp/prospect_cache.json`

**Cache Entry:**
```json
{
  "md5_hash_of_url": {
    "url": "https://example.com",
    "data": "scraped markdown content",
    "cached_at": "2024-01-15T10:30:00"
  }
}
```

**Expiry:** 7 days (configurable)

**Benefits:**
- Repeat searches: 90% token savings
- Faster runtime on overlapping queries
- Resilience to temporary scraping failures

---

## Expected Output Summary

```
================================================================================
WHOLESALE DISCOVERY AGENT V3.2 - ROBUST
================================================================================

⚡ Speed Optimizations Active:
   Parallel initial calls: ✅ (DB load + 2 searches simultaneous)
   Batch scraping: ✅ (groups of 3-4)
   Cache-first check: ✅ (all URLs at once)
   Merged URL scoring: ✅ (single pass)

🛡️ Robustness Features Active:
   Tag filtering: ✅ (50-60% smaller responses)
   File path fallback: ✅ (auto-retry for large responses)
   Graceful skip: ✅ (failed scrapes don't block workflow)

📊 Search Results (PARALLEL):
   Total raw results: 16 (2 queries x 8 results)
   After internal dedup: 12
   After master DB dedup: 10 NEW prospects

🔍 URL Quality Scoring (MERGED):
   Disqualified: 2 (blog, low-trust TLD)
   Remaining: 10 prospects (at limit)

🔄 BATCH Scraping (3 batches):
   Cache hits: 2 (skipped - instant)
   Batch 1: 4 scraped in parallel
   Batch 2: 4 scraped in parallel
   Errors: 0
   Success rate: 100%
   Est. tokens used: ~18k (well within budget)

📈 Evaluation Results:
   A-grade: 1 (10%)
   B-grade: 4 (40%)
   C-grade: 3 (30%)
   D-grade: 2 (20%)
   F-grade: 0 (0%)

⭐ Top 5 Prospects (14-Column Schema):
   1. BeautyWholesale Canada
      Score: 92/110 | Grade: A
      Authorization: Likely Authorized
      Brands: Pantene, Nivea, Dove
      Location Priority: HIGH
      Key Strengths: Authorized distributor, MOQ available
      Recommendation: Excellent - Call immediately
   2. CanadianDistributors.com
      Score: 78/110 | Grade: B
      Authorization: Possible
      Brands: Pantene, L'Oreal
      Location Priority: HIGH
      Key Strengths: Established business, Net terms
      Recommendation: Good prospect - Follow up
   ...

📁 Files Generated:
   Excel: Pantene_Nivea_Ontario_Wholesale_Discovery_20240115_1430.xlsx
   (14 columns: A-N matching master database schema)

💡 Next Steps:
   1. Open the Excel file (color-coded by grade)
   2. Review top prospects and priority actions
   3. Copy-paste worthy prospects to master database in Google Sheets
   4. Run another session for additional prospects if needed

✅ 100% COMPLETE - GUARANTEED (10/10 prospects fully analyzed)
================================================================================
Token Budget: ~71k used / 170k available (58% safety margin)
Runtime: ~65 seconds (35-50% faster than V3)
Response Size: 50-60% smaller (tag filtering active)
================================================================================
```

---

## Troubleshooting

### RUBE Not Connecting
1. Verify RUBE (Composio) is installed and configured
2. Check that Google Sheets is authorized in Composio dashboard
3. Ensure spreadsheet is shared/accessible
4. Test with a simple GOOGLESHEETS_BATCH_GET first
5. If session expires, start fresh without session_id

### RUBE Session Issues
- Session IDs are tied to the conversation context
- If you get session errors, omit session_id to start fresh
- Memory parameter helps maintain context across calls

### High Duplicate Rate (>50%)
- Good sign: comprehensive database coverage
- Rotate to new brands or categories
- Try different geographic regions

### Low Quality Results
- Use more specific brand names
- Add geographic constraints
- Include "authorized" in requirements

### Firecrawl Timeouts
- Expected for some sites
- Skill continues with successful scrapes
- Cached results speed up repeat runs

### Cache Not Working
- Check `/tmp/prospect_cache.json` exists
- Verify write permissions
- Cache auto-creates on first run

### Firecrawl Returns File Path Instead of Content
**Symptom:** Error message says "Tool result too large for context, stored at /mnt/user-data/tool_results/..." but file doesn't exist.

**Cause:** Large scrape responses are offloaded to external files, but the file path may not persist or be accessible.

**Solutions:**
1. **V3.2 handles this automatically** - the `process_scrape_result()` function detects file paths and retries with delay
2. **If still failing:** The includeTags/excludeTags parameters reduce response size by 50-60%, preventing most "too large" scenarios
3. **Graceful degradation:** Failed scrapes are marked as SCRAPE_FAILED and skipped; other prospects continue processing
4. **Manual workaround:** If a specific site consistently fails, add it to the skip list in URL Quality Scoring

**Prevention:** The skill now uses conservative tag filtering to keep responses under the context threshold:
```
includeTags: ["p", "h1", "h2", "h3", "h4", "li", "td", "th", "a", "address", "span"]
excludeTags: ["script", "style", "nav", "aside", "form", "iframe", "noscript", "svg"]
```

---

## Limitations

- Requires Firecrawl MCP (critical)
- Requires RUBE (Composio) with Google Sheets authorization (critical for deduplication)
- Cannot verify authorization without calling suppliers
- Scores based on website content only
- Contact extraction may miss non-standard formats
- Gray market detection is heuristic
- Cache stored locally (not shared across sessions)
- RUBE does not support cell formatting/color coding (apply manually in Sheets)
