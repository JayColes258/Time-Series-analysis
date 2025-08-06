import yfinance as yf
import matplotlib.pyplot as plt
import datetime
import pandas as pd

class MovingAverageCrossover:

    def __init__ (self, capital, stock, start, end, short_period, long_period):
        self.data = None
        self.is_long = False
        self.short_period = short_period
        self.long_period = long_period
        self.capital = capital
        self.equity = [capital]
        self.stock = stock
        self.start = start 
        self.end = end

    def download_data(self):
        try:
            # Download data
            ticker = yf.download(
                self.stock, 
                start=self.start, 
                end=self.end, 
                auto_adjust=False,
                progress=False
            )
            
            # Check if data was downloaded successfully
            if ticker.empty:
                print(f"⚠️ No data found for {self.stock} between {self.start} and {self.end}")
                return False
            
            # Verify the 'High' column exists
            if 'High' not in ticker.columns:
                print(f"❌ 'High' column not found. Available columns: {ticker.columns.tolist()}")
                return False
            
            # Create DataFrame properly
            self.data = ticker[['High']].copy()
            self.data.columns = ['price']  # Rename column if needed
            
            print("✅ Data downloaded successfully!")
            print(self.data.head())  # Show first few rows for verification
            return True
            
        except Exception as e:
            print(f"❌ Error downloading data: {e}")
            return False
        
    def simulate(self):
    # decide whether to take a long position or not 
        price_when_buy = 0

        for index, row in self.data.iterrows():
            #CLOSE THE LONG POSITION WE HAVE OPENED
            if row['short_ma'] < row['long_ma'] and self.is_long:
                self.equity.append(self.capital * row.price / price_when_buy)
                self.is_long = False
                
            elif row['short_ma'] > row['long_ma'] and not self.is_long:
                # OPEN A LONG POSITION
                price_when_buy = row['price'] 
                self.is_long = True
                
        
    def construct_signals(self):
        self.data['short_ma'] = self.data['price'].ewm(span=self.short_period).mean()
        self.data['long_ma'] = self.data['price'].ewm(span=self.long_period).mean()
    
    def plot_signals(self):
        plt.figure(figsize=(12,6))
        plt.plot(self.data.price, label='Stock Price', color='red')
        plt.plot(self.data.short_ma, label='Short MA', color='blue')
        plt.plot(self.data.long_ma, label='Long MA', color='green')
        plt.title('Moving average (MA) crossover Trading Strategy')
        plt.xlabel('Date')
        plt.ylabel('Stock Price')
        plt.show()

    def plot_equity(self):
        print("Profit of the trading strategy: %.2f%%" % ((
            (float(self.equity[-1]) - float(self.equity[0])) /
            float(self.equity[0] * 100))
        ))
        print("Actual capita;l: $%0.2f" % self.equity[-1])
        plt.figure(figsize=(12,6))
        plt.title('Equity Curve')
        plt.plot(self.equity, label='Stock Price', color='green')
        plt.xlabel('Date')
        plt.ylabel('Actual Capital($)')
        plt.show()

if __name__ == '__main__':

    start_date = datetime.datetime(2010, 1, 1)
    end_date = datetime.datetime(2020, 1, 1)
    

    strategy = MovingAverageCrossover(100,'MSFT', start_date, end_date, 30, 100)
    strategy.download_data()
    strategy.construct_signals()
    strategy.plot_signals()
    strategy.simulate()
    strategy.plot_equity()