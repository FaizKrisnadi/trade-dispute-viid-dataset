# Trade disputes and forum shopping: replication package

Data, source documents, figures and slides for a VIID conference paper on how states choose between the WTO and other venues when they contest trade measures. The paper is in progress. This repository holds the material behind it, not the manuscript.

The study follows three disputes in which an exporting economy challenged a larger trading partner over a product:

| Case | Dispute | Product | Venue |
| --- | --- | --- | --- |
| Indonesia against the European Union | WTO DS593 | Palm oil and oil palm crop-based biofuels (HS 1511) | WTO |
| The Philippines against China | No WTO dispute; 2012 import restrictions | Fresh bananas (HS 0803) | Bilateral |
| The United States against India | WTO DS456 | Solar cells and modules (HS 854140) | WTO |

For each case the package records the sequence of events, the trade and macro controls around them, and the geopolitical risk and UN General Assembly voting series used in the analysis.

## What is here

| Folder | Contents |
| --- | --- |
| `data/processed/Cleaned_Trade:macro data controls/` | The cleaned trade and macro tables: `trade_clean.csv` (reporter, partner, HS code, product, period, flow, value and quantity) and `macro_clean.csv` (GDP growth, CPI, exchange rate, policy uncertainty), with the palm oil, banana and EU palm oil import extracts behind them. |
| `data/processed/Cleaned_UNGA voting and GPR data/` | `master_events_geopolitics_panel.csv` (one row per case event), `wto_events_filled.csv`, quarterly and monthly GPR series for IDN, IND, PHL, CHN and USA, the ARES to vote-id crosswalk, and the annual UNGA alignment tables. |
| `data/raw/Raw_Trade:macro data controls/` | Source files downloaded from Comtrade, WITS, TradeData, Statista and the Economic Policy Uncertainty project. |
| `data/raw/Raw_UNGA Voting & GPR data/` | WTO panel reports for DS593 and DS456, the Caldara and Iacoviello geopolitical risk data and their Stata code, UNGA voting files and background readings. |
| `output/figures_and_tables/` | The figures in the draft, named by figure number. |
| `presentation_slides/` | The VIID slides. |

Folder names are kept as they were in the working project, including colons, ampersands and the `Cleaned_` and `Raw_` prefixes, so that the `source_file` labels in the cleaned tables still point at the right raw folder. A few files appear twice with a `(1)` suffix or a `_SINGLE` variant, as they were saved during the work.

## Data notes

`master_events_geopolitics_panel.csv` is the core table. It has one row per event. The event columns are `case_id`, `ds_code`, `complainant_iso3`, `respondent_iso3`, `product`, `topic`, `event_type`, `event_date`, `event_qtr`, `venue`, `report_url`, `enforcement_strength`, `settlement_text` and `notes`. They are followed by the merged series: `year`, `event_qtr_start`, the UNGA alignment of the complainant and the respondent with the United States and China (`complainant_agree_usa_strict`, `complainant_agree_chn_strict`, `respondent_agree_usa_strict`, `respondent_agree_chn_strict`), and the geopolitical risk index for each side (`gpr_complainant`, `gpr_respondent`, `gpr_spread`). Cells are blank where a series is not available for that quarter. The Philippine banana case has no WTO dispute number in this data, so `ds_code` is blank for those rows and `venue` reads `Bilateral/AdHoc`.

`gpr_quarterly_IDN_IND_PHL_CHN_USA.csv` gives 484 quarters per country from 1900 to 2020 in `gprh_raw_q`, and the monthly file gives the same series by month in `gprh_raw`.

`trade_clean.csv` keeps HS codes as the Comtrade extract reported them, without leading zeros, so bananas appear as `803`.

Two of the Comtrade extracts in `data/processed` (`PH banana export to CHN.csv` and `TradeData_8_17_2025_23_42_56.csv`) have 47 column names for 48 fields per data row, so the last column of each row has no name. They are kept as downloaded.

## What the package does not contain

The manuscript is not public while the paper is in progress. The cleaning scripts are not included either; the only code here is the Stata replication code for the geopolitical risk index, which comes from Caldara and Iacoviello. Several working tables (`Macro___Cleaned_Combined.csv`, the `*_head.csv` and `*_tail.csv` files) are previews kept for reference rather than analysis inputs.

## Source documents

The WTO panel reports, the GPR data and the other files in `data/raw` were collected from public sources for this study. They remain under the terms of their publishers.

## How to cite

Krisnadi, Muhammad Faiz, and Dama Rifki Adhipramana. 2025. Trade disputes and forum shopping: VIID conference paper replication package and datasets. Unpublished.

## License

The repository is released under the MIT License (see [`LICENSE`](LICENSE)). That covers the cleaned tables and figures prepared for this study, not the third-party documents in `data/raw`.
