# 🚀 Quick Start Guide - Live Server

## One-Command Start

### Windows
```powershell
python run_server.py
```

### macOS/Linux
```bash
python run_server.py
```

The server will:
1. ✅ Build/load the search index
2. ✅ Start Flask server on http://localhost:5000
3. ✅ Automatically open your browser
4. ✅ Display the beautiful search UI

## Advanced Usage

### Start with Custom Port
```bash
python run_server.py --port 8080
```

### Build with Custom Document Count
```bash
python run_server.py --build-index 5000
```

### Accept External Connections
```bash
python run_server.py --host 0.0.0.0
```
Then access from other machines: `http://YOUR_IP:5000`

### Debug Mode
```bash
python run_server.py --debug
```

### Don't Auto-Open Browser
```bash
python run_server.py --no-browser
```

## What You'll See

Once running, you'll have access to:

### 🔍 Web Interface
- Beautiful, modern search UI
- Real-time query suggestions
- Score breakdown visualization
- Index statistics dashboard
- One-click index building

### ⚡ REST API
- `/api/search?q=QUERY` - Search documents
- `/api/suggestions?q=QUERY` - Get search suggestions
- `/api/stats` - View index statistics
- `/api/document/{id}` - Get document details
- `/api/index/build` - Build new index
- `/api/health` - Server health check

### 📊 Features
- **10,000 documents** indexed by default
- **1,302 docs/second** indexing speed
- **102ms average** query latency
- **BM25 ranking** with field boosts
- **PageRank authority** scoring (30% weight)
- **LRU query caching** for speed
- **Multi-field indexing** (title, headings, body)

## Example Queries

Try these searches in the UI:
- `python`
- `machine learning`
- `web development`
- `data science`
- `artificial intelligence`
- `cloud computing`

## System Requirements

- Python 3.8+
- 100MB disk space (for index)
- Modern web browser
- No additional setup needed!

## Troubleshooting

### Port Already in Use
```bash
# Use different port
python run_server.py --port 8000
```

### Browser Won't Auto-Open
```bash
# Manually open browser
python run_server.py --no-browser
# Then visit: http://localhost:5000
```

### Index Building Takes Too Long
```bash
# Build smaller index
python run_server.py --build-index 1000
```

### API Connection Errors
1. Make sure server is running
2. Check port number (default: 5000)
3. Try `http://localhost:5000` in browser

## Performance Tips

1. **First query might be slow** - This is normal (index optimization)
2. **Repeated queries are instant** - They're cached
3. **Build index only once** - It's persisted to disk
4. **Use the UI for best experience** - Optimized layout and styling

## Architecture

```
┌─────────────────────┐
│   Web Browser UI    │  Beautiful search interface
├─────────────────────┤
│   Flask API Server  │  REST endpoints
├─────────────────────┤
│  Search Engine      │  Query processing
├─────────────────────┤
│  Inverted Index     │  10K documents
├─────────────────────┤
│  Ranking System     │  BM25 + PageRank
└─────────────────────┘
```

## Next Steps

1. ✅ Run `python run_server.py`
2. ✅ Try some searches
3. ✅ Check out the GitHub repo
4. ✅ Deploy to production with Gunicorn
5. ✅ Integrate with your application

## Deployment (Production)

For production deployment, use Gunicorn:

```bash
pip install gunicorn
gunicorn -w 4 -b 0.0.0.0:5000 "src.api:create_app()"
```

## Questions?

- Check `README.md` for full documentation
- Review `ARCHITECTURE.md` for technical details
- Browse GitHub issues for common questions
- See `CONTRIBUTING.md` for contributing code

---

**Happy Searching! 🔍**
