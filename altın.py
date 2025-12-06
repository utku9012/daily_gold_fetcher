import yfinance as yf
import pandas as pd
from datetime import datetime
import os
import logging
from typing import Optional
import matplotlib.pyplot as plt

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[logging.FileHandler("app.log"), logging.StreamHandler()]
)

class GoldFetcher:
    def __init__(self, file_name: str = "gram_altin_data.xlsx"):
        self.file_name = file_name
        self.usd_try_ticker = "TRY=X"
        self.gold_oz_ticker = "GC=F"
        self.gram_conversion_factor = 31.1035

    def fetch_market_data(self) -> Optional[float]:
        """Fetches live data and calculates Gram Gold price."""
        logging.info("Fetching market data...")
        try:
            tickers = yf.Tickers(f'{self.gold_oz_ticker} {self.usd_try_ticker}')
            data = tickers.history(period='1d')
            
            if data.empty:
                logging.warning("No data received from API.")
                return None

            # Get latest closing prices
            ons_price = data['Close'][self.gold_oz_ticker].iloc[-1]
            usd_rate = data['Close'][self.usd_try_ticker].iloc[-1]
            
            # Calculate Gram Gold: (Ounce * USD/TRY) / 31.1035
            gram_price = (ons_price * usd_rate) / self.gram_conversion_factor
            
            logging.info(f"Market Data -> Ounce: ${ons_price:.2f} | USD: {usd_rate:.2f} TL")
            return round(gram_price, 2)

        except Exception as e:
            logging.error(f"Error fetching data: {e}")
            return None

    def save_to_excel(self, price: float):
        """Saves the calculated price to Excel, preventing duplicate dates."""
        today = datetime.now().strftime("%d-%m-%Y")
        new_data = pd.DataFrame({'Date': [today], 'Gold_Price_TRY': [price]})
        
        if os.path.exists(self.file_name):
            existing_df = pd.read_excel(self.file_name)
            # Combine and drop duplicates (keep the newest fetch for the day)
            updated_df = pd.concat([existing_df, new_data])
            updated_df = updated_df.drop_duplicates(subset=['Date'], keep='last')
        else:
            updated_df = new_data
            
        updated_df.to_excel(self.file_name, index=False)
        logging.info(f"Data saved to {self.file_name}")
        
        # Trigger graph update after saving data
        self.generate_plot(updated_df)

    def generate_plot(self, df: pd.DataFrame):
        """Generates a line chart of gold prices."""
        plt.figure(figsize=(10, 5))
        plt.plot(df['Date'], df['Gold_Price_TRY'], marker='o', linestyle='-', color='gold')
        plt.title('Daily Gram Gold Price (TRY)')
        plt.xlabel('Date')
        plt.ylabel('Price (TL)')
        plt.grid(True)
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig("gold_trend.png")
        logging.info("Trend graph updated: gold_trend.png")

if __name__ == "__main__":
    fetcher = GoldFetcher()
    price = fetcher.fetch_market_data()
    if price:
        fetcher.save_to_excel(price)