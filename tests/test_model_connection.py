"""連線測試：直接連線真實模型，送一句很短的話，確認金鑰、網路和模型名稱都正確。

這是第一個要過的測試。它會真的呼叫模型，所以需要 .env 裡的金鑰，也會花一點點錢（Haiku 很便宜）。
"""

from langchain.chat_models import init_chat_model

from research_case.config import MODEL, has_credentials


def test_real_model_replies_to_a_short_message():
    assert has_credentials(), (
        "找不到金鑰：請到專案根目錄的 .env 填上 ANTHROPIC_API_KEY 或 ANTHROPIC_AUTH_TOKEN（見 SETUP.md 第 3 節）"
    )

    model = init_chat_model(MODEL)
    reply = model.invoke("請只回覆一個字：好").text

    print(f"\n模型 {MODEL} 回覆：{reply}")
    assert reply.strip()
