import pandas as pd

g = pd.read_csv('gold-price-history.csv')
g['close'] = pd.to_numeric(g['close_usd_per_troy_oz'], errors='coerce')
g['date'] = pd.to_datetime(g['date'], errors='coerce')
g = g.dropna(subset=['close', 'date']).set_index('date')
p = g['close']
ret = p.pct_change().fillna(0)

fast = p.rolling(50).mean()
slow = p.rolling(200).mean()
trend = fast > slow
rising = slow.diff(20) > 0

vol = ret.rolling(60).std()
size = (0.01 / vol).clip(upper=1.0).fillna(0)

pos3 = (trend * size).shift(1).fillna(0)
pos6 = ((trend | (rising & (p > slow))) * size).shift(1).fillna(0)

cut = p.index[int(len(p) * 0.7)]

def report(r, name):
    r = r[cut:]
    bal = 50 * (1 + r).cumprod()
    dd = (bal / bal.cummax() - 1).min()
    print(name, 'final $', round(bal.iloc[-1], 2), 'worst drop %', round(dd * 100, 1))

report(pos3 * ret, 'version 3')
report(pos6 * ret, 'version 6')
report(ret, 'buy and hold')