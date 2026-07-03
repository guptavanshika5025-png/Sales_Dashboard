# 📊 Sales Dashboard (Streamlit + Plotly + TextBlob)

An interactive sales analytics dashboard featuring:
- KPI cards (total sales, orders, units, avg order value, sentiment score)
- Sales trend, category, region, and top-product charts (Plotly)
- Customer review **sentiment analysis** using **TextBlob**
- A live text box to test sentiment on your own custom review
- Filterable sidebar (date range, region, category, sentiment)
- Downloadable filtered data as CSV

---

## 📁 Project Structure

```
sales_dashboard/
│
├── app.py                 # Main Streamlit application
├── requirements.txt       # Python dependencies
├── data/
│   └── sales_data.csv     # Sample sales + review dataset (500 rows)
└── README.md               # This file
```

---

## 🚀 Setup & Run Instructions (VS Code)

### 1. Unzip / open the project
Unzip the downloaded folder and open it in VS Code:
```
File → Open Folder... → select "sales_dashboard"
```

### 2. Open a terminal in VS Code
`Terminal → New Terminal` (or `` Ctrl+` ``)

### 3. Create a virtual environment (recommended)
```bash
python -m venv venv
```

Activate it:
- **Windows (PowerShell):**
  ```bash
  venv\Scripts\activate
  ```
- **macOS / Linux:**
  ```bash
  source venv/bin/activate
  ```

### 4. Install dependencies
```bash
pip install -r requirements.txt
```

### 5. Download TextBlob's NLTK corpora (one-time step)
TextBlob needs some NLTK data for sentiment analysis:
```bash
python -m textblob.download_corpora
```

### 6. Run the app
```bash
streamlit run app.py
```

### 7. View in browser
Streamlit will automatically open your default browser, or you can manually go to:
```
http://localhost:8501
```

---

## 🛠 Customizing

- **Use your own data:** Replace `data/sales_data.csv` with your own file that has these columns:
  `OrderID, Date, Region, Category, Product, Units, UnitPrice, Sales, Customer, Review`
  (Adjust column names inside `app.py` if yours differ.)
- **Change the port:**
  ```bash
  streamlit run app.py --server.port 8502
  ```
- **Regenerate sample data:** A data-generation script pattern is included in comments; you can also just edit `data/sales_data.csv` directly in Excel/VS Code.

---

## 📦 Tech Stack
| Tool | Purpose |
|------|---------|
| **Streamlit** | Web app framework / UI |
| **Plotly Express** | Interactive charts |
| **Pandas** | Data manipulation |
| **TextBlob** | Sentiment analysis (polarity & subjectivity) |

---

## ❓ Troubleshooting

- **`ModuleNotFoundError`** → Make sure your virtual environment is activated, then re-run `pip install -r requirements.txt`.
- **TextBlob errors about missing corpora** → Run `python -m textblob.download_corpora` again.
- **Port already in use** → Run with a different port: `streamlit run app.py --server.port 8502`.
- **Blank/white page in browser** → Manually navigate to `http://localhost:8501`.
