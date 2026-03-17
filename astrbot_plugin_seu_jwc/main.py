from astrbot.api.event import filter, AstrMessageEvent, MessageEventResult
from astrbot.api.star import Context, Star, register
from astrbot.api import logger
from astrbot.api import AstrBotConfig

import asyncio
import aiohttp
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
from typing import List, Dict

async def fetch_html(url: str) -> str:
    """异步获取网页HTML内容"""
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
    }
    timeout = aiohttp.ClientTimeout(total=10)
    try:
        async with aiohttp.ClientSession(timeout=timeout, headers=headers) as session:
            async with session.get(url) as resp:
                resp.raise_for_status()
                return await resp.text(encoding='utf-8')
    except Exception as e:
        print(f"请求失败: {e}")
        return ""

def parse_articles(html: str) -> List[Dict[str, str]]:
    """
    从HTML中解析文章标题和发布日期
    返回格式：[{"title": "xxx", "date": "2026-03-16"}, ...]
    """
    soup = BeautifulSoup(html, 'html.parser')
    articles = []
    # 修正：直接选择 table.main 下的所有 tr，忽略可能的 tbody
    rows = soup.select('table.main tr')
    for row in rows:
        cells = row.find_all('td', class_='main')
        if len(cells) >= 2:
            # 标题单元格（第一个td.main）
            title_cell = cells[0]
            a_tag = title_cell.find('a', href=True)
            if not a_tag:
                continue
            title = a_tag.get_text(strip=True)
            if not title:
                continue

            # 日期单元格（第二个td.main）
            date_cell = cells[1]
            # 尝试直接获取文本，因为日期可能包裹在div内或直接是文本
            date_text = date_cell.get_text(strip=True)
            # 验证并标准化日期格式（假设格式为 YYYY-MM-DD）
            try:
                # 简单验证：长度10且格式正确
                if len(date_text) == 10:
                    datetime.strptime(date_text, '%Y-%m-%d')
                else:
                    # 如果文本包含其他字符，尝试提取前10个字符（可能带有尾部空格）
                    date_text = date_text[:10]
                    datetime.strptime(date_text, '%Y-%m-%d')
            except (ValueError, TypeError):
                continue   # 日期无效则跳过该条目

            articles.append({'title': title, 'date': date_text})
    return articles

def filter_by_days(articles: List[Dict], days: int) -> List[Dict]:
    """筛选出在指定天数内发布的文章（基于当前日期）"""
    if days <= 0:
        return []
    today = datetime.today().date()
    cutoff = today - timedelta(days=days)
    result = []
    for art in articles:
        try:
            art_date = datetime.strptime(art['date'], '%Y-%m-%d').date()
            if art_date >= cutoff:
                result.append(art)
        except (ValueError, KeyError):
            continue
    return result

async def get_articles(url: str) -> List[Dict[str, str]]:
    """
    获取指定页面的所有文章信息（标题+日期）
    :param url: 目标网页URL
    :return: 文章信息列表，失败时返回空列表
    """
    html = await fetch_html(url)
    if not html:
        return []
    return parse_articles(html)

async def get_recent_article_titles(url: str, days: int = 5) -> List[str]:
    """
    获取指定天数内发布的文章标题列表
    :param url: 目标网页URL
    :param days: 筛选天数（默认5天）
    :return: 文章标题列表
    """
    articles = await get_articles(url)
    recent = filter_by_days(articles, days)
    return [art['title'] for art in recent]






@register("seu_jwc","cyh-x","一个获取东南大学教务处相关信息的插件","1.0.0")
class MyPlugin(Star):
    def __init__(self, context: Context, config: AstrBotConfig):
        super().__init__(context)
        self.config=config

    async def initialize(self):
        """可选择实现异步的插件初始化方法，当实例化该插件类之后会自动调用该方法。"""

    # 注册指令的装饰器。指令名为 lecture。获取文化素质讲座信息
    @filter.command("lecture")
    async def lecture(self, event: AstrMessageEvent,a:int=5):
        """获取文化素质讲座信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/cbxx/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的文化素质讲座信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容

    @filter.command("jwxx")
    async def information(self, event: AstrMessageEvent,a:int=5):
        """获取教务信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/jwxx/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容

    @filter.command("sjjx")
    async def practical_teaching(self, event: AstrMessageEvent,a:int=5):
        """获取实践教学信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/sjjx/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容
    
    @filter.command("zxdt")
    async def campus_news(self, event: AstrMessageEvent,a:int=5):
        """获取最新动态""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/zxdt/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容
    
    @filter.command("jxyj")
    async def teaching_reseach(self, event: AstrMessageEvent,a:int=5):
        """获取教学研究""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/jxyj/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容
    
    @filter.command_group("gjjl")
    def gjjl(self):
        pass
    @gjjl.command("lhpy")
    async def gjjl_lhpy(self, event: AstrMessageEvent,a:int=5):
        """获取国际交流的联合培养信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/gj/24752/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容
    @gjjl.command("xqjl")
    async def gjjl_xqjl(self, event: AstrMessageEvent,a:int=5):
        """获取国际交流的学期交流信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/gj/24753/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容
    @gjjl.command("dqjl")
    async def gjjl_dqjl(self, event: AstrMessageEvent,a:int=5):
        """获取国际交流的短期交流信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/gj/24754/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容
    @gjjl.command("xmzz")
    async def gjjl_xmzz(self, event: AstrMessageEvent,a:int=5):
        """获取国际交流的项目资助信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/gj/247551/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容
    @gjjl.command("xjhd")
    async def gjjl_xjhd(self, event: AstrMessageEvent,a:int=5):
        """获取国际交流的宣讲活动信息""" # 这是 handler 的描述
        titles=await get_recent_article_titles("https://jwc.seu.edu.cn/gj/24756/list.htm",a) # type: ignore
        message_str=[f"{i}. {title}" for i, title in enumerate(titles, 1)]
        logger.info(f"获取{a}天以内的教务信息")
        yield event.plain_result(f"共找到{a}天以内的 {len(titles)} 篇文章：\n{message_str}")# 发送标题总数以及标题内容

    async def terminate(self):
        """可选择实现异步的插件销毁方法，当插件被卸载/停用时会调用。"""