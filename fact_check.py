import aiohttp
import json

async def check_fact(claim: str):
    # Используем Wikipedia API для простоты
    search_url = "https://ru.wikipedia.org/w/api.php"
    
    params = {
        "action": "query",
        "list": "search",
        "srsearch": claim,
        "format": "json",
        "utf8": 1
    }
    
    async with aiohttp.ClientSession() as session:
        async with session.get(search_url, params=params) as response:
            data = await response.json()
            
            if data["query"]["search"]:
                title = data["query"]["search"][0]["title"]
                return f"🔍 **Нашёл информацию!**\n\nВот что говорит Википедия:\n[{title}](https://ru.wikipedia.org/wiki/{title.replace(' ', '_')})"
            else:
                return "🤔 Не могу найти точную информацию. Возможно, это миф или малоизвестный факт."