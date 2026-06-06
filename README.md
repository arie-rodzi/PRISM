# PRISM Streamlit App

**PRISM** = Provincial Ranking and Intelligent Socio-economic Monitoring System.

A premium no-sidebar Streamlit decision support system for Indonesian provincial regional development analysis using MEREC, Entropy, CRITIC, CROW and AURA.

## Run locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Main modules

1. Upload Excel dataset
2. Auto-detect province and criteria columns
3. Select benefit/cost criteria
4. Compute MEREC, Entropy and CRITIC weights
5. Aggregate weights using CROW
6. Rank provinces using AURA
7. Generate spatial map, charts and provincial comparison
8. Generate intervention recommendations
9. Download analytical results

## Notes

- A sample Indonesian provincial dataset is included in `data/sample_indonesia_master.xlsx`.
- The app has no Streamlit sidebar. Navigation is handled using top horizontal buttons.
