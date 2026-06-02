# 铁矿石进口成本计算器

> 从 TradingView 自动抓取 SGX 铁矿石掉期价格，一键计算 CFR 和港口人民币落地价

## 功能

- 📡 **自动获取 SGX FEF1 主力合约价格**（来自 TradingView）
- 🔢 **支持多品种**：印粉55/57、卡粉、PB粉、纽曼粉、麦克粉、超特粉、金布巴、混合粉、精粉
- 💱 **实时汇率**（USD/CNY）
- 📐 **完整公式**：
  - CFR = (Platts ÷ 61) × 实际品味 × (1 - 折扣)
  - 港口价 = CFR × 汇率 × 1.13 × (1 - 水分) + 港杂

## 品种配置

| 品种 | 基准品味 | 折扣 |
|------|---------|------|
| 印粉55 | 55% | 26% |
| 印粉57 | 57% | 18% |
| 卡粉 | 65% | 8% |
| PB粉 | 61% | 0% |
| 纽曼粉 | 62.5% | 0% |
| 麦克粉 | 61% | 0% |
| 超特粉 | 56.5% | 0% |
| 金布巴 | 60.5% | 0% |
| 混合粉 | 58% | 0% |
| 精粉 | 66% | 0% |

## 安装

```bash
pip install requests playwright
playwright install chromium
```

## 使用

```bash
python3 cost_calculator_v3.py
```

按提示选择品种和输入水分即可。

## 依赖

- Python 3.9+
- `requests` - HTTP请求
- `playwright` - 浏览器自动化（抓取 TradingView）
- `open-er-api` - 汇率获取（内置，无需额外配置）
