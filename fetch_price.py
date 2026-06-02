#!/usr/bin/env python3
"""
铁矿石价格抓取器 - TradingView Playwright版本
用法: python3 fetch_price.py [合约代码]
  无参数 → 获取主力合约价格
  参数示例: python3 fetch_price.py SGX-FEF1
"""
from playwright.sync_api import sync_playwright
import re
import sys
from datetime import datetime

def fetch_price(symbol='SGX-FEF1'):
    """从 TradingView 获取铁矿石合约价格"""
    url = f'https://www.tradingview.com/symbols/{symbol}/'
    
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=['--no-sandbox'])
        page = browser.new_page()
        page.goto(url, timeout=20000)
        page.wait_for_timeout(8000)
        content = page.inner_text('body')
        browser.close()
    
    # 解析价格: 105.25USD / TNE
    price_match = re.search(r'(\d+\.\d{2})\s*USD', content)
    price = float(price_match.group(1)) if price_match else None
    
    # 解析涨跌
    change = None
    pct = None
    # 格式: +0.40 / +0.38%
    chg_match = re.search(r'([+-]?\d+\.\d{2})\s*USD.*?([+-]\d+\.\d+%)', content.replace('\n', ' '))
    if not chg_match:
        chg_match = re.search(r'([+-]\d+\.\d{2})\s*\n\s*([+-]\d+\.\d+%)', content)
    
    # 解析主力合约
    front_match = re.search(r'Front month\s*(\w+)', content)
    front = front_match.group(1) if front_match else ''
    
    return {
        'symbol': symbol,
        'price': price,
        'front_month': front,
        'fetched_at': datetime.now().strftime('%Y-%m-%d %H:%M'),
        'raw': content[:800]
    }

if __name__ == '__main__':
    sym = sys.argv[1] if len(sys.argv) > 1 else 'SGX-FEF1'
    print(f'正在抓取 {sym} ...')
    result = fetch_price(sym)
    if result['price']:
        print(f'✅ {result["symbol"]}: \${result["price"]}/TNE  主力月:{result["front_month"]}  时间:{result["fetched_at"]}')
    else:
        print('❌ 获取失败')
        print(result.get('raw','')[:500])
