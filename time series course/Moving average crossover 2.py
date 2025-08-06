import yfinance as yf
import matplotlib.pyplot as plt
import datetime
import pandas as pd
import numpy as np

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
        ticker = yf.download(self.stock, start=self.start, end=self.end, auto_adjust=False)

        if ticker.empty or 'Adj Close' not in ticker.columns:
            print("No data downloaded or missing 'Adj Close'.")
            self.data = pd.DataFrame()
            return

        df = ticker[['Adj Close']].copy()
        df.rename(columns={'Adj Close': 'price'}, inplace=True)
        self.data = df

    
    def construct_signals(self):
        self.data['short_ma'] = self.data['price'].ewm(span=self.short_period).mean()
        self.data['long_ma'] = self.data['price'].ewm(span=self.long_period).mean()
        self.data['move'] = self.data['price'] - self.data['price'].shift(1)

        # average then the 0 values do not count
        self.data['up'] = np.where(self.data['move'] > 0, self.data['move'], 0)
        self.data['down'] = np.where(self.data['move'] < 0, -self.data['move'], 0)

        #RS
        self.data['average_gain'] = self.data['up'].rolling(14).mean()
        self.data['average_loss'] = self.data['down'].rolling(14).mean()

        relative_strength = self.data['average_gain'] / self.data['average_loss']
        self.data['rsi'] = 100 - (100/(1 + relative_strength))
        self.data = self.data.dropna()
        print(self.data)


    def plot_signals(self):
        plt.figure(figsize=(12,6))
        plt.plot(self.data.price, label='Stock Price', color='red')
        plt.plot(self.data.short_ma, label='Short MA', color='blue')
        plt.plot(self.data.long_ma, label='Long MA', color='green')
        plt.title('Moving average (MA) crossover Trading Strategy')
        plt.xlabel('Date')
        plt.ylabel('Stock Price')
        plt.show()

            
    def simulate(self):
        price_when_buy = 0

        for _, row in self.data.iterrows():
            short_ma = float(row['short_ma'])
            long_ma = float(row['long_ma'])
            rsi = float(row['rsi'])
            price = float(row['price'])

            # CLOSE LONG POSITION
            if short_ma < long_ma and self.is_long:
                self.capital *= price / price_when_buy
                self.is_long = False

            # OPEN LONG POSITION
            elif short_ma > long_ma and not self.is_long and rsi < 30:
                price_when_buy = price
                self.is_long = True

            # Always append current capital for equity tracking
            self.equity.append(self.capital)


    def plot_equity(self):
        initial = self.equity[0]
        final = self.equity[-1]
        profit_percent = ((final - initial) / initial) * 100

        print("Profit of the trading strategy: %.2f%%" % profit_percent)
        print("Final capital: $%.2f" % final)

        plt.figure(figsize=(12,6))
        plt.title('Equity Curve')
        plt.plot(self.equity, label='Equity', color='green')
        plt.xlabel('Trade Steps')
        plt.ylabel('Capital ($)')
        plt.legend()
        plt.show()

    def show_stats(self):
        print("Profit of the trading strategy: %.2f%%" % ((
            (float(self.equity[-1]) - float(self.equity[0])) /
            float(self.equity[0] * 100))
        ))
        print("Actual capita;l: $%0.2f" % self.equity[-1])
        returns = (self.data['price'] - self.data['price'].shift(1)) / self.data['price'].shift(1)
        ratio = returns.mean() / returns.std() * np.sqrt(252)
        print(ratio)

if __name__ == '__main__':

    start_date = datetime.datetime(2010,1,1)
    end_date = datetime.datetime(2020, 1, 1)
    

    model = MovingAverageCrossover(100,'IBM', start_date, end_date, 40, 150)
    model.download_data()
    model.construct_signals()
    model.plot_signals()
    model.simulate()
    model.plot_equity()
    model.show_stats()