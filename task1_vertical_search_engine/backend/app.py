from flask import Flask, request, jsonify
from flask_cors import CORS
from database.mongo import db
from ranking.vsm import VectorSpaceModel
from scheduler.jobs import init_scheduler
from crawler.spider import PurePortalCrawler
import threading
import os

app = Flask(__name__)
CORS(app)

# Global VSM instance
vsm = VectorSpaceModel()

def build_index():
    print("Building search index from database...")
    docs = db.get_all_research_outputs()
    vsm.build_index(docs)
    print(f"Index built successfully with {len(docs)} documents.")

@app.route('/api/search', methods=['GET'])
def search():
    query = request.args.get('q', '')
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    
    if not query:
        return jsonify({"results": [], "total": 0, "page": page, "limit": limit})
        
    all_results = vsm.search(query, k=10)
    total = len(all_results)
    
    # Pagination
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_results = all_results[start_idx:end_idx]
    
    return jsonify({
        "results": paginated_results,
        "total": total,
        "page": page,
        "limit": limit
    })

@app.route('/api/publications', methods=['GET'])
def get_all_publications():
    page = int(request.args.get('page', 1))
    limit = int(request.args.get('limit', 10))
    
    docs = db.get_all_research_outputs()
    total = len(docs)
    
    start_idx = (page - 1) * limit
    end_idx = start_idx + limit
    paginated_results = docs[start_idx:end_idx]
    
    for doc in paginated_results:
        doc['cosine_similarity'] = 1.0
        
    return jsonify({
        "results": paginated_results,
        "total": total,
        "page": page,
        "limit": limit
    })

@app.route('/api/stats', methods=['GET'])
def get_stats():
    outputs_count = db.research_outputs.count_documents({})
    profiles_count = db.profiles.count_documents({})
    crawl_interval = os.getenv("CRAWL_INTERVAL_MONTHS", "3")
    
    last_crawl = db.crawl_metadata.find_one({}, sort=[("timestamp", -1)])
    last_crawled_date = last_crawl["timestamp"].strftime("%Y-%m-%d") if last_crawl and "timestamp" in last_crawl else "Never"
    
    return jsonify({
        "research_publications": outputs_count,
        "profiles_indexed": profiles_count,
        "crawl_interval_months": crawl_interval,
        "last_crawled": last_crawled_date
    })

@app.route('/api/suggest', methods=['GET'])
def suggest():
    query = request.args.get('q', '').lower()
    if not query:
        return jsonify([])
        
    # Find matching terms in VSM vocabulary
    suggestions = [term for term in vsm.vocabulary if term.startswith(query)]
    
    # Return top 5 suggestions
    return jsonify(suggestions[:5])

@app.route('/api/crawler/run', methods=['POST'])
def trigger_crawler():
    def crawl_and_reindex():
        crawler = PurePortalCrawler()
        crawler.start_crawl()
        build_index()
        
    thread = threading.Thread(target=crawl_and_reindex)
    thread.start()
    return jsonify({"message": "Crawler started in background."}), 202

@app.route('/api/evaluation', methods=['GET'])
def evaluate_search():
    query = request.args.get('q', 'research')
    try:
        from ranking.evaluation import SearchEvaluator
        evaluator = SearchEvaluator(vsm)
        result = evaluator.evaluate_query(query)
        
        if result is None:
            return jsonify({"error": "Evaluation dataset not found"}), 404
            
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    # Initialize scheduler
    init_scheduler()
    
    # Build initial index
    build_index()
    
    # Start API
    port = int(os.getenv("PORT", os.getenv("TASK1_PORT", 5002)))
    app.run(host="0.0.0.0", port=port, debug=False)
