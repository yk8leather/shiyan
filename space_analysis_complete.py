
from openbb import obb
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

def analyze_space_sector():
    print("=== 商业航天板块深度分析 ===\n")
    
    space_stocks = {
        "BA": "波音",
        "LMT": "洛克希德马丁",
        "NOC": "诺斯罗普·格鲁曼",
        "RTX": "雷神技术",
        "SPCE": "维珍银河",
        "PLTR": "Palantir",
        "IRDM": "Iridium",
        "VSAT": "Viasat",
        "ASTS": "AST SpaceMobile",
        "MDA": "MDA Ltd",
        "MAXR": "Maxar Technologies",
    }
    
    print("1. 商业航天板块股票列表:")
    for ticker, name in space_stocks.items():
        print(f"   {ticker}: {name}")
    print()
    
    print("2. 获取历史价格数据 (2023-01-01 至 2026-07-12)...")
    all_data = {}
    for ticker, name in space_stocks.items():
        try:
            output = obb.equity.price.historical(
                ticker,
                provider="yfinance",
                start_date="2023-01-01",
                end_date="2026-07-12",
                interval="1d"
            )
            df = output.to_dataframe()
            if not df.empty:
                all_data[ticker] = df
                print(f"   ✅ {ticker} ({name}): {len(df)} 条数据")
            else:
                print(f"   ❌ {ticker} ({name}): 无数据")
        except Exception as e:
            print(f"   ❌ {ticker} ({name}): {str(e)[:50]}")
    print()
    
    if not all_data:
        print("⚠️ 未获取到任何数据，请检查网络连接或数据源限流情况")
        print("建议：等待一段时间后重试，或使用 alpha_vantage 等需要 API Key 的数据源")
        return
    
    print("3. 数据预处理与收益率计算...")
    returns_data = {}
    for ticker, df in all_data.items():
        df = df.copy()
        df['daily_return'] = df['close'].pct_change()
        df['cumulative_return'] = (1 + df['daily_return']).cumprod() - 1
        df['ma50'] = df['close'].rolling(window=50).mean()
        df['ma200'] = df['close'].rolling(window=200).mean()
        returns_data[ticker] = df
    
    print("4. 板块整体表现统计:")
    summary = []
    for ticker, df in returns_data.items():
        total_return = df['cumulative_return'].iloc[-1] * 100
        annualized_return = (1 + df['cumulative_return'].iloc[-1]) ** (252 / len(df)) - 1
        volatility = df['daily_return'].std() * np.sqrt(252) * 100
        sharpe_ratio = df['daily_return'].mean() / df['daily_return'].std() * np.sqrt(252)
        max_drawdown = ((df['close'] / df['close'].cummax()) - 1).min() * 100
        current_price = df['close'].iloc[-1]
        volume_avg = df['volume'].mean() / 1e6
        
        summary.append({
            "股票代码": ticker,
            "名称": space_stocks[ticker],
            "当前价格": f"${current_price:.2f}",
            "总收益率(%)": f"{total_return:.2f}",
            "年化收益率(%)": f"{annualized_return * 100:.2f}",
            "波动率(%)": f"{volatility:.2f}",
            "夏普比率": f"{sharpe_ratio:.2f}",
            "最大回撤(%)": f"{max_drawdown:.2f}",
            "日均成交量(百万)": f"{volume_avg:.2f}"
        })
    
    summary_df = pd.DataFrame(summary)
    print(summary_df.to_string(index=False))
    print()
    
    print("5. 表现排名:")
    print("   按总收益率排名:")
    best_total = summary_df.sort_values("总收益率(%)", ascending=False)
    for i, row in best_total.iterrows():
        print(f"   {i+1}. {row['股票代码']} ({row['名称']}): {row['总收益率(%)']}%")
    print()
    
    print("6. 风险调整后收益排名 (夏普比率):")
    best_sharpe = summary_df.sort_values("夏普比率", ascending=False)
    for i, row in best_sharpe.head(5).iterrows():
        print(f"   {i+1}. {row['股票代码']} ({row['名称']}): 夏普比率 {row['夏普比率']}, 年化收益 {row['年化收益率(%)']}")
    print()
    
    print("7. 相关性分析:")
    close_prices = pd.DataFrame({ticker: df['close'] for ticker, df in all_data.items()})
    correlation = close_prices.corr()
    print("股票间相关性矩阵:")
    print(correlation.round(2))
    print()
    
    print("8. 近期走势（近30天）:")
    for ticker, df in returns_data.items():
        recent = df.tail(30)
        recent_return = (recent['close'].iloc[-1] / recent['close'].iloc[0] - 1) * 100
        recent_volatility = recent['daily_return'].std() * np.sqrt(252) * 100
        ma_status = "多头排列" if df['ma50'].iloc[-1] > df['ma200'].iloc[-1] else "空头排列"
        print(f"   {ticker} ({space_stocks[ticker]}): 近30天收益率 {recent_return:.2f}%, 波动率 {recent_volatility:.2f}%, 均线状态: {ma_status}")
    print()
    
    print("9. 板块指数构建:")
    equal_weighted = close_prices.pct_change().mean(axis=1)
    cumulative_index = (1 + equal_weighted).cumprod() - 1
    print(f"   等权重板块指数累计收益率: {cumulative_index.iloc[-1] * 100:.2f}%")
    print(f"   等权重板块指数年化收益率: {(1 + cumulative_index.iloc[-1]) ** (252 / len(cumulative_index)) * 100 - 100:.2f}%")
    print(f"   等权重板块指数波动率: {equal_weighted.std() * np.sqrt(252) * 100:.2f}%")
    print()
    
    print("10. 技术面分析要点:")
    for ticker, df in returns_data.items():
        latest = df.tail(1).iloc[0]
        current_price = latest['close']
        ma50 = latest['ma50']
        ma200 = latest['ma200']
        
        signals = []
        if current_price > ma50 > ma200:
            signals.append("⭐ 均线多头排列")
        elif current_price < ma50 < ma200:
            signals.append("⚠️ 均线空头排列")
        elif ma50 > ma200 and current_price < ma50:
            signals.append("📉 短期回调但长期趋势向上")
        
        rsi = calculate_rsi(df['close'], window=14)
        if rsi.iloc[-1] > 70:
            signals.append("🔥 RSI超买 (>70)")
        elif rsi.iloc[-1] < 30:
            signals.append("💧 RSI超卖 (<30)")
        
        print(f"   {ticker} ({space_stocks[ticker]}):")
        if signals:
            for s in signals:
                print(f"      {s}")
        else:
            print("      暂无明确信号")
    print()
    
    print("=== 分析完成 ===")
    print("\\n📊 分析总结:")
    print(f"   - 共分析 {len(all_data)} 只商业航天股票")
    print(f"   - 板块等权重指数累计收益: {cumulative_index.iloc[-1] * 100:.2f}%")
    print(f"   - 表现最佳: {best_total.iloc[0]['股票代码']} ({best_total.iloc[0]['名称']})")
    print(f"   - 风险调整后最佳: {best_sharpe.iloc[0]['股票代码']} ({best_sharpe.iloc[0]['名称']})")

def calculate_rsi(data, window=14):
    delta = data.diff(1)
    gain = delta.where(delta > 0, 0)
    loss = -delta.where(delta < 0, 0)
    
    avg_gain = gain.rolling(window=window).mean()
    avg_loss = loss.rolling(window=window).mean()
    
    rs = avg_gain / avg_loss
    rsi = 100 - (100 / (1 + rs))
    return rsi

if __name__ == "__main__":
    analyze_space_sector()
