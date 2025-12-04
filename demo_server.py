#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Demo Live Server with Fake Google-like Data for showcasing search effectiveness
Run: python demo_server.py
"""

import os
import sys
import webbrowser
sys.stdout.reconfigure(encoding='utf-8')
from pathlib import Path
from threading import Timer

from src.search_engine import SearchEngine
from src.api import create_app
from demo_data import generate_showcase_corpus


def open_browser(url, delay=2):
    """Open browser after delay"""
    def _open():
        try:
            webbrowser.open(url)
            print(f"\n✓ Browser opened: {url}")
        except Exception as e:
            print(f"Could not auto-open browser: {e}")
            print(f"Please manually visit: {url}")
    
    timer = Timer(delay, _open)
    timer.daemon = True
    timer.start()


def main():
    print("""
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║          🔍 MINI GOOGLE - DEMO SHOWCASE SERVER 🔍            ║
║                                                                ║
║            Fake Google with Realistic Tech Content            ║
║                    BM25 + PageRank Ranking                    ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
    """)
    
    # Build demo index
    print("\n📚 Building demo index with 1,000 realistic documents...")
    print("   Topics: Python, JavaScript, Web Dev, Data Science, ML, AI, Cloud, DevOps, Database, APIs\n")
    
    try:
        engine = SearchEngine()
        docs = generate_showcase_corpus(num_docs=1000)
        engine.build_index(docs)
        print(f"✓ Demo index built successfully!\n")
    except Exception as e:
        print(f"✗ Error building index: {e}")
        sys.exit(1)
    
    # Create Flask app with the engine
    app = create_app(engine=engine)
    
    # Server info
    url = 'http://localhost:5000'
    print("="*60)
    print("DEMO SERVER READY")
    print("="*60)
    print(f"  URL:           {url}")
    print(f"  Documents:     1,000 realistic tech articles")
    print(f"  Search Engine: BM25 + PageRank")
    print("="*60)
    
    print("\n🎯 Try these demo searches:")
    print("  • python")
    print("  • machine learning")
    print("  • web development")
    print("  • artificial intelligence")
    print("  • cloud computing")
    print("  • data science")
    
    print("\n" + "="*60 + "\n")
    
    # Open browser
    open_browser(url)
    
    # Run server
    try:
        app.run(host='127.0.0.1', port=5000, debug=False, use_reloader=False)
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Server error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
