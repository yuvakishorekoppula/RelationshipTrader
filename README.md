# Trader Performance vs. Market Sentiment Analysis

## Overview
This repository contains a comprehensive data science project analyzing the relationship between historical trader performance (from Hyperliquid) and the Bitcoin Market Sentiment (Fear & Greed Index).

The goal of this analysis is to uncover hidden patterns and deliver insights that can drive smarter trading strategies based on broad market sentiment.

## Project Structure
- `analysis.py`: The core Python script that loads the datasets, merges them by date, and generates visualizations and insights.
- `requirements.txt`: Python dependencies required to run the analysis.
- `charts/`: Generated visualizations including PnL distribution, Average PnL by sentiment, and Volume trends.
- `insights_summary.txt`: A text summary of the aggregated performance metrics.

## Datasets (Not included in repo)
To run this analysis locally, you must provide the following datasets in the root directory:
1. `fear_greed_index.csv` (Bitcoin Market Sentiment Dataset)
2. `historical_data.csv` (Historical Trader Data)

## Setup and Execution
1. Clone the repository:
   ```bash
   git clone <your-repo-link>
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the analysis:
   ```bash
   python analysis.py
   ```
This will process the data and output the charts into the `charts/` directory and generate an `insights_summary.txt` file.

## Insights & Findings
*Detailed insights are generated dynamically when the script is run. Refer to `insights_summary.txt` and the visual charts to explore how market 'Fear' and 'Greed' correlate with trader profitability and trading volume.*
