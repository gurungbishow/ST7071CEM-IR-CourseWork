import pandas as pd
import numpy as np
from sklearn.metrics import confusion_matrix
import os

class SearchEvaluator:
    def __init__(self, search_engine):
        self.search_engine = search_engine
        
        # Load test dataset from task 2
        current_dir = os.path.dirname(os.path.abspath(__file__))
        data_path = os.path.join(current_dir, '..', '..', '..', 'task2_document_clustering', 'backend', 'dataset', 'dataset.csv')
        
        if os.path.exists(data_path):
            self.df = pd.read_csv(data_path)
        else:
            self.df = None

    def evaluate_query(self, query, top_k=20):
        # 1. Get search engine results (Retrieved)
        results = self.search_engine.search(query, k=top_k)
        
        # We need a way to identify documents. Since they don't have _id, let's use document_url as a unique identifier.
        retrieved_urls = [res.get('document_url') for res in results if res.get('document_url')]
        
        # 2. Define True Relevance (Relevant)
        # We assume a document is relevant if the query terms appear in the text
        query_terms = set(query.lower().split())
        
        # True values (1 if relevant, 0 if not)
        y_true = []
        # Predicted values (1 if retrieved, 0 if not)
        y_pred = []
        
        all_docs = self.search_engine.document_data
        
        if not all_docs:
            return None
            
        for doc in all_docs:
            text = str(doc.get('searchable_text', '')).lower()
            
            # Simple relevance judgment: relevant if it contains all query terms
            is_relevant = all(term in text for term in query_terms)
            
            doc_url = doc.get('document_url')
            is_retrieved = doc_url in retrieved_urls
            
            y_true.append(1 if is_relevant else 0)
            y_pred.append(1 if is_retrieved else 0)
            
        # Calculate confusion matrix
        cm = confusion_matrix(y_true, y_pred, labels=[0, 1])
        
        # Extract TP, FP, FN, TN
        tn, fp, fn, tp = cm.ravel()
        
        # Calculate metrics
        precision = tp / (tp + fp) if (tp + fp) > 0 else 0
        recall = tp / (tp + fn) if (tp + fn) > 0 else 0
        f1 = 2 * (precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
        
        return {
            "query": query,
            "confusion_matrix": {
                "tp": int(tp),
                "fp": int(fp),
                "fn": int(fn),
                "tn": int(tn)
            },
            "metrics": {
                "precision": round(precision, 4),
                "recall": round(recall, 4),
                "f1": round(f1, 4)
            }
        }
