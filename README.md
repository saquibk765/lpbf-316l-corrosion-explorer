# LPBF 316L Corrosion Explorer

Interactive app for the term project *How AM process parameters affect corrosion performance of LPBF 316L stainless steel*. It uses literature data only (12 sources, 135 samples).

**Live app:** see the link in the repository's About box.

- Entry point: `code/app/app.py` (Streamlit)
- Saved models: `code/models/saved/final/` (the app only loads them; no training happens in the app)
- Data: `Papers/Extracted Data/Master_Dataset_316L_LPBF_Corrosion.xlsx`, `code/data/processed/model_table.csv`

Run locally:

```
pip install -r requirements.txt
streamlit run code/app/app.py
```

Saquib, KFUPM.
