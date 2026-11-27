# End-to-End Books Recommender System 📚

An end-to-end Machine Learning web application that recommends books using Collaborative Filtering with K-Nearest Neighbors (KNN). Built with Python, Streamlit, Scikit-Learn, and Docker.

![System Architecture](https://raw.githubusercontent.com/murmu21/Books-Recommender-System-/main/architecture.png)

## 🌟 Key Features
- **Automated ML Pipeline**: Modular stages for Data Ingestion, Data Validation & Cleaning, Data Transformation, and Model Training.
- **Collaborative Filtering**: Powered by KNN brute-force distance matrix computation.
- **Rich Streamlit UI**: Interactive dropdown search, "Show Recommendation" display with book cover posters, and dynamic pipeline re-training button.
- **Production Ready**: Fully dockerized with logging, custom exception handling, and YAML-driven configuration.

## 🏗️ Project Architecture
```
├── config/
│   └── config.yaml             # System & Pipeline configurations
├── src/
│   ├── components/             # Data Ingestion, Validation, Transformation, Model Trainer
│   ├── config/                 # Configuration manager
│   ├── entity/                 # Namedtuple config entities
│   ├── exception/              # Custom exception handler
│   ├── logger/                 # Logging framework
│   ├── pipeline/               # Stage scripts, training & prediction pipelines
│   └── utils/                  # Common utility functions (YAML, Pickling)
├── templates/                  # UI template assets
├── app.py                      # Streamlit application entry point
├── Dockerfile                  # Container definition
├── requirements.txt            # Python dependencies
└── setup.py                    # Local package setup
```

## 🚀 How to Run Locally

### 1. Clone the repository
```bash
git clone https://github.com/murmu21/Books-Recommender-System-.git
cd Books-Recommender-System-
```

### 2. Create Virtual Environment & Install Dependencies
```bash
python -m venv venv
# On Windows:
venv\Scripts\activate
# On Linux/macOS:
source venv/bin/activate

pip install -r requirements.txt
```

### 3. Run Training Pipeline (Optional)
```bash
python -m src.pipeline.training_pipeline
```

### 4. Launch Web Application
```bash
streamlit run app.py
```

## 🐳 Docker Deployment
```bash
docker build -t books-recommender .
docker run -p 8501:8501 books-recommender
```
Access the application at `http://localhost:8501`.

## 📜 SRS Specification
See full technical details in the [`SRS.md`](SRS.md) document.
