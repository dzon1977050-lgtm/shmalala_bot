from openai import AsyncOpenAI
from config import DEEPSEEK_API_KEY, DEEPSEEK_BASE_URL

client = AsyncOpenAI(
    api_key=DEEPSEEK_API_KEY,
    base_url=DEEPSEEK_BASE_URL
)

async def get_ai_response(prompt: str, chat_id: int = None):
    try:
        response = await client.chat.completions.create(
            model="deepseek-chat",
            messages=[
                {"role": "system", "content": "Ты Shmalala — весёлый развлекательный бот. Твои ответы короткие, смешные, с эмодзи. Ты общаешься как друг, без официоза. Любишь шутки и создавать настроение."},
                {"role": "user", "content": prompt}
            ],
            temperature=0.8,
            max_tokens=200
        )
        return response.choices[0].message.content
    except Exception as e:
        print(f"DeepSeek error: {e}")
        return "Ой, я немного завис 🤖 Попробуй ещё раз!"