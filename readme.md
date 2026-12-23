# Divar Car Scraper & Market Analyzer 🚗📊

A robust, modular Python-based scraper designed to extract car listings from Divar (Iran's largest classifieds platform), clean the messy data, and generate automated market analysis reports.

## 💡 The Challenge & My Solution
Scraping Divar can be tricky due to dynamic content and unstructured Persian text (e.g., extracting "model", "year", and "mileage" from free-text descriptions). 
To solve this, I implemented a **Hybrid Extraction Pipeline**:
1. **Regex first:** For standard listings, fast Regex patterns extract the data.
2. **AI fallback:** For messy/unpredictable text, the script falls back to an LLM (via API) using **Pydantic** for strict JSON schema validation, ensuring 100% clean data into the database.

## 🛠 Tech Stack
- **Language:** Python 3.10+
- **Database:** PostgreSQL (using SQLAlchemy for ORM and connection pooling)
- **Data Processing:** Pandas, Pydantic (for data validation)
- **Automation:** Schedule / Cron
- **AI Integration:** OpenAI SDK (compatible with custom base URLs like AvalAI)

## ⚙️ Architecture
- `db.py`: Handles PostgreSQL connection and schema initialization.
- `scraper.py`: The core engine fetching data, applying Regex/AI extraction, and handling bulk inserts (Upsert logic to prevent duplicates).
- `report.py`: Queries the database using advanced SQL (Window functions), calculates price changes, and exports styled multi-sheet Excel reports.
- `config.py`: Manages environment variables and API keys securely.

## 🚀 How to Run
1. Clone the repository.
2. Install requirements: `pip install -r requirements.txt`
3. Set up your `.env` file (Database credentials, API keys).
4. Run the scraper: `python script.py`
5. Generate reports: `python pandas.ipynb`
6. simple rport: `python web.py`

## 📝 Notes
- The scraper includes a rate-limiting mechanism to respect Divar's servers and avoid IP bans.
- The database schema is fully normalized to track price history over time.
