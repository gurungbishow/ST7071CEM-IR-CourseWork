# ST7071CEM_IR_CourseWork

An **Information Retrieval (IR) Coursework** project built for the ST7071CEM module. The platform implements two core IR tasks through a unified React frontend with Flask backends:

1. **Vertical Search Engine** — A domain-specific search engine for academic research publications.
2. **Document Clustering** — Automatic categorisation of documents using K-Means clustering.

---

## Features

### Task 1 — Vertical Search Engine
- **Web Crawler** — Crawls Coventry University's PurePortal for research publications and researcher profiles.
- **TF-IDF Indexing** — Builds a Vector Space Model (VSM) with term frequency–inverse document frequency weighting.
- **Cosine Similarity Ranking** — Ranks search results by cosine similarity between the query and document vectors.
- **NLP Preprocessing** — Tokenisation, stopword removal, and lemmatisation using NLTK.
- **Auto-Suggest** — Real-time query suggestions from the indexed vocabulary.
- **Scheduled Crawling** — APScheduler-based recurring crawler runs (configurable interval).

### Task 2 — Document Clustering
- **K-Means Clustering** — Groups documents into clusters using scikit-learn.
- **TF-IDF + SVD** — Feature extraction with TF-IDF vectorisation and dimensionality reduction via Truncated SVD.
- **Document Classification** — Classifies new text into the nearest cluster.
- **PCA Visualisation** — 2D scatter plot of document clusters via PCA.
- **Prediction History** — Stores and displays classification history.

### Frontend
- **Unified Dashboard** — Single React application with sidebar navigation between Search Engine and Document Classifier.
- **Paginated Results** — Search results with pagination and cosine similarity scores.
- **Interactive Charts** — Cluster visualisation using Recharts.

---

## Tech Stack

| Layer       | Technology                                                  |
|-------------|-------------------------------------------------------------|
| Frontend    | React 19, Vite, Axios, Lucide React, Recharts              |
| Backend     | Python 3, Flask, Flask-CORS                                 |
| Database    | MongoDB Atlas (PyMongo)                                     |
| NLP         | NLTK (tokenisation, stopwords, lemmatisation)               |
| ML          | scikit-learn (KMeans, TF-IDF, SVD, PCA)                     |
| Crawler     | Requests, BeautifulSoup4                                    |
| Scheduler   | APScheduler                                                 |
| Data        | NumPy, SciPy, Pandas, Matplotlib                            |

---

## Project Structure

```
IR-Coursework/
├── frontend/                          # React + Vite frontend
│   ├── src/
│   │   ├── App.jsx                    # Main app with sidebar navigation
│   │   ├── components/
│   │   │   ├── SearchEngine.jsx       # Task 1 UI
│   │   │   └── DocumentClassifier.jsx # Task 2 UI
│   │   ├── index.css                  # Global styles
│   │   └── main.jsx                   # Entry point
│   └── package.json
│
├── task1_vertical_search_engine/
│   └── backend/
│       ├── app.py                     # Flask API (port 5000)
│       ├── crawler/
│       │   ├── spider.py              # PurePortal web crawler
│       │   └── seeder.py              # Database seeder
│       ├── database/
│       │   └── mongo.py               # MongoDB connection & queries
│       ├── ranking/
│       │   └── vsm.py                 # Vector Space Model (TF-IDF + cosine)
│       └── scheduler/
│           └── jobs.py                # APScheduler crawl jobs
│
├── task2_document_clustering/
│   └── backend/
│       ├── app.py                     # Flask API (port 5001)
│       ├── clustering/
│       │   ├── kmeans.py              # K-Means clustering pipeline
│       │   └── visualization.py       # PCA visualisation
│       ├── database/
│       │   └── mongo.py               # MongoDB connection & queries
│       └── dataset/
│           └── scraper.py             # Dataset collection script
│
├── .env.example                       # Environment variable template
├── requirements.txt                   # Python dependencies
└── README.md
```

---

## Prerequisites

- **Python 3.10+**
- **Node.js 18+**
- **MongoDB Atlas** account (or local MongoDB instance)

---

## Setup & Installation

### 1. Clone the Repository

```bash
git clone https://github.com/gurungbishow/ST7071CEM_IR_CourseWork.git
cd ST7071CEM_IR_CourseWork
```

### 2. Configure Environment Variables

Copy the example environment file and fill in your MongoDB credentials:

```bash
cp .env.example .env
```

Edit `.env`:

```env
MONGODB_URI=mongodb+srv://<username>:<password>@<cluster>.mongodb.net/
DATABASE_NAME_TASK1=ir_coursework_task1
DATABASE_NAME_TASK2=ir_coursework_task2
CRAWL_INTERVAL_MONTHS=3
API_BASE_URL=http://localhost:5000
```

### 3. Install Python Dependencies

```bash
python -m venv venv
venv\Scripts\activate        # Windows
# source venv/bin/activate   # macOS/Linux
pip install -r requirements.txt
```

### 4. Install Frontend Dependencies

```bash
cd frontend
npm install
cd ..
```

---

## Running the Application

### Option 1: 1-Click Startup Script (Recommended)

Run the included batch script to launch all three services (Task 1 Backend, Task 2 Backend, and Frontend) simultaneously in separate terminal windows:

- **Windows File Explorer**: Double-click `start_all.bat` in the root folder.
- **Terminal / PowerShell**:
  ```powershell
  .\start_all.bat
  ```

---

### Option 2: VS Code / Cursor Task Runner

1. Open the project in VS Code / Cursor.
2. Press `Ctrl + Shift + B` (or open Command Palette `Ctrl + Shift + P` and select **Tasks: Run Build Task**).
3. Select **Start All Services**.

---

### Option 3: Manual Terminal Execution

#### 1. Start Task 1 Backend (Search Engine)

```bash
cd task1_vertical_search_engine/backend
..\..\venv\Scripts\activate        # Windows
python app.py
```

The API will be available at `http://localhost:5002` (configurable via `PORT` / `TASK1_PORT`).

#### 2. Start Task 2 Backend (Document Clustering)

```bash
cd task2_document_clustering/backend
..\..\venv\Scripts\activate        # Windows
python app.py
```

The API will be available at `http://localhost:5003` (configurable via `PORT` / `TASK2_PORT`).

#### 3. Start the Frontend

```bash
cd frontend
npm run dev
```

Open `http://localhost:5173` in your browser.

---

## API Endpoints

### Task 1 — Search Engine (Port 5000)

| Method | Endpoint             | Description                    |
|--------|----------------------|--------------------------------|
| GET    | `/api/search?q=`     | Search publications            |
| GET    | `/api/publications`  | List all publications          |
| GET    | `/api/stats`         | Get index/crawl statistics     |
| GET    | `/api/suggest?q=`    | Auto-complete suggestions      |
| POST   | `/api/crawler/run`   | Trigger a manual crawl         |

### Task 2 — Document Clustering (Port 5001)

| Method | Endpoint                               | Description                    |
|--------|----------------------------------------|--------------------------------|
| POST   | `/api/classify`                        | Classify a document            |
| GET    | `/api/classification-history`          | Get prediction history         |
| DELETE | `/api/classification-history/<id>`     | Delete a prediction            |
| DELETE | `/api/classification-history`          | Clear all history              |
| GET    | `/api/model_info`                      | Get model metadata             |
| GET    | `/api/pca`                             | Get PCA visualisation data     |

---

## Author

**Bishow Gurung**

---

## License

This project is submitted as academic coursework for the **ST7071CEM Information Retrieval** module.
