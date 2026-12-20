
import json

from openai import OpenAI
from API import GROQ_API_KEY


client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


def analyze_report(text):

    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": """
Ты специалист по анализу финансовой отчетности.

Твоя задача — извлекать финансовые показатели из предоставленного документа.

Правила:
1. Используй только информацию из документа.
2. Не придумывай и не рассчитывай отсутствующие показатели.
3. Сохраняй порядок годов: сначала последний год, затем предыдущий.
4. Все денежные показатели переводи в миллиарды рублей.
5. Если показатель отсутствует, указывай null.
6. Возвращай только JSON.
"""
            },
            {
                "role": "user",
                "content": f"""
Проанализируй финансовую отчетность и извлеки показатели
за последний и предыдущий отчетные годы.

Нужны следующие показатели:

1. company_type — тип компании:
   "bank" — банк,
   "ordinary" — обычная компания.

2. periods — два отчетных года.

3. revenue — выручка.

4. net_income — чистая прибыль.

5. total_assets — итого активов.

6. equity — собственный капитал.

7. operating_cash_flow — денежный поток от операционной деятельности.

8. capital_expenditures — капитальные затраты.

9. free_cash_flow — свободный денежный поток, только если он прямо указан в отчете.

Если свободный денежный поток не указан, оставь null.
Не рассчитывай его самостоятельно.

Все денежные показатели должны быть в миллиардах рублей.

Верни JSON следующего вида:

{{
    "company_type": "bank",
    "periods": ["2025", "2024"],
    "currency": "RUB",
    "unit": "billion",
    "revenue": [null, null],
    "net_income": [null, null],
    "total_assets": [null, null],
    "equity": [null, null],
    "operating_cash_flow": [null, null],
    "capital_expenditures": [null, null],
    "free_cash_flow": [null, null]
}}

Текст отчетности:

{text}
"""
            }
        ],
        response_format={"type": "json_object"}
    )

    result = response.choices[0].message.content

    return json.loads(result)
