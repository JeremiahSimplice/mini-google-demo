"""REST API for search engine."""

from flask import Flask, request, jsonify, send_file
from flask_cors import CORS
import json
import os
import sys

# Add parent directory to path for imports
sys.path.insert(0, os.path.dirname(os.path.dirname(__file__)))

from src.search_engine import SearchEngine
from src.crawler import SimpleCrawler


def create_app(index_dir: str = 'indexes', engine: SearchEngine = None) -> Flask:
    """Create and configure Flask app."""
    # Get the directory of this file
    basedir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    app = Flask(__name__, static_folder=os.path.join(basedir, 'ui'), static_url_path='/static')
    CORS(app)
    
    # Initialize search engine
    if engine is None:
        engine = SearchEngine(index_dir=index_dir)
        
        # Try to load existing index
        if os.path.exists(os.path.join(index_dir, 'index.pkl')):
            try:
                engine.load_index(index_dir)
                app.logger.info("Loaded existing index")
            except Exception as e:
                app.logger.error(f"Failed to load index: {e}")
    
    # Store engine in app context
    app.engine = engine
    
    @app.route('/api/search', methods=['GET'])
    def search():
        """Search endpoint."""
        query = request.args.get('q', '')
        top_k = int(request.args.get('k', 10))
        
        if not query:
            return jsonify({'error': 'Query parameter required'}), 400
        
        try:
            results = app.engine.search(query, top_k=top_k)
            return jsonify(results), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/document/<int:doc_id>', methods=['GET'])
    def get_document(doc_id: int):
        """Get document by ID."""
        try:
            doc = app.engine.get_document(doc_id)
            if doc is None:
                return jsonify({'error': 'Document not found'}), 404
            return jsonify(doc), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/stats', methods=['GET'])
    def get_stats():
        """Get search engine statistics."""
        try:
            stats = app.engine.get_stats()
            return jsonify(stats), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/index/build', methods=['POST'])
    def build_index():
        """Build index from sample corpus."""
        try:
            # Generate sample corpus
            crawler = SimpleCrawler()
            num_docs = request.json.get('num_docs', 10000) if request.json else 10000
            documents = crawler.generate_sample_corpus(num_docs=num_docs)
            
            # Build index
            result = app.engine.build_index(documents)
            
            # Save index
            os.makedirs(index_dir, exist_ok=True)
            app.engine.save_index(index_dir)
            
            return jsonify({
                'status': 'success',
                'build_info': result,
                'documents_indexed': len(documents)
            }), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/api/suggestions', methods=['GET'])
    def get_suggestions():
        """Get search suggestions."""
        query = request.args.get('q', '')
        
        if not query:
            return jsonify({'suggestions': []}), 200
        
        try:
            # Simple prefix matching for suggestions
            terms = app.engine.index.get_all_terms()
            suggestions = [t for t in terms if t.startswith(query.lower())][:10]
            return jsonify({'suggestions': suggestions}), 200
        except Exception as e:
            return jsonify({'error': str(e)}), 500
    
    @app.route('/health', methods=['GET'])
    def health():
        """Health check endpoint."""
        return jsonify({'status': 'ok'}), 200
    
    @app.route('/', methods=['GET'])
    def index():
        """Serve the main UI."""
        ui_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'ui', 'index.html')
        if os.path.exists(ui_path):
            return send_file(ui_path)
        else:
            return jsonify({'error': 'UI not found'}), 404
    
    return app


if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, port=5000)
