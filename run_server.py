#!/usr/bin/env python3
"""
Live Server for Mini Google Search Engine
Provides a beautiful web interface with live search capabilities
"""

import os
import sys
import webbrowser
from pathlib import Path
from threading import Timer

from src.search_engine import SearchEngine
from src.api import create_app


def open_browser(url, delay=2):
    """Open browser after delay to allow server startup"""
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


def print_banner():
    """Print startup banner"""
    banner = """
╔════════════════════════════════════════════════════════════════╗
║                                                                ║
║          🔍 MINI GOOGLE SEARCH ENGINE - LIVE SERVER 🔍        ║
║                                                                ║
║                    Production-Ready Search                    ║
║                  BM25 Ranking + PageRank Scoring              ║
║                                                                ║
╚════════════════════════════════════════════════════════════════╝
"""
    print(banner)


def main():
    """Main entry point for live server"""
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Start the Mini Google Search Engine live server',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s                           # Start server on port 5000, auto-open browser
  %(prog)s --port 8000               # Start on custom port
  %(prog)s --no-browser              # Start without opening browser
  %(prog)s --host 0.0.0.0            # Accept external connections
  %(prog)s --build-index 5000        # Build 5000 doc index on startup
        """
    )
    
    parser.add_argument(
        '--port',
        type=int,
        default=5000,
        help='Port to run server on (default: 5000)'
    )
    parser.add_argument(
        '--host',
        default='127.0.0.1',
        help='Host to bind to (default: 127.0.0.1)'
    )
    parser.add_argument(
        '--no-browser',
        action='store_true',
        help='Do not automatically open browser'
    )
    parser.add_argument(
        '--build-index',
        type=int,
        default=0,
        help='Number of documents to index on startup (0 to skip)'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Run in debug mode'
    )
    
    args = parser.parse_args()
    
    print_banner()
    
    # Determine if index should be built
    index_path = Path('indexes/search_index.pkl')
    should_build = args.build_index > 0 or not index_path.exists()
    
    if should_build:
        if args.build_index > 0:
            doc_count = args.build_index
        else:
            doc_count = 10000
        
        print(f"📚 Building search index with {doc_count} documents...")
        print("   This may take a minute on first run...\n")
        
        try:
            engine = SearchEngine()
            from src.crawler import SimpleCrawler
            crawler = SimpleCrawler()
            docs = crawler.generate_sample_corpus(num_docs=doc_count)
            engine.build_index(docs)
            print(f"✓ Index built successfully!\n")
        except Exception as e:
            print(f"✗ Error building index: {e}")
            sys.exit(1)
    else:
        print(f"✓ Using existing index: {index_path}\n")
    
    # Create Flask app
    app = create_app()
    
    # Print server info
    url = f'http://{args.host if args.host != "0.0.0.0" else "localhost"}:{args.port}'
    
    print("="*60)
    print("SERVER INFORMATION")
    print("="*60)
    print(f"  Status:       🟢 Starting")
    print(f"  URL:          {url}")
    print(f"  Host:         {args.host}")
    print(f"  Port:         {args.port}")
    print(f"  UI:           {url}")
    print(f"  API Base:     {url}/api")
    print("="*60)
    
    print("\nEndpoints:")
    print("  GET  /              - Web UI")
    print("  POST /api/search    - Search query")
    print("  POST /api/document  - Get document details")
    print("  POST /api/stats     - Index statistics")
    print("  POST /api/suggestions - Query suggestions")
    print("  POST /api/index/build - Build new index")
    print("  POST /api/health    - Health check")
    
    print("\nKeyboard shortcuts:")
    print("  Ctrl+C - Stop server")
    
    print("\n" + "="*60 + "\n")
    
    # Open browser if not disabled
    if not args.no_browser:
        open_browser(url)
    
    # Run server
    try:
        app.run(
            host=args.host,
            port=args.port,
            debug=args.debug,
            use_reloader=False
        )
    except KeyboardInterrupt:
        print("\n\n✓ Server stopped")
        sys.exit(0)
    except Exception as e:
        print(f"\n✗ Server error: {e}")
        sys.exit(1)


if __name__ == '__main__':
    main()
