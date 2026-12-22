# Data sources and their terms

| File | What it is | Source | Terms |
|---|---|---|---|
| `wdi_pa_nus_fcrf.csv` | official exchange rate, yearly average | The World Bank: World Development Indicators: IMF, International Financial Statistics | [CC BY 4.0](https://data.worldbank.org/indicator/PA.NUS.FCRF) |
| `wdi_fp_cpi_totl.csv` | consumer price index | the same | [CC BY 4.0](https://databank.worldbank.org/metadataglossary/world-development-indicators/series/FP.CPI.TOTL) |
| `wdi_fp_cpi_totl_zg.csv` | rise in consumer prices | the same | [CC BY 4.0](https://data.worldbank.org/indicator/FP.CPI.TOTL.ZG) |
| `wdi_fr_inr_dpst.csv` | deposit interest rate | the same | [CC BY 4.0](https://data.worldbank.org/indicator/FR.INR.DPST) |
| `wdi_fr_inr_lend.csv` | lending interest rate | the same | [CC BY 4.0](https://data.worldbank.org/indicator/FR.INR.LEND) |
| `wdi_sp_pop_totl.csv` | population | The World Bank: World Development Indicators: United Nations and national offices | [CC BY 4.0](https://data.worldbank.org/indicator/SP.POP.TOTL) |
| `countries.csv` | country codes and names | the same copy as above | as above |
| `gold_annual_usd.csv` | price of gold, yearly average, from 1960 | The World Bank: [Commodity Markets](https://www.worldbank.org/en/research/commodity-markets) | [World Bank terms of use for datasets](https://data.worldbank.org/summary-terms-of-use) |
| `fed_funds_monthly.csv` | effective federal funds rate | [Board of Governors of the Federal Reserve System](https://fred.stlouisfed.org/series/FEDFUNDS) | work of the United States government |
| `sp500_shiller_monthly.csv` | American shares, dividends, prices, ten-year yields | [Robert J. Shiller](https://shillerdata.com/) | **not included**: no exact licence is stated on the original. `get_shares_data.py` downloads it from a public copy |

The World Bank asks users to follow its [terms of use](https://data.worldbank.org/summary-terms-of-use). It has not endorsed this work.

## Where the copies were read, and what was changed

- World Development Indicators: Gapminder's copy, [open-numbers/ddf--open_numbers--world_development_indicators](https://github.com/open-numbers/ddf--open_numbers--world_development_indicators), as it stood on 18 October 2026. Files were renamed. In `countries.csv` only two columns were kept.
- Gold: [datasets/gold-prices](https://github.com/datasets/gold-prices). Years before 1960 come from another source, are not used, and were removed.
- Federal funds: [datasets/us-fed-funds-rate](https://github.com/datasets/us-fed-funds-rate). Columns that are not used were removed.
- Shares: [datasets/s-and-p-500](https://github.com/datasets/s-and-p-500), fixed version, with a checksum.

One table, `results/panel_1995_2025.csv`, is built when you run the tests and is left out here, because it repeats yearly share returns taken from the file that is not republished.
