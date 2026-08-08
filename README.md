\# News-Lens: Multi-Modal News Aggregation \& Bias Detection Engine



News-Lens is a real-time, asynchronous news aggregator and analytical platform designed to combat information overload and media bias. The system ingests global news via headless browser automation, quantifies political balance using Transformer-based models, groups related stories into global narratives using dense sentence embeddings, and generates abstractive summaries.



\## Key Architectural Components



\* \*\*Asynchronous Ingestion Pipeline:\*\* Decouples user requests from heavy scraping tasks using a FastAPI gateway, Celery, and a Redis message broker.

\* \*\*Headless Browser Automation:\*\* Uses Selenium in headless mode alongside BeautifulSoup4 to bypass dynamic JavaScript rendering and strip non-journalistic noise (ads, navigation bars, footers).

\* \*\*Quantifiable Objectivity (Neutrality Index):\*\* Employs a BART-MNLI zero-shot classifier to perform multi-hypothesis testing (\*Left-wing\*, \*Neutral\*, \*Right-wing\*), mapping confidence distributions to a normalized Neutrality Index ($N\_i$) that triggers visual alerts for partisan framing.

\* \*\*Semantic Narrative Clustering:\*\* Projects articles into a 384-dimensional vector space using Sentence-BERT (`all-MiniLM-L6-v2`) and applies Cosine Similarity thresholding (>0.85) with agglomerative linkage to group multi-source reports of the same event.

\* \*\*Neural Abstractive Summarization:\*\* Integrates an Encoder-Decoder architecture (`BART-Large-CNN`) with Beam Search decoding to produce concise, human-like summaries.

\* \*\*Multi-Modal OCR Support:\*\* Extracts text from physical news clippings or images using EasyOCR for deep cross-media analysis.



\## Technology Stack



\* \*\*Backend \& AI Engine:\*\* Python, FastAPI, Celery, Redis, PyTorch, Transformers, Sentence-Transformers, Selenium, BeautifulSoup4, EasyOCR

\* \*\*Frontend:\*\* React.js, Tailwind CSS

\* \*\*Persistence Layer:\*\* Structured JSON Vector Caching (`cluster\_cache.json`)



\---



\## Project Directory Structure



```text

news-lens-pro/

│

├── api/                       # Backend \& AI Engine

│   ├── main.py                # FastAPI Gateway entry point

│   ├── worker.py              # Celery task manager

│   ├── webscraper.py          # Selenium + BeautifulSoup4 scraper

│   ├── bias\_detector.py       # BART-MNLI logic \& Neutrality mapping

│   ├── clusterer.py           # SBERT vectorization \& similarity engine

│   ├── summarizer.py          # BART-Large-CNN abstractive summarization

│   └── classifier.py          # Zero-shot multi-class categorization

│

├── dashboard/                 # React Frontend Dashboard

│   ├── public/

│   ├── src/                   # Components (Bias Slider, News Cards, Clusters)

│   ├── package.json

│   └── vite.config.js

│

├── .gitignore                 # Excluded binaries, models, and node\_modules

└── README.md                  # Project Documentation

