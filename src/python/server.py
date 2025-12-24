"""
Web Server for Lokesh.ai

This module provides a Flask-based web server with API endpoints:
- /api/process - Process queries
- /api/statistics - Get application statistics
- /api/knowledge_base - Get knowledge base
- /api/add_fact - Add fact to knowledge base
- /api/add_rule - Add rule to knowledge base
"""

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import json
import logging
import os
import sys
from datetime import datetime

# Add src directory to the path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'python'))

from main import LokeshAI, LokeshAIAPI, ProcessingRequest

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Initialize Lokesh.ai
try:
    lokesh_ai = LokeshAI()
    api = LokeshAIAPI(lokesh_ai)
    logger.info("Lokesh.ai initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Lokesh.ai: {e}")
    lokesh_ai = None
    api = None

# Serve static files
@app.route('/')
def index():
    """Serve the main HTML page"""
    return send_from_directory('../', 'index.html')

@app.route('/static/<path:filename>')
def static_files(filename):
    """Serve static files"""
    return send_from_directory('../static', filename)

# API Routes
@app.route('/api/process', methods=['POST'])
def process_query():
    """Process a query"""
    if not api:
        return jsonify({"error": "Lokesh.ai not initialized"}), 500
    
    try:
        data = request.get_json()
        
        if not data:
            return jsonify({"error": "No JSON data provided"}), 400
        
        query = data.get('query')
        logic_type = data.get('logic_type', 'fol')
        config = data.get('config', {})
        
        if not query:
            return jsonify({"error": "Query is required"}), 400
        
        # Process the query
        result = api.process_query(query, logic_type, config)
        
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/statistics', methods=['GET'])
def get_statistics():
    """Get application statistics"""
    if not api:
        return jsonify({"error": "Lokesh.ai not initialized"}), 500
    
    try:
        stats = api.get_statistics()
        return jsonify(stats)
    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/knowledge_base', methods=['GET'])
def get_knowledge_base():
    """Get knowledge base"""
    if not api:
        return jsonify({"error": "Lokesh.ai not initialized"}), 500
    
    try:
        kb = api.get_knowledge_base()
        return jsonify(json.loads(kb))
    except Exception as e:
        logger.error(f"Error getting knowledge base: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/add_fact', methods=['POST'])
def add_fact():
    """Add a fact to the knowledge base"""
    if not api:
        return jsonify({"error": "Lokesh.ai not initialized"}), 500
    
    try:
        data = request.get_json()
        
        if not data or 'fact' not in data:
            return jsonify({"error": "Fact is required"}), 400
        
        result = api.add_fact(data['fact'])
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error adding fact: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/add_rule', methods=['POST'])
def add_rule():
    """Add a rule to the knowledge base"""
    if not api:
        return jsonify({"error": "Lokesh.ai not initialized"}), 500
    
    try:
        data = request.get_json()
        
        if not data or 'rule' not in data:
            return jsonify({"error": "Rule is required"}), 400
        
        result = api.add_rule(data['rule'])
        return jsonify(result)
        
    except Exception as e:
        logger.error(f"Error adding rule: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/health', methods=['GET'])
def health_check():
    """Health check endpoint"""
    return jsonify({
        "status": "healthy" if api else "unhealthy",
        "timestamp": datetime.now().isoformat(),
        "version": "1.0.0"
    })

@app.route('/api/config', methods=['GET'])
def get_config():
    """Get current configuration"""
    if not lokesh_ai:
        return jsonify({"error": "Lokesh.ai not initialized"}), 500
    
    try:
        return jsonify(lokesh_ai.config)
    except Exception as e:
        logger.error(f"Error getting config: {e}")
        return jsonify({"error": str(e)}), 500

# Error handlers
@app.errorhandler(404)
def not_found(error):
    return jsonify({"error": "Endpoint not found"}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({"error": "Internal server error"}), 500

# Main execution
if __name__ == '__main__':
    logger.info("Starting Lokesh.ai Web Server...")
    
    # Configuration
    host = os.getenv('LOKESH_HOST', '0.0.0.0')
    port = int(os.getenv('LOKESH_PORT', 5000))
    debug = os.getenv('LOKESH_DEBUG', 'False').lower() == 'true'
    
    logger.info(f"Server starting on {host}:{port} (debug={debug})")
    
    try:
        app.run(host=host, port=port, debug=debug)
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
    except Exception as e:
        logger.error(f"Server error: {e}")
        sys.exit(1)