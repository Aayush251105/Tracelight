# Software Requirements Specification (SRS)
## End-to-End Books Recommender System

**Document Version:** 1.0.0  
**Date:** August 7, 2026  
**Status:** Approved / Draft  
**Target Environment:** Python 3.7+ / Streamlit / Docker / AWS / Azure  

---

## 1. Introduction

### 1.1 Purpose
This Software Requirements Specification (SRS) document provides a comprehensive overview of the requirements, architecture, data flow, functional features, and non-functional characteristics of the **End-to-End Books Recommender System**. 

The system leverages Machine Learning (Collaborative Filtering using K-Nearest Neighbors) to deliver personalized book recommendations to users based on historical rating patterns, complete with automated pipeline execution, image/poster fetching, and cloud-ready containerized deployment.

### 1.2 Scope
The Books Recommender System encompasses:
1. **Automated ML Pipeline**: Modular stages covering Data Ingestion, Data Validation & Cleaning, Data Transformation, and Model Training.
2. **Recommendation Engine**: Real-time inference engine based on $k$-Nearest Neighbors ($k=6$) to compute top-5 similarity scores and retrieve corresponding book cover posters.
3. **Web Application**: Streamlit-based interactive web frontend (`app.py`) allowing users to trigger model training, search/select books, and view recommendation results in a 5-column visual layout.
4. **Containerization & Deployment**: Dockerized runtime setup built on `python:3.7-slim-buster`, exposing port `8501` for deployment to cloud environments (AWS / Azure).

### 1.3 Definitions, Acronyms, and Abbreviations
| Term / Acronym | Definition |
| :--- | :--- |
| **SRS** | Software Requirements Specification |
| **KNN** | $k$-Nearest Neighbors Machine Learning Algorithm |
| **CSR Matrix** | Compressed Sparse Row Matrix (Scipy sparse matrix structure) |
| **Pickle (.pkl)** | Python object serialization format |
| **UI** | User Interface (Streamlit Web App) |
| **EDA** | Exploratory Data Analysis |
| **YAML** | Yet Another Markup Language (Used for system configurations) |

### 1.4 References
- **IEEE Std 830-1998**: IEEE Recommended Practice for Software Requirements Specifications.
- **Book-Crossing Dataset**: Public dataset comprising books, users, and ratings data (`BX-Books.csv`, `BX-Book-Ratings.csv`).

---

## 2. Overall Description

### 2.1 Product Perspective & System Architecture
The system operates as a self-contained, modular ML application. Below is the high-level architecture overview illustrating the separation between configuration, ML training pipeline, storage/artifacts, recommendation engine, and presentation layer.

```mermaid
flowchart TD
    subgraph UI_Layer ["User Interface Layer (Streamlit app.py)"]
        UI_Selector["Book Selector Dropdown"]
        UI_Train["Train Button"]
        UI_RecBtn["Show Recommendation Button"]
        UI_Display["5-Column Book Display with Posters"]
    end

    subgraph Config_Layer ["Configuration & Infrastructure Layer"]
        YAML["config.yaml"]
        AppConfig["AppConfiguration (configuration.py)"]
        Entities["Config Entities (namedtuples)"]
        Logger["Logger Module"]
        ExceptionH["Exception Handler Module"]
        Utils["Utils (YAML Reader)"]
    end

    subgraph Pipeline ["ML Training Pipeline"]
        Stage0["Stage 0: Data Ingestion\n(Download & Extract ZIP)"]
        Stage1["Stage 1: Data Validation\n(Filter: User > 200, Book >= 50 ratings)"]
        Stage2["Stage 2: Data Transformation\n(Pivot Table: title x user_id)"]
        Stage3["Stage 3: Model Trainer\n(KNN Brute Algorithm)"]
        Stage0 --> Stage1 --> Stage2 --> Stage3
    end

    subgraph Storage ["Artifacts & Storage Layer"]
        DatasetStore[("artifacts/dataset/\n- raw_data\n- ingested_data\n- clean_data")]
        SerializedObjects[("artifacts/serialized_objects/\n- final_rating.pkl\n- book_pivot.pkl\n- book_names.pkl")]
        TrainedModel[("artifacts/trained_model/\n- model.pkl")]
        Templates[("templates/\n- book_names.pkl for UI")]
    end

    subgraph Engine ["Recommendation Engine"]
        Loader["Load model.pkl, book_pivot.pkl, final_rating.pkl"]
        KNN_Predict["KNN Prediction (k=6 neighbors)"]
        FetchPosters["Fetch Book Cover Posters"]
        Top5["Return Top 5 Recommendations"]
        Loader --> KNN_Predict --> FetchPosters --> Top5
    end

    subgraph Deployment ["Deployment Layer"]
        Docker["Docker Container (Python 3.7-slim-buster, Port 8501)"]
    end

    Config_Layer --> Pipeline
    Pipeline --> Storage
    Storage --> Engine
    Engine --> UI_Display
    UI_RecBtn --> Engine
    UI_Train --> Pipeline
    Docker --> UI_Layer
```

### 2.2 Product Functions Summary
1. **Config & Infrastructure**: Reads configuration parameters (`config.yaml`), generates strongly typed namedtuple entities, logs execution status, and captures custom runtime exceptions.
2. **Data Ingestion**: Downloads data archives from GitHub storage, extracts CSV datasets, and saves raw/ingested data.
3. **Data Validation & Filtering**: Applies thresholds to ensure statistical significance:
   - Filters out inactive users ($ratings < 200$).
   - Filters out infrequently rated books ($ratings < 50$).
   - Saves clean merged dataset and serializes `final_rating.pkl`.
4. **Data Transformation**: Constructs a sparse matrix pivot table (`title` $\times$ `user_id`), handles missing values ($NaN \rightarrow 0$), and serializes `book_pivot.pkl` & `book_names.pkl`.
5. **Model Training**: Transforms pivot table into a `csr_matrix` format, trains a `NearestNeighbors` model (brute-force algorithm, cosine distance metric), and serializes `model.pkl`.
6. **Recommendation & Poster Generation**: Computes $k$-nearest neighbors for any selected book title, queries image URLs from the dataset, and formats top 5 recommendations.
7. **Streamlit UI**: Offers dropdown selection, button controls, and a multi-column visual showcase.

### 2.3 User Classes and Characteristics
- **End-User / Reader**: Non-technical user seeking book recommendations via the web UI dropdown.
- **Data Scientist / Developer**: Technical user responsible for re-training pipelines, updating threshold parameters in `config.yaml`, and maintaining infrastructure code.

### 2.4 Operating Environment
- **Operating System**: Linux (Debian/Ubuntu in Docker) / Windows / macOS.
- **Python Version**: Python 3.7+.
- **Web Server**: Streamlit Server (Port `8501`).
- **Containerization Engine**: Docker (Base Image: `python:3.7-slim-buster`).
- **Cloud Infrastructure**: Cloud deployment ready (AWS EC2 / Elastic Beanstalk / ECS or Azure App Service).

---

## 3. System Features & Functional Requirements

### 3.1 Feature 1: Configuration & Infrastructure Component
#### Description
Provides a central configuration management system using YAML files and Python namedtuples to guarantee type safety and immutability across pipeline stages.

#### Functional Requirements
- **FR-1.1**: The system shall read pipeline settings from `config.yaml` using a YAML reader utility in `src/utils/common.py`.
- **FR-1.2**: The `AppConfiguration` class (`configuration.py`) shall instantiate immutable `ConfigEntity` objects for each stage:
  - `DataIngestionConfig`
  - `DataValidationConfig`
  - `DataTransformationConfig`
  - `ModelTrainerConfig`
  - `ModelRecommendationConfig`
- **FR-1.3**: The Logger module shall record pipeline progress, warnings, and errors to both stdout and standard log files.
- **FR-1.4**: The Exception Handler module shall catch runtime exceptions, capture traceback details, and format structured error reports.

---

### 3.2 Feature 2: Stage 0 - Data Ingestion Component
#### Description
Handles automated retrieval and extraction of raw datasets from remote repositories.

#### Functional Requirements
- **FR-2.1**: The component shall download raw zip archives containing `BX-Books.csv`, `BX-Book-Ratings.csv`, and `BX-Users.csv` from a remote GitHub storage URL specified in configuration.
- **FR-2.2**: The system shall extract zip contents into `artifacts/dataset/raw_data/`.
- **FR-2.3**: Upon successful extraction, raw files shall be verified and moved to `artifacts/dataset/ingested_data/`.

---

### 3.3 Feature 3: Stage 1 - Data Validation Component
#### Description
Validates, cleans, and filters raw rating data to isolate statistically significant reader-book interactions.

#### Functional Requirements
- **FR-3.1**: The system shall load `BX-Books.csv` and `BX-Book-Ratings.csv`.
- **FR-3.2**: **User Filtering Rule**: The component shall compute rating counts per user and discard users with fewer than 200 total ratings ($\text{ratings\_count} < 200$).
- **FR-3.3**: **Book Filtering Rule**: The component shall compute rating counts per book title and discard books with fewer than 50 total ratings ($\text{ratings\_count} < 50$).
- **FR-3.4**: The component shall perform an inner join on filtered users and filtered books to create the final cleaned ratings dataset.
- **FR-3.5**: Output files shall be saved to:
  - `artifacts/dataset/clean_data.csv`
  - `artifacts/serialized_objects/final_rating.pkl`

---

### 3.4 Feature 4: Stage 2 - Data Transformation Component
#### Description
Transforms cleaned tabular data into a 2D interaction matrix required for Collaborative Filtering algorithms.

#### Functional Requirements
- **FR-4.1**: The system shall construct a pivot table where rows represent unique **Book Titles** (`title`) and columns represent unique **User IDs** (`user_id`).
- **FR-4.2**: The system shall replace all $NaN$ entries with $0$ to populate missing user ratings.
- **FR-4.3**: The transformed pivot table and book title list shall be serialized to:
  - `artifacts/serialized_objects/book_pivot.pkl`
  - `artifacts/serialized_objects/book_names.pkl`
  - `templates/book_names.pkl` (for Streamlit UI binding)

---

### 3.5 Feature 5: Stage 3 - Model Trainer Component
#### Description
Trains the $k$-Nearest Neighbors machine learning model on the sparse interaction matrix.

#### Functional Requirements
- **FR-5.1**: The component shall convert `book_pivot` into a Compressed Sparse Row matrix (`scipy.sparse.csr_matrix`).
- **FR-5.2**: The system shall initialize and fit a Scikit-Learn `NearestNeighbors` estimator with parameters:
  - `algorithm = 'brute'`
  - `metric = 'cosine'` (or Euclidean distance as defined in configuration)
- **FR-5.3**: The trained model instance shall be serialized and saved to `artifacts/trained_model/model.pkl`.

---

### 3.6 Feature 6: Recommendation Engine & Image Retrieval
#### Description
Provides inference functionality to search for nearest neighbor books and fetch corresponding cover art posters.

#### Functional Requirements
- **FR-6.1**: The engine shall deserialize `model.pkl`, `book_pivot.pkl`, and `final_rating.pkl`.
- **FR-6.2**: Given a input book title, the engine shall look up its row index in `book_pivot`.
- **FR-6.3**: The engine shall invoke `model.kneighbors(..., n_neighbors=6)` to retrieve the top 6 nearest neighbor indices (where the 1st neighbor is the query book itself).
- **FR-6.4**: For each of the top 5 recommended books, the engine shall query `final_rating.pkl` to extract the corresponding book image cover URL (`Image-URL-L` or `Image-URL-M`).
- **FR-6.5**: The engine shall return a dictionary/tuple list containing recommended titles and image URLs.

---

### 3.7 Feature 7: Web Application Interface (Streamlit)
#### Description
Provides an intuitive single-page web interface for end-users and administrators.

#### Functional Requirements
- **FR-7.1**: **Book Selector Dropdown**: Render a searchable dropdown populated with book titles from `templates/book_names.pkl`.
- **FR-7.2**: **Recommendation Button**: Render a "Show Recommendation" button. Upon clicking:
  - Compute recommendations using the Recommendation Engine.
  - Display recommendations in a responsive **5-Column Layout**.
  - Show the cover poster image above each recommended book title.
- **FR-7.3**: **Train Button**: Render a "Train" trigger button allowing developers/admins to re-execute the ML Training Pipeline on demand.

---

## 4. External Interface Requirements

### 4.1 User Interface (UI)
- Built with **Streamlit** (`app.py`).
- Responsive layout with top control bar (Dropdown, Recommend Button, Train Button) and a main content section rendering a 5-column grid of book cards (Poster + Title).

### 4.2 Hardware Interfaces
- No special hardware required.
- Minimum 2 GB RAM and 1 vCPU for hosting containerized inference server.

### 4.3 Software Interfaces
| Component | Software / Library | Version Requirement |
| :--- | :--- | :--- |
| Programming Language | Python | 3.7 or higher |
| ML Framework | Scikit-Learn | $\ge 0.24.0$ |
| Data Processing | Pandas, NumPy, SciPy | Standard compatibility |
| Web Framework | Streamlit | $\ge 1.0.0$ |
| Storage Format | Pickle (.pkl), CSV, YAML | Standard |
| Container | Docker | Docker Engine 20.10+ |

### 4.4 Communications Interfaces
- Protocol: HTTP / HTTPS.
- Port: `8501` (Default Streamlit port).
- Remote Data Source: HTTPS GET requests to GitHub repository URL for dataset downloading.

---

## 5. Non-Functional Requirements

### 5.1 Performance Requirements
- **Inference Latency**: Real-time recommendation output shall be returned in under **500 ms** after user selection.
- **Image Load Time**: Poster images shall load directly from CDN/image URLs in under **1.5 seconds**.
- **Model Training Execution**: Pipeline training from Stage 0 to Stage 3 shall complete within **3 minutes** on standard cloud VMs.

### 5.2 Reliability & Availability
- **System Uptime**: 99.5% availability when hosted on cloud container services (AWS ECS / Azure App Service).
- **Graceful Error Handling**: If a book poster image URL is broken or missing, a default fallback placeholder image shall be displayed.

### 5.3 Scalability & Maintainability
- **Modular Design**: Pipeline stages are strictly decoupled. Modifying Stage 1 validation rules will not affect Stage 3 model fitting logic.
- **Configuration Driven**: Hyperparameters (e.g., $k=6$, user rating threshold $=200$, book rating threshold $=50$) can be tuned directly via `config.yaml` without changing python source code.

### 5.4 Security Requirements
- Input validation on book search queries to prevent script injection.
- Docker container runs under standard non-privileged port exposure (`8501`).

### 5.5 Deployment & Docker Specification
- Base Docker Image: `python:3.7-slim-buster`
- Container Commands:
  ```dockerfile
  FROM python:3.7-slim-buster
  WORKDIR /app
  COPY . /app
  RUN pip install -r requirements.txt
  EXPOSE 8501
  CMD ["streamlit", "run", "app.py"]
  ```

---

## 6. Data Dictionary & Artifact Serialization

| Artifact Path | Format | Description |
| :--- | :--- | :--- |
| `artifacts/dataset/raw_data/` | CSV Files | Extracted uncompressed raw files (`BX-Books.csv`, `BX-Book-Ratings.csv`) |
| `artifacts/dataset/clean_data.csv` | CSV File | Filtered ratings data after user/book threshold cuts |
| `artifacts/serialized_objects/final_rating.pkl` | DataFrame Pickle | Serialized pandas DataFrame with merged book metadata and ratings |
| `artifacts/serialized_objects/book_pivot.pkl` | DataFrame Pickle | Serialized sparse pivot matrix (`title` $\times$ `user_id`) |
| `artifacts/serialized_objects/book_names.pkl` | List Pickle | Array of unique book titles present in pivot table |
| `artifacts/trained_model/model.pkl` | Scikit-Learn Model | Fitted `NearestNeighbors` model instance |
| `templates/book_names.pkl` | List Pickle | UI copy of book titles used for dropdown rendering |

---

> [!NOTE]
> This SRS document serves as the formal technical specification for the End-to-End Books Recommender System project. All future enhancements and modifications should align with the functional requirements and architectural design outlined herein.
