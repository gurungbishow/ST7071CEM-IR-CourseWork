# Information Retrieval Coursework (ST7071CEM)

A comprehensive Information Retrieval application comprising a **Vertical Search Engine** and a **Document Clustering / Classification System** with a unified React web interface.

---

## 📌 Project Overview

### **Task 1: Vertical Search Engine**
- **Crawler**: Scrapes research outputs and author profiles from the Coventry University PurePortal.
- **Indexing & Ranking**: Implements inverted index construction, TF-IDF calculation, and Cosine Similarity-based Vector Space Model (VSM) ranking.
- **Backend API**: Flask service running on `http://localhost:5002` with automated scheduling (APScheduler) and MongoDB persistence.

### **Task 2: Document Clustering & Classification**
- **Clustering / ML**: Text preprocessing, TF-IDF vectorization, and K-Means clustering for grouping and classifying text documents.
- **Backend API**: Flask service running on `http://localhost:5003` supporting document classification, distance metrics, and prediction history tracking.

### **Frontend**
- Modern Single-Page Application (SPA) built with **React**, **Vite**, **Lucide Icons**, and **Recharts** running on `http://localhost:5173`.

---

## 📁 Repository Structure

```text
IR-Coursework/
├── frontend/                         # React + Vite frontend application
├── task1_vertical_search_engine/     # Task 1: Search engine crawler, VSM, & Flask API
│   └── backend/
│       ├── crawler/                  # PurePortal crawler implementation
│       ├── database/                 # MongoDB database handler
│       ├── ranking/                  # Vector Space Model (VSM) & TF-IDF
│       ├── scheduler/                # Automated crawl scheduler
│       └── app.py                    # Flask API server (Port 5002)
├── task2_document_clustering/        # Task 2: K-Means clustering & Flask API
│   └── backend/
│       ├── clustering/               # Text processing & K-Means model
│       ├── database/                 # MongoDB prediction storage
│       ├── dataset/                  # Document dataset storage
│       └── app.py                    # Flask API server (Port 5003)
├── .env.example                      # Example environment variables
├── requirements.txt                  # Python dependencies
├── start_all.bat                     # Windows batch launcher script
└── README.md                         # Project documentation
```

---

## ⚙️ Prerequisites

- **Python 3.10+**
- **Node.js 18+** & **npm**
- **MongoDB** (Local instance running on default port `27017` or MongoDB Atlas URI)

---

## 🚀 Quick Start

### 1. Configure Environment Variables
Copy `.env.example` to `.env` and set your MongoDB connection:
```bash
cp .env.example .env
```

### 2. Set Up Python Virtual Environment
```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate      # On Windows
# source venv/bin/activate # On Linux/macOS

# Install dependencies
pip install -r requirements.txt
```

### 3. Set Up Frontend
```bash
cd frontend
npm install
cd ..
```

### 4. Run All Services

#### Option A: Windows One-Click Launcher
Double-click `start_all.bat` or run:
```cmd
start_all.bat
```

#### Option B: Manual Startup

1. **Task 1 Backend (Port 5002)**:
   ```bash
   cd task1_vertical_search_engine/backend
   python app.py
   ```

2. **Task 2 Backend (Port 5003)**:
   ```bash
   cd task2_document_clustering/backend
   python app.py
   ```

3. **Frontend (Port 5173)**:
   ```bash
   cd frontend
   npm run dev
   ```

---

## 🌐 Service Endpoints

| Service | URL | Description |
| :--- | :--- | :--- |
| **Frontend Web App** | `http://localhost:5173` | Unified search and clustering UI |
| **Task 1 API** | `http://localhost:5002` | Search engine & crawling endpoints |
| **Task 2 API** | `http://localhost:5003` | Document clustering & classification endpoints |
