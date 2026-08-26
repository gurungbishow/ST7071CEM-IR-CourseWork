import os
import string
import pandas as pd
import joblib
import nltk
from nltk.corpus import stopwords, wordnet
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.cluster import KMeans
from sklearn.decomposition import PCA

# Ensure NLTK resources are available
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt', quiet=True)
try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords', quiet=True)
try:
    nltk.data.find('corpora/wordnet')
except LookupError:
    nltk.download('wordnet', quiet=True)

# Eagerly load wordnet to prevent threading issues in Flask
wordnet.ensure_loaded()

class DocumentClusterer:
    """Encapsulates the document clustering workflow using TF‑IDF and K‑Means.

    Provides methods to train, classify, and retrieve model diagnostics.
    """

    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        self.vectorizer = TfidfVectorizer(
            max_features=15000,
            stop_words='english',
            max_df=0.6,
            min_df=3,
            sublinear_tf=True,       # log-scale TF dampens high-freq terms
            ngram_range=(1, 2),      # unigrams + bigrams improve separation
        )
        self.kmeans = KMeans(n_clusters=3, random_state=99, n_init=20)
        self.cluster_to_category = {}
        # Paths
        self.base_dir = os.path.dirname(os.path.abspath(__file__))
        self.model_path = os.path.join(self.base_dir, 'kmeans_model.pkl')
        self.vectorizer_path = os.path.join(self.base_dir, 'vectorizer.pkl')
        self.mapping_path = os.path.join(self.base_dir, 'cluster_mapping.pkl')
        self.model_info_path = os.path.join(self.base_dir, 'model_info.pkl')
        self.pca_data_path = os.path.join(self.base_dir, 'pca_data.pkl')
        self.cm_data_path = os.path.join(self.base_dir, 'cm_data.pkl')
        self.dataset_path = os.path.join(os.path.dirname(self.base_dir), 'dataset', 'dataset.csv')
        # Caches
        self._cached_model_info = None
        self._cached_pca_data = None
        self._cached_cm_data = None

    def preprocess_text(self, text):
        """Clean and lemmatize input text."""
        if not isinstance(text, str):
            return ""
        text = text.lower()
        text = text.translate(str.maketrans('', '', string.punctuation))
        tokens = word_tokenize(text)
        processed = [self.lemmatizer.lemmatize(tok) for tok in tokens if tok not in self.stop_words and not tok.isnumeric()]
        return " ".join(processed)

    def train(self):
        """Load data, train K‑Means, and map clusters to categories."""
        print("Loading dataset...")
        df = pd.read_csv(self.dataset_path)
        print("Preprocessing documents...")
        df['processed_text'] = df['content'].apply(self.preprocess_text)
        print("Applying TF-IDF...")
        X = self.vectorizer.fit_transform(df['processed_text'])
        print("Training K-Means (K=3)...")
        df['cluster'] = self.kmeans.fit_predict(X)
        print("Mapping clusters to categories...")
        for cluster_id in range(3):
            cluster_docs = df[df['cluster'] == cluster_id]
            most_common = cluster_docs['category'].mode()[0]
            self.cluster_to_category[cluster_id] = most_common
            print(f"  Cluster {cluster_id} -> {most_common}")
        # Persist models
        joblib.dump(self.kmeans, self.model_path)
        joblib.dump(self.vectorizer, self.vectorizer_path)
        joblib.dump(self.cluster_to_category, self.mapping_path)
        # Reset caches
        self._cached_model_info = None
        self._cached_pca_data = None
        self._cached_cm_data = None
        
        # Remove old cached files
        for path in [self.model_info_path, self.pca_data_path, self.cm_data_path]:
            if os.path.exists(path):
                os.remove(path)
                
        # Precompute and cache the slow parts
        print("Precomputing model info, PCA, and confusion matrix...")
        self.get_model_info()
        self.get_pca_data()
        self.get_confusion_matrix_data()

        return {"total_documents": len(df), "cluster_mapping": self.cluster_to_category, "inertia": self.kmeans.inertia_}

    def load_model(self):
        """Load persisted models if they exist."""
        if os.path.exists(self.model_path) and os.path.exists(self.vectorizer_path) and os.path.exists(self.mapping_path):
            self.kmeans = joblib.load(self.model_path)
            self.vectorizer = joblib.load(self.vectorizer_path)
            self.cluster_to_category = joblib.load(self.mapping_path)
            return True
        return False

    def classify(self, text):
        """Classify a piece of text and return cluster details."""
        if not self.cluster_to_category:
            if not self.load_model():
                raise RuntimeError("Model not trained yet.")
        processed = self.preprocess_text(text)
        vec = self.vectorizer.transform([processed])
        distances = self.kmeans.transform(vec)[0]
        pred_cluster = self.kmeans.predict(vec)[0]
        pred_category = self.cluster_to_category[pred_cluster]
        return {
            "predicted_category": pred_category,
            "cluster_id": int(pred_cluster),
            "distances": {self.cluster_to_category[i]: float(distances[i]) for i in range(3)}
        }

    def get_model_info(self):
        """Return model statistics, computing them if needed."""
        if not self.cluster_to_category:
            self.load_model()
        if self._cached_model_info is not None:
            return self._cached_model_info
        if os.path.exists(self.model_info_path):
            self._cached_model_info = joblib.load(self.model_info_path)
            if os.path.exists(self.model_path):
                self._cached_model_info["trained_date"] = pd.to_datetime(os.path.getmtime(self.model_path), unit='s').strftime('%Y-%m-%d')
            return self._cached_model_info

        trained_date = "Unknown"
        if os.path.exists(self.model_path):
            trained_date = pd.to_datetime(os.path.getmtime(self.model_path), unit='s').strftime('%Y-%m-%d')
        accuracy = "N/A"
        distribution = {}
        try:
            df = pd.read_csv(self.dataset_path)
            distribution = df['category'].value_counts().to_dict()
            df['processed_text'] = df['content'].apply(self.preprocess_text)
            X = self.vectorizer.transform(df['processed_text'])
            clusters = self.kmeans.predict(X)
            preds = [self.cluster_to_category.get(c, "Unknown") for c in clusters]
            correct = sum(t == p for t, p in zip(df['category'], preds))
            accuracy = f"{(correct / len(df)) * 100:.1f}%"
        except Exception as e:
            accuracy = f"Error: {e}"
            print(f"Error calculating accuracy: {e}")
        self._cached_model_info = {
            "accuracy": accuracy,
            "inertia": float(self.kmeans.inertia_) if hasattr(self.kmeans, 'inertia_') else 0,
            "trained_date": trained_date,
            "distribution": {k: int(v) for k, v in distribution.items()}
        }
        joblib.dump(self._cached_model_info, self.model_info_path)
        return self._cached_model_info

    def get_pca_data(self):
        """Compute 2‑D PCA projection for visualisation."""
        if not self.cluster_to_category:
            self.load_model()
        if self._cached_pca_data is not None:
            return self._cached_pca_data
        if os.path.exists(self.pca_data_path):
            self._cached_pca_data = joblib.load(self.pca_data_path)
            return self._cached_pca_data

        df = pd.read_csv(self.dataset_path)
        df['processed_text'] = df['content'].apply(self.preprocess_text)
        X = self.vectorizer.transform(df['processed_text'])
        clusters = self.kmeans.predict(X)
        pca = PCA(n_components=2)
        X_pca = pca.fit_transform(X.toarray())
        centroids = pca.transform(self.kmeans.cluster_centers_)
        points = []
        for i in range(len(X_pca)):
            points.append({
                "x": float(X_pca[i][0]),
                "y": float(X_pca[i][1]),
                "category": self.cluster_to_category[clusters[i]],
                "type": "document"
            })
        for i in range(len(centroids)):
            points.append({
                "x": float(centroids[i][0]),
                "y": float(centroids[i][1]),
                "category": self.cluster_to_category[i],
                "type": "centroid"
            })
        self._cached_pca_data = points
        joblib.dump(self._cached_pca_data, self.pca_data_path)
        return points

    def get_confusion_matrix_data(self):
        """Generate confusion‑matrix data for evaluating clustering quality."""
        if self._cached_cm_data is not None:
            return self._cached_cm_data
        if not self.load_model():
            return None
        if os.path.exists(self.cm_data_path):
            self._cached_cm_data = joblib.load(self.cm_data_path)
            return self._cached_cm_data

        from sklearn.metrics import confusion_matrix
        if not os.path.exists(self.dataset_path):
            return None
        df = pd.read_csv(self.dataset_path)
        X = self.vectorizer.transform(df['content'].apply(self.preprocess_text))
        pred_clusters = self.kmeans.predict(X)
        pred_categories = [self.cluster_to_category[c] for c in pred_clusters]
        actual = df['category'].tolist()
        labels = sorted(set(actual))
        cm = confusion_matrix(actual, pred_categories, labels=labels)
        metrics = []
        for i, label in enumerate(labels):
            tp = cm[i, i]
            fp = sum(cm[:, i]) - tp
            fn = sum(cm[i, :]) - tp
            precision = tp / (tp + fp) if (tp + fp) > 0 else 0
            recall = tp / (tp + fn) if (tp + fn) > 0 else 0
            f1 = (2 * precision * recall) / (precision + recall) if (precision + recall) > 0 else 0
            metrics.append({"category": label, "precision": round(precision, 4), "recall": round(recall, 4), "f1": round(f1, 4)})
        self._cached_cm_data = {"labels": labels, "matrix": cm.tolist(), "metrics": metrics}
        joblib.dump(self._cached_cm_data, self.cm_data_path)
        return self._cached_cm_data

if __name__ == "__main__":
    DocumentClusterer().train()
