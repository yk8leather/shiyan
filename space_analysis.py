
from openbb import obb
import pandas as pd
import numpy as np

def analyze_space_sector():
    print("=== 商业航天板块分析 ===\n")
    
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
        "BLDE": "Boeing Defense",
    }
    
    print("1. 商业航天板块股票列表:")
    for ticker, name in space_stocks.items():
        print(f"   {ticker}: {name}")
    print()
    
    print("2. 获取历史价格数据...")
    all_data = {}
    for ticker, name in space_stocks.items():
        try:
            output = obb.equity.price.historical(
                ticker,
                provider="yfinance",
                start_date="2023-01-01",
                end_date="2026-07-12"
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
        print("未获取到任何数据，分析无法继续")
        return
    
    print("3. 计算收益率...")
    returns_data = {}
    for ticker, df in all_data.items():
        df['daily_return'] = df['close'].pct_change()
        df['cumulative_return'] = (1 + df['daily_return']).cumprod() - 1
        returns_data[ticker] = df
    
    print("4. 板块整体表现:")
    summary = []
    for ticker, df in returns_data.items():
        total_return = df['cumulative_return'].iloc[-1] * 100
        annualized_return = (1 + df['cumulative_return'].iloc[-1]) ** (252 / len(df)) - 1
        volatility = df['daily_return'].std() * np.sqrt(252) * 100
        sharpe_ratio = df['daily_return'].mean() / df['daily_return'].std() * np.sqrt(252)
        
        summary.append({
            "股票代码": ticker,
            "名称": space_stocks[ticker],
            "总收益率(%)": f"{total_return:.2f}",
            "年化收益率(%)": f"{annualized_return * 100:.2f}",
            "波动率(%)": f"{volatility:.2f}",
            "夏普比率": f"{sharpe_ratio:.2f}"
        })
    
    summary_df = pd.DataFrame(summary)
    print(summary_df.to_string(index=False))
    print()
    
    print("5. 表现最好的股票:")
    best_total = summary_df.sort_values("总收益率(%)", ascending=False).head(3)
    print(best_total[["股票代码", "名称", "总收益率(%)", "夏普比率"]].to_string(index=False))
    print()
    
    print("6. 表现最差的股票:")
    worst_total = summary_df.sort_values("总收益率(%)", ascending=True).head(3)
    print(worst_total[["股票代码", "名称", "总收益率(%)", "夏普比率"]].to_string(index=False))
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
        print(f"   {ticker} ({space_stocks[ticker]}): 近30天收益率 {recent_return:.2f}%")
    
    print("\n=== 分析完成 ===")

if __name__ == "__main__":
    analyze_space_sector()
