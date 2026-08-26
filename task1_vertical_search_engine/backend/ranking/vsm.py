import numpy as np
import nltk
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
import string

# Download required NLTK resources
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

class VectorSpaceModel:
    def __init__(self):
        self.lemmatizer = WordNetLemmatizer()
        self.stop_words = set(stopwords.words('english'))
        
        self.vocabulary = []
        self.idf = {}
        self.document_vectors = []
        self.document_data = [] # Stores original documents for retrieval

    def preprocess(self, text):
        """
        Text preprocessing pipeline:
        1. Lowercase
        2. Remove punctuation
        3. Tokenization
        4. Stop-word removal
        5. Lemmatization
        """
        if not text:
            return []
            
        # 1 & 2: Lowercase and remove punctuation
        text = str(text).lower()
        text = text.translate(str.maketrans('', '', string.punctuation))
        
        # 3: Tokenization
        tokens = word_tokenize(text)
        
        # 4 & 5: Stop-word removal and lemmatization
        processed_tokens = []
        for token in tokens:
            if token not in self.stop_words:
                lemmatized = self.lemmatizer.lemmatize(token)
                processed_tokens.append(lemmatized)
                
        return processed_tokens

    def build_index(self, documents):
        """
        Builds the TF-IDF matrix for a list of documents.
        documents: List of dicts, e.g., [{"_id": "...", "searchable_text": "...", ...}]
        """
        self.document_data = documents
        self.vocabulary = []
        self.idf = {}
        self.document_vectors = []
        
        if not documents:
            return
            
        # First pass: calculate term frequencies and document frequencies
        doc_frequencies = {}
        doc_term_freqs = [] # list of dicts: [{term: count, ...}, ...]
        
        for doc in documents:
            tokens = self.preprocess(doc.get("searchable_text", ""))
            term_freq = {}
            for token in tokens:
                term_freq[token] = term_freq.get(token, 0) + 1
            
            doc_term_freqs.append(term_freq)
            
            # Count unique terms in this document for document frequency
            for unique_token in set(tokens):
                doc_frequencies[unique_token] = doc_frequencies.get(unique_token, 0) + 1
                
        # Build vocabulary
        self.vocabulary = list(doc_frequencies.keys())
        N = len(documents)
        
        # Calculate IDF
        for term, df in doc_frequencies.items():
            self.idf[term] = np.log10(N / (df)) if df > 0 else 0
            
        # Calculate TF-IDF vectors
        for tf in doc_term_freqs:
            vector = np.zeros(len(self.vocabulary))
            for term, count in tf.items():
                if term in self.vocabulary:
                    idx = self.vocabulary.index(term)
                    # using raw count for TF, or log(1+count)
                    term_tfidf = count * self.idf[term]
                    vector[idx] = term_tfidf
            self.document_vectors.append(vector)

    def search(self, query, k=10):
        """
        Searches the indexed documents using cosine similarity.
        Returns top k documents.
        """
        if not self.document_vectors or not self.vocabulary:
            return []
            
        query_tokens = self.preprocess(query)
        if not query_tokens:
            return []
            
        # Build query vector
        query_vector = np.zeros(len(self.vocabulary))
        query_tf = {}
        for token in query_tokens:
            query_tf[token] = query_tf.get(token, 0) + 1
            
        for term, count in query_tf.items():
            if term in self.vocabulary:
                idx = self.vocabulary.index(term)
                query_vector[idx] = count * self.idf[term]
                
        # Calculate cosine similarities
        query_norm = np.linalg.norm(query_vector)
        if query_norm == 0:
            return []
            
        results = []
        for i, doc_vector in enumerate(self.document_vectors):
            doc_norm = np.linalg.norm(doc_vector)
            if doc_norm == 0:
                similarity = 0
            else:
                similarity = np.dot(query_vector, doc_vector) / (query_norm * doc_norm)
                
            if similarity > 0:
                doc_copy = self.document_data[i].copy()
                doc_copy["cosine_similarity"] = float(similarity)
                # Remove ObjectIds for JSON serialization
                if "_id" in doc_copy:
                    doc_copy["_id"] = str(doc_copy["_id"])
                results.append(doc_copy)
                
        # Sort by similarity descending
        results.sort(key=lambda x: x["cosine_similarity"], reverse=True)
        
        return results # Returns all, pagination handles top k
