from flask import Flask, request, jsonify
from flask_cors import CORS
from database.mongo import db
from clustering.kmeans import DocumentClusterer
import threading
import os
from datetime import datetime

app = Flask(__name__)
CORS(app)

clusterer = DocumentClusterer()
# Try to load the model on startup
try:
    if clusterer.load_model():
        print("K-Means Model loaded successfully.")
    else:
        print("Model not found. Please train the model first.")
except Exception as e:
    print(f"Error loading model: {e}")

@app.route('/api/classify', methods=['POST'])
def classify_text():
    data = request.json
    text = data.get('text', '')
    
    if not text:
        return jsonify({"error": "No text provided"}), 400
        
    try:
        result = clusterer.classify(text)
        
        # Save to database
        prediction_record = {
            "input_text": text,
            "predicted_category": result["predicted_category"],
            "cluster_id": result["cluster_id"],
            "distances": result["distances"],
            "timestamp": datetime.now()
        }
        db.save_prediction(prediction_record.copy()) # copy because mongo adds _id
        
        return jsonify(prediction_record)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/classification-history', methods=['GET'])
def get_history():
    limit = int(request.args.get('limit', 50))
    history = db.get_predictions(limit)
    return jsonify({"history": history})

@app.route('/api/classification-history/<prediction_id>', methods=['DELETE'])
def delete_history_item(prediction_id):
    try:
        db.delete_prediction(prediction_id)
        return jsonify({"message": "Deleted successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/classification-history', methods=['DELETE'])
def clear_all_history():
    try:
        db.delete_all_predictions()
        return jsonify({"message": "All history deleted successfully"})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/model_info', methods=['GET'])
def get_model_info():
    try:
        info = clusterer.get_model_info()
        return jsonify(info)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/pca', methods=['GET'])
def get_pca():
    try:
        points = clusterer.get_pca_data()
        return jsonify({"points": points})
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/api/confusion_matrix', methods=['GET'])
def get_confusion_matrix():
    try:
        data = clusterer.get_confusion_matrix_data()
        if data is None:
            return jsonify({"error": "Model not trained or data not found"}), 404
        return jsonify(data)
    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    port = int(os.getenv("PORT", os.getenv("TASK2_PORT", 5003)))
    app.run(host="0.0.0.0", port=port, debug=False)
