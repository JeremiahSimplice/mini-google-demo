# 🔍 Mini Google Demo Server Guide

## Quick Start

Launch the **fake Google** with realistic tech content in one command:

```bash
python demo_server.py
```

The server will:
- ✅ Generate 1,000 realistic tech documents (Python, JavaScript, Web Dev, ML, AI, Cloud, etc.)
- ✅ Build a BM25 + PageRank search index (~1 second)
- ✅ Open your browser to `http://localhost:5000`
- ✅ Display a beautiful Google-like interface

## Demo Features

### What's Included

- **1,000 realistic documents** covering 10 tech topics
- **11 major tech websites** (GitHub, Stack Overflow, Medium, Dev.to, etc.)
- **BM25 + PageRank ranking** - combines text relevance with link authority
- **Beautiful search interface** - responsive, modern design
- **Real-time suggestions** - autocomplete as you type
- **Search result details** - score breakdown and ranking factors

### Try These Search Queries

```
python                      # Find Python-related content
machine learning            # ML, AI, and data science
web development             # Frontend, backend, full-stack
artificial intelligence     # AI/ML algorithms and models
cloud computing             # AWS, Azure, cloud platforms
data science                # Data analysis and visualization
```

## Technical Stack

| Component | Technology |
|-----------|-----------|
| **Frontend** | HTML5, CSS3, Vanilla JavaScript |
| **Backend** | Flask + Flask-CORS |
| **Search** | BM25 algorithm + PageRank |
| **Data** | Realistic tech content (1,000 docs) |
| **Performance** | ~100ms query latency |

## API Endpoints

### Search
```
GET /api/search?q=<query>&k=<results>
```
Example:
```bash
curl "http://localhost:5000/api/search?q=python&k=10"
```

### Statistics
```
GET /api/stats
```
Returns indexing statistics and document count.

### Suggestions
```
GET /api/suggestions?q=<prefix>
```
Returns autocomplete suggestions.

## File Structure

```
demo_server.py          # Main server launcher
demo_data.py            # Realistic data generator
src/api.py              # Flask REST API
src/search_engine.py    # BM25 + PageRank engine
src/inverted_index.py   # Full-text indexing
ui/index.html           # Modern search interface
```

## Performance

| Metric | Value |
|--------|-------|
| **Index Build Time** | ~0.8 seconds |
| **Average Query Latency** | ~100 milliseconds |
| **Cached Query Latency** | <1 millisecond |
| **Index Size** | ~5 MB for 1,000 docs |
| **Memory Usage** | ~50-100 MB |

## Showcase Highlights

### 1. Effective Ranking
The demo shows how BM25 + PageRank combines:
- **Text relevance** (70% weight) - title and body matching
- **Link authority** (30% weight) - document importance

### 2. Multi-field Indexing
Queries search across:
- Page titles (highest boost)
- Headings (medium boost)
- Body text (standard weight)

### 3. Query Performance
- **Real-time suggestions** as you type
- **Fast search results** sub-100ms for typical queries
- **Result caching** for repeated queries

### 4. Result Quality
Each search result shows:
- **Title** - document name
- **URL** - source website
- **Snippet** - context preview
- **Score** - relevance + authority combined
- **Ranking factors** - breakdown of BM25 and PageRank

## Customization

### Generate Different Dataset Sizes

Edit `demo_server.py` line 18:
```python
docs = generate_showcase_corpus(num_docs=5000)  # Change 1000 to desired size
```

Estimated build times:
- 1,000 docs: ~1 second
- 5,000 docs: ~3 seconds
- 10,000 docs: ~8 seconds

### Add More Topics

Edit `demo_data.py` and add to the `TOPICS` dictionary:
```python
"Your Topic": [
    "Content snippet 1",
    "Content snippet 2",
    # ... up to 8 snippets per topic
]
```

## Troubleshooting

### Port Already in Use
If port 5000 is taken, the server will fail to start. Kill existing processes:
```bash
# Windows PowerShell
Get-Process python | Stop-Process -Force
```

### Server Won't Start
Ensure dependencies are installed:
```bash
pip install flask flask-cors
```

### Search Returns No Results
This can happen with very specific queries. Try broader terms or check the suggestions dropdown.

## Architecture Explanation

### How Ranking Works

1. **BM25 Scoring** (70% weight)
   - Measures text relevance
   - Accounts for term frequency and document length
   - Applied to title (3x boost), headings (2x boost), body (1x)

2. **PageRank Scoring** (30% weight)
   - Measures document importance
   - Based on link graph structure
   - Iteratively computed until convergence

3. **Final Score**
   ```
   final_score = (0.7 × bm25_score) + (0.3 × pagerank_score)
   ```

### Query Processing Pipeline

```
User Query
    ↓
Token Processing (lowercase, split)
    ↓
Dictionary Lookup (resolve tokens to term IDs)
    ↓
Postings Retrieval (get docs containing tokens)
    ↓
BM25 Scoring (compute relevance)
    ↓
Merge with PageRank (combine scores)
    ↓
Sort by Combined Score
    ↓
Return Top-K Results
```

## Production Notes

This demo server uses Flask's development server for simplicity. For production:

1. Use a production WSGI server (Gunicorn, uWSGI)
2. Persist index to disk with `engine.save_index()`
3. Load pre-built indexes on startup
4. Implement rate limiting
5. Add query logging and analytics
6. Deploy behind a reverse proxy (Nginx)

## Next Steps

1. **Explore rankings** - Try different queries and note result ordering
2. **Check statistics** - See `/api/stats` for index details
3. **Review source** - Examine `src/search_engine.py` for algorithm details
4. **Scale up** - Modify doc count and rebuild index
5. **Deploy** - Use production deployment guide

## Support

For issues with:
- **Search results** - Check URL patterns and snippets in demo_data.py
- **Performance** - Reduce doc count in demo_server.py
- **API errors** - Check Flask logs in terminal

## License

MIT - See LICENSE file

---

**Enjoy exploring Mini Google!** 🚀
