#!/usr/bin/env python3
"""
铁矿石成本计算器 v3 - 完整版
- 自动从 TradingView 抓取 SGX 主力合约价格
- 支持多品种 CFR 计算（印粉55/卡粉/PB粉等）
- 公式：CFR = (Platts ÷ 61) × 实际品味 × (1-折扣)
- 港口价 = CFR × 汇率 × 1.13 × (1-水分) + 30

用法：
  python3 cost_calculator_v3.py [品种] [水分%]
  示例：python3 cost_calculator_v3.py 印粉55 8
  无参数：交互模式
"""
import requests
import re
from playwright.sync_api import sync_playwright
from datetime import datetime

PORT_FEE = 30  # 港杂固定30元/吨

# ========== 品种配置 ==========
GRADES = {
    '印粉55':  {'base': 55,   'discount': 0.26, 'name': '印度粉(55%,折扣26%)'},
    '印粉57':  {'base': 57,   'discount': 0.18, 'name': '印度粉(57%,折扣18%)'},
    '卡粉':    {'base': 65,   'discount': 0.08, 'name': '卡拉加斯粉(65%,折扣8%)'},
    'PB粉':    {'base': 61,   'discount': 0.00, 'name': 'PB粉(61%,无折扣)'},
    '纽曼粉':  {'base': 62.5, 'discount': 0.00, 'name': '纽曼粉(62.5%)'},
    '麦克粉':  {'base': 61,   'discount': 0.00, 'name': '麦克粉(61%)'},
    '超特粉':  {'base': 56.5, 'discount': 0.00, 'name': '超特粉(56.5%)'},
    '金布巴':  {'base': 60.5, 'discount': 0.00, 'name': '金布巴粉(60.5%)'},
    '混合粉':  {'base': 58,   'discount': 0.00, 'name': '混合粉(58%)'},
    '精粉':    {'base': 66,   'discount': 0.00, 'name': '巴西精粉(66%)'},
}

# ========== 价格获取 ==========
def get_sgx_price():
    """从 TradingView 抓取 SGX IODEX 主力合约价格"""
    url = 'https://www.tradingview.com/symbols/SGX-FEF1!/'
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True, args=[
            '--no-sandbox',
            '--disable-blink-features=AutomationControlled',
            '--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        ])
        page = browser.new_page()
        page.set_extra_http_headers({'Accept-Language': 'en-US,en;q=0.9'})
        page.goto(url, timeout=20000)
        page.wait_for_timeout(8000)
        content = page.inner_text('body')
        browser.close()
    
    price_match = re.search(r'(\d+\.\d{2})\s*USD', content)
    front_match = re.search(r'Front month\s*(\w+)', content)
    
    price = float(price_match.group(1)) if price_match else None
    front = front_match.group(1) if front_match else ''
    
    return price, front

def get_usd_cny():
    """获取实时汇率"""
    try:
        r = requests.get('https://open.er-api.com/v6/latest/USD', timeout=8)
        return r.json()['rates'].get('CNY', 6.78)
    except:
        return 6.78

# ========== 计算 ==========
def calc_cfr(platts_price, grade_key, custom_base=None, custom_discount=None):
    if grade_key == '自定义':
        base, discount = custom_base, custom_discount
    else:
        cfg = GRADES.get(grade_key, GRADES['印粉55'])
        base, discount = cfg['base'], cfg['discount']
    
    if base is None or discount is None:
        return None, base, discount
    
    cfr = (platts_price / 61) * base * (1 - discount)
    return cfr, base, discount

def calc_port_price(cfr, moisture, cny):
    return cfr * cny * 1.13 * (1 - moisture / 100) + PORT_FEE

def print_result(platts, front_contract, grade_key, cfr, base, discount, port_price, moisture, cny):
    print(f"\n{'='*52}")
    print(f"  铁矿进口成本计算 v3")
    print(f"{'='*52}")
    print(f"  📡 数据来源: TradingView SGX-FEF1!")
    print(f"  合约月份:     {front_contract}")
    print(f"  Platts价格:  ${platts}/dmt (IODEX 61% Fe)")
    print(f"  ─────────────────────────────")
    print(f"  品种:         {GRADES.get(grade_key, {}).get('name', grade_key)}")
    print(f"  计价基准:     61% Fe (IODEX)")
    print(f"  实际Fe:       {base}%")
    print(f"  折扣:         {discount*100:.0f}%")
    print(f"  ─────────────────────────────")
    print(f"  ▶ CFR价格:     ${cfr:.2f}/dmt")
    print(f"  ─────────────────────────────")
    print(f"  美元汇率:      {cny:.4f}")
    print(f"  水分:          {moisture}%")
    print(f"  港杂费:        ¥{PORT_FEE}/吨（固定）")
    print(f"  增值税:        13%")
    print(f"  ─────────────────────────────")
    print(f"  ▶ 港口人民币价: ¥{port_price:.2f}/吨（湿吨）")
    print(f"  ─────────────────────────────")
    print(f"  计算时间: {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    print(f"{'='*52}")

def main():
    print("📊 铁矿石成本计算器 v3")
    print(f"  港杂固定: ¥{PORT_FEE}/吨 | 增值税率: 13%")
    print("="*52)
    
    # 1. 获取 SGX 价格
    print("正在获取 SGX 铁矿石价格...")
    platts, front = get_sgx_price()
    if platts is None:
        print("❌ 无法获取 TradingView 价格，请检查网络")
        return
    print(f"✅ SGX FEF1: ${platts}/TNE ({front})")
    
    # 2. 获取汇率
    cny = get_usd_cny()
    print(f"✅ 美元汇率: {cny}")
    
    # 3. 交互输入
    print("\n品种选项:", ', '.join(GRADES.keys()))
    grade = input("选择品种（直接回车默认印粉55）: ").strip() or '印粉55'
    moisture = float(input("水分 %（直接回车默认8%）: ").strip() or "8")
    
    # 4. 计算
    cfr, base, discount = calc_cfr(platts, grade)
    if cfr is None:
        print("❌ 品种参数错误")
        return
    
    port_price = calc_port_price(cfr, moisture, cny)
    
    # 5. 输出
    print_result(platts, front, grade, cfr, base, discount, port_price, moisture, cny)

if __name__ == '__main__':
    main()
