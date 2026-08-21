# 🌍 Global Crop Intelligence — Final

A portfolio-grade global agriculture intelligence dashboard built around real FAOSTAT-derived data.

## 16 requested modules

1. Real interactive country map
2. State/province/district drill-down
3. Country vs country comparison
4. Growth & CAGR
5. Yield efficiency analysis
6. Trade dependency
7. Supply-demand balance
8. Production concentration / HHI
9. Volatility analysis
10. Forecasting
11. Climate-risk layer
12. Agricultural price layer
13. Automatic insight cards
14. Search any country/crop
15. Download filtered data
16. Data-quality/provenance panel

## Integrity-first design

The application never invents observations to make a visualization look complete.

- Production uses the supplied production dataset.
- Supply/inventory uses the supplied Food Balance slice and is explicitly labelled.
- Trade uses the supplied processed trade slice.
- Subnational views only use genuine subnational observations when connected.
- Climate and price modules do not create synthetic values.
- Forecasts are labelled analytical baselines.
- Risk indicators are analytical indicators, not official FAO ratings.

## Run

```bash
pip install -r requirements.txt
streamlit run app.py
```

## Render

Build:
```bash
pip install -r requirements.txt
```

Start:
```bash
streamlit run app.py --server.port $PORT --server.address 0.0.0.0
```

## Data source

FAOSTAT — https://www.fao.org/faostat/
