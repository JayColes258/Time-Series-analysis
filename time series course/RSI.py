import yfinance as yf
import matplotlib.pyplot as plt 
import datetime 
import pandas as pd
import numpy as np

def download_data(stock, start_date, end_date):
    ticker = yf.download(stock, start=start_date, end=end_date, auto_adjust=False)

    # Check if the data is empty or missing expected columns
    if ticker.empty:
        print("No data was downloaded.")
        return pd.DataFrame()

    if 'Adj Close' not in ticker.columns:
        print("'Adj Close' column not found.")
        return pd.DataFrame()

    # Build the DataFrame correctly
    df = ticker[['Adj Close']].copy()
    df.rename(columns={'Adj Close': 'Price'}, inplace=True)
    return df



if __name__ == '__main__':

    start_date = datetime.datetime(2010, 1, 1)
    end_date = datetime.datetime(2020, 1, 1)

    stock_data = download_data('IBM', start_date, end_date)

    stock_data['return'] = np.log(stock_data['Price']/ stock_data['Price'].shift(1))
    stock_data['move'] = stock_data['Price'] - stock_data['Price'].shift(1)

    # average then the 0 values do not count
    stock_data['up'] = np.where(stock_data['move'] > 0, stock_data['move'], 0)
    stock_data['down'] = np.where(stock_data['move'] < 0, -stock_data['move'], 0)

    #RS
    stock_data['average_gain'] = stock_data['up'].rolling(14).mean()
    stock_data['average_loss'] = stock_data['down'].rolling(14).mean()

    RS = stock_data['average_gain'] / stock_data['average_loss']
    stock_data['rsi'] = 100.0 - (100.0/(1 + RS))

    stock_data = stock_data.dropna()

    print(stock_data)
    plt.plot(stock_data['rsi'])
    plt.show()

