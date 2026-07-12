'''
股市资讯飞书机器人 - GitHub Actions版
功能：单次运行发送消息，配合GitHub Actions定时触发
'''

import os
import sys
import time
import hashlib
import hmac
import base64
from datetime import datetime

import requests
import yfinance as yf
import akshare as ak

class FeishuBot:
    def __init__(self, webhook_url, secret=None):
        self.webhook_url = webhook_url
        self.secret = secret
    
    def gen_sign(self, timestamp):
        if not self.secret:
            return None
        string_to_sign = f"{timestamp}\n{self.secret}"
        hmac_code = hmac.new(
            self.secret.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            digestmod=hashlib.sha256
        ).digest()
        return base64.b64encode(hmac_code).decode('utf-8')
    
    def send_text(self, text, use_sign=True):
        timestamp = int(time.time())
        sign = self.gen_sign(timestamp) if use_sign and self.secret else None
        
        headers = {'Content-Type': 'application/json; charset=utf-8'}
        
        data = {
            'msg_type': 'text',
            'content': {'text': text}
        }
        
        if sign:
            data['timestamp'] = str(timestamp)
            data['sign'] = sign
        
        try:
            response = requests.post(self.webhook_url, json=data, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()
            if result.get('code') == 0:
                print("文本消息发送成功")
                return True
            else:
                err_msg = result.get('msg', '')
                print(f"文本消息发送失败: {err_msg}")
                if 'sign' in err_msg.lower() and use_sign and self.secret:
                    print("尝试不使用签名发送...")
                    return self.send_text(text, use_sign=False)
                return False
        except Exception as e:
            print(f"发送文本消息时出错: {e}")
            return False
    
    def send_rich_text(self, title, content_sections, use_sign=True):
        timestamp = int(time.time())
        sign = self.gen_sign(timestamp) if use_sign and self.secret else None
        
        headers = {'Content-Type': 'application/json; charset=utf-8'}
        
        post_content = []
        for section in content_sections:
            section_lines = [{"tag": "text", "text": line} for line in section]
            post_content.append(section_lines)
        
        data = {
            'msg_type': 'post',
            'content': {
                'post': {
                    'zh_cn': {
                        'title': title,
                        'content': post_content
                    }
                }
            }
        }
        
        if sign:
            data['timestamp'] = str(timestamp)
            data['sign'] = sign
        
        try:
            response = requests.post(self.webhook_url, json=data, headers=headers, timeout=30)
            response.raise_for_status()
            result = response.json()
            if result.get('code') == 0:
                print("富文本消息发送成功")
                return True
            else:
                err_msg = result.get('msg', '')
                print(f"富文本消息发送失败: {err_msg}")
                if 'sign' in err_msg.lower() and use_sign and self.secret:
                    print("尝试不使用签名发送...")
                    return self.send_rich_text(title, content_sections, use_sign=False)
                return False
        except Exception as e:
            print(f"发送富文本消息时出错: {e}")
            return False

STOCK_NAMES = {
    '603516': '淳中科技',
    '603501': '豪威集团'
}

class DataFetcher:
    @staticmethod
    def is_trading_day():
        today = datetime.now().date()
        if today.weekday() >= 5:
            print(f"今天是周末({today.strftime('%Y-%m-%d')})，不是交易日")
            return False
        
        try:
            df = ak.tool_trade_date_hist_sina()
            trade_dates = set(df['trade_date'].astype(str))
            today_str = today.strftime('%Y%m%d')
            is_trade = today_str in trade_dates
            print(f"交易日检查: {today_str} -> {'是交易日' if is_trade else '非交易日'}")
            return is_trade
        except Exception as e:
            print(f"交易日检查失败: {e}")
            return True
    
    @staticmethod
    def fetch_stock_info(stock_code):
        try:
            df = ak.stock_zh_a_spot_em()
            stock_data = df[df['代码'] == stock_code]
            if not stock_data.empty:
                row = stock_data.iloc[0]
                name = row.get('名称', '')
                if not name or name.isascii():
                    name = STOCK_NAMES.get(stock_code, stock_code)
                return {
                    'name': name,
                    'price': row.get('最新价', 0),
                    'change': row.get('涨跌幅', 0),
                    'high': row.get('最高', 0),
                    'low': row.get('最低', 0)
                }
        except Exception as e:
            print(f"获取股票 {stock_code} 实时行情失败: {e}")
        
        try:
            ticker = yf.Ticker(f"{stock_code}.SS")
            hist = ticker.history(period='1d')
            if not hist.empty:
                name = STOCK_NAMES.get(stock_code, stock_code)
                return {
                    'name': name,
                    'price': hist['Close'].iloc[-1],
                    'change': 0,
                    'high': hist['High'].iloc[-1],
                    'low': hist['Low'].iloc[-1]
                }
        except Exception as e:
            print(f"获取股票 {stock_code} yfinance数据失败: {e}")
        
        return {'name': STOCK_NAMES.get(stock_code, stock_code), 'price': 0, 'change': 0, 'high': 0, 'low': 0}
    
    @staticmethod
    def fetch_stock_daily_data(stock_code):
        try:
            df = ak.stock_zh_a_hist(symbol=stock_code, period='daily', start_date='20260101', end_date='20261231', adjust='')
            if not df.empty:
                latest = df.iloc[-1]
                return {
                    'name': STOCK_NAMES.get(stock_code, stock_code),
                    'open': latest.get('开盘', 0),
                    'high': latest.get('最高', 0),
                    'low': latest.get('最低', 0),
                    'close': latest.get('收盘', 0),
                    'volume': latest.get('成交量', 0),
                    'amount': latest.get('成交额', 0),
                    'change': latest.get('涨跌幅', 0),
                    'date': latest.get('日期', '')
                }
        except Exception as e:
            print(f"获取股票 {stock_code} 日线数据失败: {e}")
        
        try:
            df = ak.stock_zh_a_spot_em()
            stock_data = df[df['代码'] == stock_code]
            if not stock_data.empty:
                row = stock_data.iloc[0]
                name = row.get('名称', '')
                if not name or name.isascii():
                    name = STOCK_NAMES.get(stock_code, stock_code)
                return {
                    'name': name,
                    'open': row.get('今开', 0),
                    'high': row.get('最高', 0),
                    'low': row.get('最低', 0),
                    'close': row.get('最新价', 0),
                    'volume': row.get('成交量', 0),
                    'amount': row.get('成交额', 0),
                    'change': row.get('涨跌幅', 0),
                    'date': datetime.now().strftime('%Y-%m-%d')
                }
        except Exception as e:
            print(f"获取股票 {stock_code} 实时行情失败: {e}")
        
        return {'name': STOCK_NAMES.get(stock_code, stock_code), 'open': 0, 'high': 0, 'low': 0, 'close': 0, 'volume': 0, 'amount': 0, 'change': 0, 'date': ''}
    
    @staticmethod
    def fetch_stock_news(stock_code, count=5):
        try:
            df = ak.stock_news_em(symbol=stock_code)
            if df.empty:
                return []
            
            news_list = []
            for _, row in df.head(count).iterrows():
                news_list.append({
                    'title': row.get('标题', ''),
                    'time': row.get('发布时间', ''),
                    'source': row.get('来源', '')
                })
            return news_list
        except Exception as e:
            print(f"获取股票 {stock_code} 新闻失败: {e}")
            return []
    
    @staticmethod
    def fetch_stock_announcement(stock_code, count=3):
        try:
            df = ak.stock_news_em(symbol=stock_code)
            if df.empty:
                return []
            
            news_list = []
            for _, row in df.head(count).iterrows():
                title = row.get('标题', '')
                if '公告' in title or '披露' in title or '报告' in title:
                    news_list.append({
                        'title': title,
                        'time': row.get('发布时间', ''),
                        'source': row.get('来源', '')
                    })
            return news_list
        except Exception as e:
            print(f"获取股票 {stock_code} 公告失败: {e}")
            return []
    
    @staticmethod
    def fetch_space_news(count=3):
        try:
            df = ak.news_hot_baidu()
            if df.empty:
                return []
            
            news_list = []
            keywords = ['SpaceX', '可回收火箭', '星舰', '商业航天', '火箭', '航天']
            for _, row in df.iterrows():
                title = row.get('title', '')
                if any(keyword in title for keyword in keywords):
                    news_list.append({
                        'title': title,
                        'time': row.get('time', ''),
                        'source': '百度热点'
                    })
                if len(news_list) >= count:
                    break
            return news_list
        except Exception as e:
            print(f"获取航天资讯失败: {e}")
            return []
    
    @staticmethod
    def fetch_semiconductor_news(count=3):
        try:
            df = ak.news_hot_baidu()
            if df.empty:
                return []
            
            news_list = []
            keywords = ['半导体', '芯片', '光刻机', '晶圆', 'AI芯片', '英伟达', '中芯国际']
            for _, row in df.iterrows():
                title = row.get('title', '')
                if any(keyword in title for keyword in keywords):
                    news_list.append({
                        'title': title,
                        'time': row.get('time', ''),
                        'source': '百度热点'
                    })
                if len(news_list) >= count:
                    break
            return news_list
        except Exception as e:
            print(f"获取半导体资讯失败: {e}")
            return []
    
    @staticmethod
    def fetch_gold_price():
        try:
            gold = yf.Ticker("GC=F")
            data = gold.history(period='1d', interval='1m')
            if not data.empty:
                price = data['Close'].iloc[-1]
                return round(price, 2)
        except Exception as e:
            print(f"获取金价失败: {e}")
        return None
    
    @staticmethod
    def fetch_oil_price():
        try:
            oil = yf.Ticker("CL=F")
            data = oil.history(period='1d', interval='1m')
            if not data.empty:
                price = data['Close'].iloc[-1]
                return round(price, 2)
        except Exception as e:
            print(f"获取油价失败: {e}")
        return None

def format_morning_report(stocks_info, stocks_news, stocks_announcements, space_news, semiconductor_news, gold_price, oil_price):
    today = datetime.now().strftime('%Y年%m月%d日')
    content_sections = []
    
    content_sections.append([f"📅 {today} 股市早报"])
    
    for stock_code, info in stocks_info.items():
        name = info.get('name', stock_code)
        price = info.get('price', 0)
        change = info.get('change', 0)
        
        change_str = f"📈 {change}%" if change >= 0 else f"📉 {change}%"
        content_sections.append([
            f"\n{'='*40}",
            f"🏢 {name} ({stock_code})",
            f"💰 当前价格: ¥{price:.2f}  {change_str}",
            f"📊 最高: ¥{info.get('high', 0):.2f} | 最低: ¥{info.get('low', 0):.2f}",
            "\n📋 公司公告:"
        ])
        
        announcements = stocks_announcements.get(stock_code, [])
        if announcements:
            for i, news in enumerate(announcements, 1):
                content_sections.append([
                    f"  {i}. {news.get('title', '')}",
                    f"     🕐 {news.get('time', '')} | 📰 {news.get('source', '')}"
                ])
        else:
            content_sections.append(["  暂无最新公告"])
        
        content_sections.append(["\n📰 最新资讯:"])
        news_list = stocks_news.get(stock_code, [])
        if news_list:
            for i, news in enumerate(news_list, 1):
                content_sections.append([
                    f"  {i}. {news.get('title', '')}",
                    f"     🕐 {news.get('time', '')} | 📰 {news.get('source', '')}"
                ])
        else:
            content_sections.append(["  暂无最新资讯"])
    
    if space_news:
        content_sections.append([
            f"\n{'='*40}",
            "🚀 商业航天资讯:"
        ])
        for i, news in enumerate(space_news, 1):
            content_sections.append([
                f"  {i}. {news.get('title', '')}",
                f"     🕐 {news.get('time', '')} | 📰 {news.get('source', '')}"
            ])
    
    if semiconductor_news:
        content_sections.append([
            f"\n{'='*40}",
            "💻 半导体资讯:"
        ])
        for i, news in enumerate(semiconductor_news, 1):
            content_sections.append([
                f"  {i}. {news.get('title', '')}",
                f"     🕐 {news.get('time', '')} | 📰 {news.get('source', '')}"
            ])
    
    content_sections.append([
        f"\n{'='*40}",
        "💎 黄金价格: $" + (str(gold_price) if gold_price else "--") + " / 盎司",
        "⛽ 原油价格: $" + (str(oil_price) if oil_price else "--") + " / 桶",
        "\n📝 数据来源: AkShare, Yahoo Finance",
        "⏰ 更新时间: " + datetime.now().strftime('%H:%M:%S')
    ])
    
    return content_sections

def format_afternoon_report(stocks_daily_data):
    today = datetime.now().strftime('%Y年%m月%d日')
    content_sections = []
    
    content_sections.append([f"📅 {today} 股市简报"])
    
    for stock_code, data in stocks_daily_data.items():
        name = data.get('name', stock_code)
        close = data.get('close', 0)
        change = data.get('change', 0)
        change_str = f"📈 {change}%" if change >= 0 else f"📉 {change}%"
        
        content_sections.append([
            f"\n{'='*40}",
            f"🏢 {name} ({stock_code})",
            f"💰 收盘价: ¥{close:.2f}  {change_str}",
            f"\n📊 今日行情:",
            f"  📈 开盘价: ¥{data.get('open', 0):.2f}",
            f"  📉 最高价: ¥{data.get('high', 0):.2f}",
            f"  📉 最低价: ¥{data.get('low', 0):.2f}",
            f"  📊 成交量: {data.get('volume', 0):,} 手",
            f"  💰 成交额: ¥{data.get('amount', 0):,}",
            f"\n📅 日期: {data.get('date', '')}"
        ])
    
    content_sections.append([
        f"\n{'='*40}",
        "📝 数据来源: AkShare",
        "⏰ 更新时间: " + datetime.now().strftime('%H:%M:%S')
    ])
    
    return content_sections

def send_morning_report(bot):
    print("="*50)
    print("开始生成早报...")
    print("="*50)
    
    stocks = ['603516', '603501']
    
    stocks_info = {}
    stocks_news = {}
    stocks_announcements = {}
    
    for stock in stocks:
        print(f"正在获取 {stock} 的信息...")
        stocks_info[stock] = DataFetcher.fetch_stock_info(stock)
        stocks_news[stock] = DataFetcher.fetch_stock_news(stock, 5)
        stocks_announcements[stock] = DataFetcher.fetch_stock_announcement(stock, 3)
    
    print("正在获取行业资讯...")
    space_news = DataFetcher.fetch_space_news(3)
    semiconductor_news = DataFetcher.fetch_semiconductor_news(3)
    
    print("正在获取金价油价...")
    gold_price = DataFetcher.fetch_gold_price()
    oil_price = DataFetcher.fetch_oil_price()
    
    content_sections = format_morning_report(stocks_info, stocks_news, stocks_announcements, space_news, semiconductor_news, gold_price, oil_price)
    
    today = datetime.now().strftime('%Y-%m-%d')
    title = f"🌅 {today} 股市早报"
    
    print("正在发送早报到飞书...")
    success = bot.send_rich_text(title, content_sections)
    
    if success:
        print("早报发送成功！")
    else:
        print("早报发送失败！")
    
    return success

def send_afternoon_report(bot):
    print("="*50)
    print("开始生成下午简报...")
    print("="*50)
    
    if not DataFetcher.is_trading_day():
        print("今天不是交易日，跳过下午简报推送")
        return False
    
    stocks = ['603516', '603501']
    
    stocks_daily_data = {}
    for stock in stocks:
        print(f"正在获取 {stock} 今日行情...")
        stocks_daily_data[stock] = DataFetcher.fetch_stock_daily_data(stock)
    
    content_sections = format_afternoon_report(stocks_daily_data)
    
    today = datetime.now().strftime('%Y-%m-%d')
    title = f"🌇 {today} 股市简报"
    
    print("正在发送下午简报至飞书...")
    success = bot.send_rich_text(title, content_sections)
    
    if success:
        print("下午简报发送成功！")
    else:
        print("下午简报发送失败！")
    
    return success

def main():
    print("="*60)
    print("股市资讯飞书机器人 - GitHub Actions版")
    print("="*60)
    
    webhook_url = os.environ.get('FEISHU_WEBHOOK_URL')
    secret = os.environ.get('FEISHU_SECRET', None)
    
    if not webhook_url:
        print("请设置 FEISHU_WEBHOOK_URL 环境变量！")
        sys.exit(1)
    
    bot = FeishuBot(webhook_url, secret)
    
    report_type = os.environ.get('REPORT_TYPE', 'morning')
    
    if report_type == 'morning':
        send_morning_report(bot)
    elif report_type == 'afternoon':
        send_afternoon_report(bot)
    else:
        print(f"未知报告类型: {report_type}")

if __name__ == '__main__':
    main()
