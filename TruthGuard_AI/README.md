# TruthGuard AI — Fake News Detection

A local Streamlit project with a Hugging Face transformer classifier, article URL extraction, transparent heuristic indicators, optional Google Fact Check Tools API lookup, and local history.

## Requirements
- Python 3.10–3.12 recommended
- Internet connection for first-time package/model download
- 4 GB+ RAM recommended; model loading may be slow on CPU

## Run on macOS
1. Extract the ZIP.
2. Open the `TruthGuard_AI` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Run:

```bash
chmod +x run_mac.command
./run_mac.command
```

Or run manually:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

## Run on Windows
Double-click `run_windows.bat`, or run the equivalent commands in PowerShell.

## AI model
Uses `MYC007/Real-and-Fake-News-Detection` from Hugging Face. The model is downloaded automatically on first run and cached locally. Check its model card and license before redistribution or commercial use:
https://huggingface.co/MYC007/Real-and-Fake-News-Detection

## Optional fact-check search
1. Create a Google Cloud project.
2. Enable **Fact Check Tools API** and create an API key.
3. Copy `.env.example` to `.env` and set `GOOGLE_FACT_CHECK_API_KEY`.
4. Install `python-dotenv` and add `from dotenv import load_dotenv; load_dotenv()` at the top of `app.py` if you want automatic `.env` loading, or set the environment variable in the terminal before starting Streamlit.

Without an API key, the core classifier and other features still run.

## Important limitations
This is a screening aid, not a truth oracle. The model classifies writing patterns based on its training distribution; it does not verify each claim against primary evidence. Training data can be biased by topic, geography, time period, and publisher style. Confidence is not a probability that the article is true. For important claims, compare original documents, official statements, reputable independent reporting, and fact-check organisations.

## Project structure
```
TruthGuard_AI/
├── app.py
├── core/
│   ├── detector.py
│   ├── extractor.py
│   ├── factcheck.py
│   └── history.py
├── data/
├── requirements.txt
├── run_mac.command
├── run_windows.bat
└── README.md
```
