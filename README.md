# Maven Fuzzy Factory Conversion Funnel Analysis

This repository contains an end‑to‑end analytical project based on the **Maven Fuzzy Factory** e‑commerce dataset.  The goal of the project is to help the head of marketing understand which marketing channels are driving traffic to the site and how well the website converts visitors into paying customers.

## Project structure

```
.
├── etl.py                           # Script to load raw CSVs into a SQLite database
├── notebooks/
│   └── maven_fuzzy_factory_analysis.ipynb  # Jupyter notebook with the analysis
├── README.md                        # This file
└── (data not included)              # The raw CSV files are not committed due to size
```

### Data

The raw data used in this project comes from the **Maven Fuzzy Factory** sample database, created by [Maven Analytics](https://mavenanalytics.io/data-playground).  It comprises six CSV files:

| File                     | Description                                                   |
| ------------------------ | ------------------------------------------------------------- |
| `website_sessions.csv`   | One record per website session including UTM parameters       |
| `website_pageviews.csv`  | One record per page view within a session                    |
| `orders.csv`             | One record per completed order                               |
| `order_items.csv`        | Junction table linking orders to the products they contain    |
| `products.csv`           | Product catalog (e.g. `Mr. Fuzzy`)                           |
| `order_item_refunds.csv` | Refunds associated with specific order items (unused here)    |

The largest files (`website_sessions.csv` and `website_pageviews.csv`) are more than 40 MB each, so they are not committed to this repository.  To run the project locally you will need to download the data yourself (for example from the [Maven Analytics data playground](https://mavenanalytics.io/data-playground/toy-store-ecommerce-database) or from another public source) and place the CSVs in a directory on your machine.  The Jupyter notebook assumes the raw files live in a sibling directory called `fuzzy_project`.

## Getting started

1. **Clone this repo**:

   ```bash
   git clone https://github.com/<your-username>/maven-fuzzy-factory-analysis.git
   cd maven-fuzzy-factory-analysis
   ```

2. **Download the data** and extract the CSV files into a directory.  For example, if you place them in `../fuzzy_project/` relative to the repository root, the notebook will find them automatically.

3. **Create the SQLite database** by running the ETL script:

   ```bash
   python etl.py --input-dir ../fuzzy_project --output-db maven_fuzzy_factory.db
   ```

   This will parse the `created_at` columns as datetime objects and load each table into a new SQLite database named `maven_fuzzy_factory.db`.

4. **Open the analysis notebook**:

   ```bash
   jupyter notebook notebooks/maven_fuzzy_factory_analysis.ipynb
   ```

   The notebook runs the ETL script (unless you comment it out) and then uses SQL and pandas to answer the key business questions:

   * What marketing channels (source/campaign combinations) are driving the most sessions?
   * What is the session‑to‑order conversion rate for each UTM source?
   * How many sessions make it through each step of the funnel (products → cart → shipping → order) for a given time period?  What are the drop‑off rates?

## Summary of findings

The notebook demonstrates how to replicate the analyses described in the Maven Fuzzy Factory business case.  In brief:

* **Top traffic sources** – Paid search channels such as `gsearch` and `bsearch` drive the most sessions when grouped by UTM campaign.  Organic and referral channels show smaller volumes.
* **Conversion rate by source** – Conversion rates differ markedly by UTM source.  Some campaigns attract many sessions but relatively few orders, while others convert more efficiently.
* **Website funnel** – By counting unique sessions that reach the `/products`, `/cart` and `/shipping` pages, and comparing to completed orders, you can quantify drop‑off at each stage.  The funnel visualisation makes it clear where potential customers are leaving the site.

These insights help the marketing team decide where to allocate spend and where to focus user‑experience improvements.

## License

The underlying data is provided under the terms of the Maven Analytics data playground.  The analysis and code in this repository are released under the MIT License.