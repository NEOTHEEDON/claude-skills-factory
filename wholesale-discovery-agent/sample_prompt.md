# Sample Prompts for Wholesale Discovery Agent V2 (RUBE Integration)

## Quick Start

```
Hey Claude—I just added the "wholesale-discovery-agent" skill.
Run wholesale discovery for: Pantene, Nivea, Dove in Ontario
```

---

## Core Use Cases

### Use Case 1: Brand-Focused Discovery (Most Common)

Find authorized distributors for specific brands:

```
Run wholesale discovery for: Pantene, Nivea, Dove, Herbal Essences in Ontario
```

```
Run wholesale discovery for: Sony, Samsung, LG electronics in California
```

```
Run wholesale discovery for: Nike, Adidas, Under Armour in Texas
```

### Use Case 2: Quick Scan (Fewer Prospects)

For faster results, override the default 30 scrapes:

```
Run wholesale discovery for: Pantene in Ontario (quick scan, scrape 15)
```

```
Run wholesale discovery for: Nike, Adidas (scrape 10)
```

### Use Case 3: Deep Scan (More Prospects)

For comprehensive coverage:

```
Run wholesale discovery for: LEGO, Hasbro, Mattel (scrape 50)
```

### Use Case 4: With Requirements

Find suppliers meeting specific business needs:

```
Run wholesale discovery for: Sony electronics with low MOQ
```

```
Run wholesale discovery for: beauty brands in Ontario with net-30 terms
```

```
Run wholesale discovery for: Nike, Adidas with FBA shipping
```

### Use Case 5: Category-Based

Find suppliers for a product category:

```
Run wholesale discovery for: kitchen supplies in Canada
```

```
Run wholesale discovery for: pet supplies and accessories in Ontario
```

---

## Expected Workflow

When you run the skill, expect this optimized sequence:

### 1. Query Generation
```
Generated 5 search queries:
1. "authorized Pantene Nivea distributors Ontario wholesale"
2. "Pantene Nivea Dove wholesale Ontario authorized dealers"
3. "authorized personal care brands Ontario Pantene Nivea"
4. "Pantene Nivea Dove Herbal Essences authorized distributors Ontario"
5. "personal care wholesale Ontario authorized brands"

Proceed with these queries? (confirm or suggest changes)
```

### 2. PHASE 1: Fast Search
```
🔍 PHASE 1: Fast Search & Discovery
   Brands: Pantene, Nivea, Dove, Herbal Essences
   Region: Ontario

Query 1/5: Found 20 results
Query 2/5: Found 18 results
Query 3/5: Found 20 results
Query 4/5: Found 19 results
Query 5/5: Found 20 results

📊 Search phase complete: 97 total results
```

### 3. Deduplication
```
🔄 Deduplicating results...
   After internal dedup: 65 unique prospects

📊 Loading master database via RUBE (Composio)...
   Using sheet: Wholesale Leads
✅ Master database loaded: 347 existing prospects
   Session ID: abc123... (retained for updates)

   Duplicates filtered: 12 (18.5%)
   NEW prospects: 53
   ✅ Excellent - discovering many new prospects
```

### 4. Domain Filtering
```
🔍 Applying domain reputation filter...
   Filtered out 8 low-quality domains
   Remaining: 45 quality prospects
```

### 5. PHASE 2: Selective Scraping
```
🔬 PHASE 2: Selective Deep Analysis
   Scraping top 30 prospects (filtered from 45)
   Estimated time: ~150 seconds (~2 min)

🔄 Scraping 30 prospects...
   [1/30] BeautyWholesale Canada...
          ⚡ Cache hit - using saved data
   [2/30] CanadianDistributors.com...
          ✅ Scraped (4,523 chars)
   [3/30] WholesaleSupply.ca...
          ❌ Failed to scrape

   📊 Progress: 15/30 | Success: 93% | Cache hits: 5 | Errors: 1

✅ Scraping complete:
   Total: 30
   Cache hits: 7 (saved ~14,000 tokens)
   New scrapes: 21
   Errors: 2
```

### 6. Evaluation & Results
```
📈 Evaluating prospects...
   [5/28] Avg score: 67.4/110
   [10/28] Avg score: 71.2/110
   ...

✅ Evaluation complete: 28 prospects scored
```

### 7. Final Summary
```
================================================================================
WHOLESALE DISCOVERY AGENT - DISCOVERY COMPLETE
================================================================================

📊 Search Results:
   Total raw results: 97
   After internal dedup: 65
   After master DB dedup: 53 NEW prospects

🔍 Domain Filtering:
   Filtered out: 8 low-quality domains
   Remaining: 45 quality prospects

🔄 Scraping (30 prospects):
   Cache hits: 7 (saved ~14,000 tokens)
   New scrapes: 21
   Errors: 2
   Success rate: 93%

📈 Evaluation Results:
   A-grade: 3 (10%)
   B-grade: 12 (40%)
   C-grade: 8 (27%)
   D-grade: 5 (17%)
   F-grade: 2 (7%)

⭐ Top 5 Prospects:
   1. BeautyWholesale Canada
      Score: 92/110 | Grade: A
      Contact: sales@beautywholesale.ca | (416) 555-1234
      Ships to Ontario: Yes (HIGH confidence)
      CALL IMMEDIATELY - Excellent prospect

   2. Ontario Beauty Supply
      Score: 87/110 | Grade: A
      Contact: info@ontariobeauty.ca | (905) 555-5678
      Ships to Ontario: Yes (HIGH confidence)
      CALL IMMEDIATELY - Excellent prospect
   ...

💾 Master Database Updated:
   Added 23 prospects (A, B, C grades)
   Rows: 348 to 370

📁 Files Generated:
   Excel: Pantene_Nivea_Dove_Ontario_Wholesale_Discovery_20240115_1430.xlsx

================================================================================
```

---

## V2 Features (RUBE Integration)

### Reliable Google Sheets Connectivity
V2 uses RUBE (Composio) instead of direct Google Sheets MCP, providing 99% connection reliability (vs 60-70% with MCP's Errno 49 issues).

### Auto-Database Updates
No more manual copy-paste! The skill automatically adds worthy prospects (C-grade or better) to your master database via RUBE.

### Session Management
RUBE maintains session context across calls, improving reliability and reducing errors.

### Cache System
Repeat searches are 90% faster and cheaper. Previously scraped sites are cached for 7 days.

### Contact Extraction
Emails and phone numbers are automatically extracted and added to the Excel report.

### Regional Verification
Each prospect is verified for shipping to your target region with confidence levels (HIGH/MEDIUM/LOW).

### Domain Pre-Filtering
Low-quality domains (free hosting, spammy patterns) are filtered BEFORE scraping to save tokens.

### Intelligent Content Truncation
Only relevant content (wholesale terms, contact info, business details) is kept. Navigation and footers are discarded.

---

## Tips for Best Results

### 1. Be Specific with Brands
```
Good: "Pantene, Nivea, Dove, Herbal Essences"
Bad: "beauty brands" or "shampoo companies"
```

### 2. Include Geographic Focus
```
Good: "in Ontario" or "in Canada"
Bad: no region (searches too broadly)
```

### 3. Use Quick Scan for Testing
```
"Run wholesale discovery for: Nike in Ontario (scrape 10)"
```
Good for testing queries before doing a full 30-prospect scan.

### 4. Check Cache Benefits
Look for "Cache hits" in the output. High cache hits = saved tokens and faster runtime.

### 5. Monitor Duplicate Rates
- <20%: Excellent - finding many new prospects
- 20-50%: Good - some overlap with existing database
- >50%: Consider rotating to new brands/categories

### 6. Review Generated Queries
Before confirming, check that queries match your intent. You can suggest changes.

---

## Troubleshooting

### RUBE/Google Sheets Warning
```
⚠️ WARNING: Could not load master database
```
**Fix:** Ensure RUBE (Composio) is installed and Google Sheets is authorized in the Composio dashboard.

### High Error Rate
```
Errors: 15 (50%)
```
**Cause:** Some sites block scrapers or are temporarily down.
**Action:** The skill continues with successful scrapes. Re-run later for failed sites.

### No A-Grade Prospects
**Cause:** Strict scoring based on actual website content.
**Action:** B-grade prospects are still good! Review them manually.

### Cache Not Working
**Check:** `/tmp/prospect_cache.json` should exist after first run.
**Fix:** Ensure write permissions to /tmp directory.

---

## Output Files

### 1. Excel Report (22 Columns)
- Color-coded by grade (green=A, yellow=B, orange=C, red=D/F)
- Clickable website links
- Contact emails and phones extracted
- Regional shipping verification
- MOQ and payment terms
- Key strengths and red flags

### 2. Master Database Update
- Automatic addition of C-grade or better prospects
- 7 columns: Company, URL, Grade, Score, Date, Email, Phone
- No manual copy-paste required!

### 3. Console Summary
- Complete statistics
- Top 5 prospects with details
- Performance metrics (cache hits, token savings)
