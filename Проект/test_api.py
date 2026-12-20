
import json

from openai import OpenAI
from API import GROQ_API_KEY
from parser import extract_text


client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


# Читаем AI Ready отчет
text = extract_text("itogi_2025_aiready.pdf")

print("Размер отчета:", len(text))


# Выделяем раздел с финансовыми показателями
start_keyword = "Финансовая результативность"
end_keyword = "Анализ структуры активов"

start = text.find(start_keyword)

if start == -1:
    raise ValueError("Не найден раздел с финансовыми показателями")

end = text.find(end_keyword, start)

if end == -1:
    raise ValueError("Не найден конец финансового раздела")

financial_text = text[start:end]

print("Размер финансового раздела:", len(financial_text))


# Отправляем данные в ИИ
response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {
            "role": "system",
            "content": """
            Ты специалист по финансовой отчетности.
            Извлекай показатели только из предоставленного документа.
            Не придумывай значения.
            Сохраняй порядок годов.
            Возвращай только JSON.
            """
        },
        {
            "role": "user",
            "content": f"""
            Извлеки показатели Сбербанка за 2025 и 2024 годы:

            1. total_assets — Итого активов.
            2. equity — Итого собственных средств.
            3. net_income — Чистая прибыль.

            Все значения указаны в миллиардах рублей.

            Верни JSON следующего вида:

            {{
                "company": "Сбербанк",
                "periods": ["2025", "2024"],
                "currency": "RUB",
                "unit": "billion",
                "total_assets": [null, null],
                "equity": [null, null],
                "net_income": [null, null]
            }}

            Текст отчетности:

            {financial_text}
            """
        }
    ],
    response_format={"type": "json_object"}
)


result = response.choices[0].message.content

data = json.loads(result)

print("\nРезультат анализа:")
print(json.dumps(data, ensure_ascii=False, indent=4))
