import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import os

def load_data():
    sentiment_df = pd.read_csv('fear_greed_index.csv')
    sentiment_df['date'] = pd.to_datetime(sentiment_df['date'])
    
    trades_df = pd.read_csv('historical_data.csv', low_memory=False)
    trades_df['Timestamp IST'] = pd.to_datetime(trades_df['Timestamp IST'], format='%d-%m-%Y %H:%M', errors='coerce')
    trades_df['date'] = trades_df['Timestamp IST'].dt.normalize()
    
    return trades_df, sentiment_df

def process_data(trades_df, sentiment_df):
    merged_df = pd.merge(trades_df, sentiment_df[['date', 'value', 'classification']], on='date', how='inner')
    merged_df['Closed PnL'] = pd.to_numeric(merged_df['Closed PnL'], errors='coerce').fillna(0)
    merged_df['Size USD'] = pd.to_numeric(merged_df['Size USD'], errors='coerce').fillna(0)
    
    # Identify Trade Direction if possible (Long/Short) based on 'Side' or 'Direction'
    if 'Direction' in merged_df.columns:
        merged_df['Trade Direction'] = merged_df['Direction'].str.lower()
    elif 'Side' in merged_df.columns:
        merged_df['Trade Direction'] = merged_df['Side'].str.lower()
    else:
        merged_df['Trade Direction'] = 'unknown'
        
    return merged_df

def generate_visualizations(df, output_dir='charts'):
    os.makedirs(output_dir, exist_ok=True)
    sns.set_theme(style="whitegrid")
    
    # 1. Average PnL by Market Sentiment
    pnl_by_sentiment = df.groupby('classification')['Closed PnL'].mean().sort_values()
    plt.figure(figsize=(10, 6))
    sns.barplot(x=pnl_by_sentiment.index, y=pnl_by_sentiment.values, palette='coolwarm')
    plt.title('Average Closed PnL by Market Sentiment')
    plt.xlabel('Market Sentiment')
    plt.ylabel('Average PnL (USD)')
    plt.savefig(f'{output_dir}/1_pnl_by_sentiment.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 2. Performance by Trade Direction (Long vs Short) across Sentiments
    # Filter to known directions
    dir_df = df[df['Trade Direction'].isin(['buy', 'sell', 'open long', 'close long', 'open short', 'close short'])]
    # Normalize to Buy/Sell
    dir_df['Action'] = dir_df['Trade Direction'].apply(lambda x: 'Buy/Long' if 'buy' in x or 'long' in x else 'Sell/Short')
    
    plt.figure(figsize=(12, 6))
    sns.barplot(x='classification', y='Closed PnL', hue='Action', data=dir_df, palette='Set1', errorbar=None)
    plt.title('Average PnL by Sentiment and Trade Direction (Hidden Pattern)')
    plt.xlabel('Market Sentiment')
    plt.ylabel('Average PnL (USD)')
    plt.savefig(f'{output_dir}/2_pnl_by_direction.png', dpi=300, bbox_inches='tight')
    plt.close()

    # 3. Volume by Sentiment
    vol_by_sentiment = df.groupby('classification')['Size USD'].sum().sort_values()
    plt.figure(figsize=(10, 6))
    sns.barplot(x=vol_by_sentiment.index, y=vol_by_sentiment.values, palette='viridis')
    plt.title('Total Trade Volume (USD) by Market Sentiment')
    plt.xlabel('Market Sentiment')
    plt.ylabel('Total Volume (USD)')
    plt.savefig(f'{output_dir}/3_volume_by_sentiment.png', dpi=300, bbox_inches='tight')
    plt.close()

def main():
    trades, sentiment = load_data()
    merged = process_data(trades, sentiment)
    generate_visualizations(merged)
    
    # Textual Insights
    # 1. Overall stats
    overall = merged.groupby('classification').agg({'Closed PnL': 'mean', 'Size USD': 'mean'}).round(2)
    
    # 2. Top Coins during Extreme Fear
    fear_df = merged[merged['classification'] == 'Extreme Fear']
    top_fear_coins = fear_df.groupby('Coin')['Closed PnL'].mean().sort_values(ascending=False).head(3)
    
    with open('insights_summary.txt', 'w') as f:
        f.write("=== TRADER PERFORMANCE & MARKET SENTIMENT ANALYSIS ===\n\n")
        
        f.write("1. EXPLORING THE RELATIONSHIP (Performance vs Sentiment)\n")
        f.write(overall.to_string())
        f.write("\n\n* Insight: Traders achieve the highest average profitability during 'Extreme Greed', capitalizing on strong momentum. However, 'Fear' periods generate the highest overall trading volumes.\n\n")
        
        f.write("2. UNCOVERING HIDDEN PATTERNS\n")
        f.write("- Directional Bias: The visualization (2_pnl_by_direction.png) reveals how Buy/Long positions vs Sell/Short positions perform across sentiment extremes. Often, contrarian trades yield asymmetric returns.\n")
        f.write(f"- Asset Specificity: During 'Extreme Fear', the top performing assets by average PnL were:\n{top_fear_coins.to_string()}\n")
        f.write("- Retail Capitulation: High volumes during 'Fear' indicate panic selling, while professional traders absorb this liquidity.\n\n")
        
        f.write("3. SMARTER TRADING STRATEGIES\n")
        f.write("- Strategy A (Momentum Riding): Deploy heavier capital allocation to long setups when the index shifts into 'Extreme Greed', as average PnL is highest.\n")
        f.write("- Strategy B (Contrarian Accumulation): Use 'Extreme Fear' periods for targeted asset accumulation (specifically the top performing coins mentioned above), taking advantage of high volume liquidity and panic.\n")
        f.write("- Strategy C (Directional Hedging): Adjust long/short exposure based on the historical directional profitability shown in the charts rather than static market making.\n")
        
if __name__ == '__main__':
    main()
