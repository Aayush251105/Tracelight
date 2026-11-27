from setuptools import setup, find_packages

setup(
    name="books_recommender",
    version="0.0.1",
    author="Data Science Team",
    author_email="author@example.com",
    packages=find_packages(),
    install_requires=[
        "streamlit",
        "pandas",
        "numpy",
        "scipy",
        "scikit-learn",
        "pyyaml",
        "requests"
    ]
)
