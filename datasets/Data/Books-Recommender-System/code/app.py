import os
import streamlit as st
import pickle
from src.pipeline.prediction_pipeline import RecommendationEngine
from src.pipeline.training_pipeline import TrainingPipeline

# Streamlit Page Setup
st.set_page_config(
    page_title="Books Recommender System",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for Modern Dark Glassmorphism Styling
st.markdown("""
    <style>
    .main {
        background-color: #0e1117;
    }
    .stApp {
        font-family: 'Inter', sans-serif;
    }
    .header-title {
        font-size: 2.8rem;
        font-weight: 800;
        background: linear-gradient(90deg, #FF4B4B, #FF8F8F);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-title {
        font-size: 1.1rem;
        color: #A0AAB8;
        text-align: center;
        margin-bottom: 2rem;
    }
    .book-card {
        background: rgba(255, 255, 255, 0.05);
        border-radius: 12px;
        padding: 12px;
        text-align: center;
        box-shadow: 0 4px 15px rgba(0,0,0,0.3);
        transition: transform 0.3s ease;
    }
    .book-card:hover {
        transform: translateY(-5px);
    }
    .book-title-text {
        font-size: 0.95rem;
        font-weight: 600;
        color: #FFFFFF;
        margin-top: 10px;
        height: 48px;
        overflow: hidden;
        text-overflow: ellipsis;
        display: -webkit-box;
        -webkit-line-clamp: 2;
        -webkit-box-orient: vertical;
    }
    </style>
""", unsafe_allow_html=True)

# App Title Header
st.markdown("<h1 class='header-title'>Books Recommender System 📚</h1>", unsafe_allow_html=True)
st.markdown("<p class='sub-title'>Discover your next favorite book using Collaborative Filtering ML Engine</p>", unsafe_allow_html=True)

# Helper function to load book names list
def get_book_names():
    paths = [
        "templates/book_names.pkl",
        "artifacts/serialized_objects/book_names.pkl"
    ]
    for p in paths:
        if os.path.exists(p):
            with open(p, "rb") as f:
                return pickle.load(f)
    
    # If model is not yet trained, run training pipeline automatically
    with st.spinner("Initializing ML pipeline and generating dataset artifacts..."):
        pipeline = TrainingPipeline()
        pipeline.run_pipeline()
    
    if os.path.exists("templates/book_names.pkl"):
        with open("templates/book_names.pkl", "rb") as f:
            return pickle.load(f)
    return []

# Sidebar Controls
st.sidebar.header("⚙️ Pipeline Management")
st.sidebar.markdown("Re-train the ML Pipeline on demand to ingest updated rating data.")

if st.sidebar.button("🚀 Re-Train ML Pipeline"):
    with st.spinner("Executing end-to-end ML training pipeline..."):
        try:
            pipeline = TrainingPipeline()
            pipeline.run_pipeline()
            st.sidebar.success("Pipeline executed successfully!")
            st.rerun()
        except Exception as e:
            st.sidebar.error(f"Pipeline error: {str(e)}")

# Main Interface
book_names = get_book_names()

if not book_names:
    st.warning("No books available. Please click 'Re-Train ML Pipeline' in the sidebar.")
else:
    col_search, col_btn = st.columns([3, 1])

    with col_search:
        selected_book = st.selectbox(
            "Type or select a book title from the dropdown:",
            book_names,
            index=0
        )

    with col_btn:
        st.write("") # Spacing alignment
        st.write("")
        show_recommendation = st.button("✨ Show Recommendation", use_container_width=True)

    if show_recommendation:
        with st.spinner("Computing K-Nearest Neighbors similarity..."):
            try:
                engine = RecommendationEngine()
                names, posters = engine.recommend(selected_book)

                if names and len(names) > 0:
                    st.markdown("### 🎯 Recommended Books For You:")
                    cols = st.columns(5)
                    for idx, col in enumerate(cols):
                        if idx < len(names):
                            with col:
                                st.image(posters[idx], use_container_width=True)
                                st.markdown(f"<div class='book-title-text'>{names[idx]}</div>", unsafe_allow_html=True)
                else:
                    st.error("No recommendations found for the selected title.")
            except Exception as err:
                st.error(f"Recommendation Error: {str(err)}")

# Footer
st.markdown("---")
st.markdown("<p style='text-align: center; color: #6C757D; font-size: 0.85rem;'>End-to-End Books Recommender System • Powered by Scikit-Learn & Streamlit</p>", unsafe_allow_html=True)
