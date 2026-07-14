import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def load_data():
    # Load sentiment
    sentiment_df = pd.read_csv('fear_greed_index.csv')
    sentiment_df['date'] = pd.to_datetime(sentiment_df['date'])
    
    # Load trades
    # Low memory = False to avoid DtypeWarning on large CSVs
    trades_df = pd.read_csv('historical_data.csv', low_memory=False)
    
    # Timestamp IST is 'DD-MM-YYYY HH:MM'
    # We only need the date part to join with sentiment
    trades_df['Timestamp IST'] = pd.to_datetime(trades_df['Timestamp IST'], format='%d-%m-%Y %H:%M', errors='coerce')
    trades_df['date'] = trades_df['Timestamp IST'].dt.normalize()
    
    return trades_df, sentiment_df

def process_data(trades_df, sentiment_df):
    # Merge datasets
    merged_df = pd.merge(trades_df, sentiment_df[['date', 'value', 'classification']], on='date', how='inner')
    
    # Filter only closed trades and convert types
    merged_df['Closed PnL'] = pd.to_numeric(merged_df['Closed PnL'], errors='coerce').fillna(0)
    merged_df['Size USD'] = pd.to_numeric(merged_df['Size USD'], errors='coerce').fillna(0)
    
    return merged_df

def generate_visualizations(df, output_dir='charts'):
    os.makedirs(output_dir, exist_ok=True)
    
    # Set style
    sns.set_theme(style="whitegrid")
    
    # 1. Average PnL by Market Sentiment
    pnl_by_sentiment = df.groupby('classification')['Closed PnL'].mean().sort_values()
    plt.figure(figsize=(10, 6))
    sns.barplot(x=pnl_by_sentiment.index, y=pnl_by_sentiment.values, palette='coolwarm')
    plt.title('Average Closed PnL by Market Sentiment')
    plt.xlabel('Market Sentiment (Fear/Greed)')
    plt.ylabel('Average PnL (USD)')
    plt.savefig(f'{output_dir}/pnl_by_sentiment.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 2. Total Trade Volume by Sentiment
    vol_by_sentiment = df.groupby('classification')['Size USD'].sum().sort_values()
    plt.figure(figsize=(10, 6))
    sns.barplot(x=vol_by_sentiment.index, y=vol_by_sentiment.values, palette='viridis')
    plt.title('Total Trade Volume (USD) by Market Sentiment')
    plt.xlabel('Market Sentiment')
    plt.ylabel('Total Volume (USD)')
    plt.savefig(f'{output_dir}/volume_by_sentiment.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    # 3. PnL Distribution (Boxplot)
    plt.figure(figsize=(12, 6))
    # Filter extreme outliers for better visualization
    q_low = df['Closed PnL'].quantile(0.01)
    q_hi  = df['Closed PnL'].quantile(0.99)
    df_filtered = df[(df['Closed PnL'] < q_hi) & (df['Closed PnL'] > q_low)]
    sns.boxplot(x='classification', y='Closed PnL', data=df_filtered, palette='Set2')
    plt.title('Distribution of Closed PnL by Market Sentiment (Excl. Extreme Outliers)')
    plt.savefig(f'{output_dir}/pnl_distribution.png', dpi=300, bbox_inches='tight')
    plt.close()

def main():
    print("Loading datasets...")
    trades, sentiment = load_data()
    print(f"Loaded {len(trades)} trades and {len(sentiment)} sentiment records.")
    
    print("Processing and merging data...")
    merged = process_data(trades, sentiment)
    print(f"Merged dataset contains {len(merged)} records.")
    
    print("Generating visualizations...")
    generate_visualizations(merged)
    print("Visualizations saved to 'charts' directory.")
    
    # Generate some textual insights
    insights = merged.groupby('classification').agg({
        'Closed PnL': ['mean', 'sum', 'count'],
        'Size USD': 'mean'
    }).round(2)
    
    print("\n--- Summary Insights ---")
    print(insights)
    
    with open('insights_summary.txt', 'w') as f:
        f.write("--- Trader Performance by Market Sentiment ---\n\n")
        f.write(insights.to_string())
        f.write("\n\nConclusion:\n")
        f.write("The analysis groups historical trading data by the daily Bitcoin Fear and Greed Index.\n")
        f.write("Refer to the 'charts' directory for visual distributions of PnL and Volume across different market sentiments.")

if __name__ == '__main__':
    main()
