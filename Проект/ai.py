import json

from openai import OpenAI

from env import GROQ_API_KEY

client = OpenAI(
    api_key=GROQ_API_KEY,
    base_url="https://api.groq.com/openai/v1"
)


def find_relevant_text(text):
    keyword_groups = {
        "revenue": [
            "выручка",
            "доходы от реализации",
            "доходы от продажи",
            "операционный доход до резервов",
            "операционный доход",
            "чистый процентный доход",
            "чистый комиссионный доход"
        ],
        "net_income": [
            "чистая прибыль",
            "чистый убыток",
            "прибыль за год",
            "убыток за год",
            "прибыль за отчетный период",
            "прибыль за отчетный период",
            "операционный доход до резервов",
        ],
        "assets": [
            "итого активов",
            "итого активы",
            "всего активов",
            "активы"
        ],
        "equity": [
            "итого собственных средств",
            "итого собственного капитала",
            "собственные средства",
            "собственный капитал",
            "итого капитал"
        ],
        "cash_flow": [
            "чистые денежные средства, полученные от операционной деятельности",
            "чистые денежные средства от операционной деятельности",
            "денежные средства от операционной деятельности",
            "денежный поток от операционной деятельности",
            "поступления от операционной деятельности",
            "операционная деятельность"
        ],
        "capex": [
            "капитальные затраты",
            "капитальные вложения",
            "приобретение основных средств",
            "приобретение объектов основных средств",
            "приобретение основных средств и нематериальных активов"
        ]
    }

    text_lower = text.lower()
    selected = []
    limit = 12000

    for group, keywords in keyword_groups.items():
        candidates = []

        for keyword in keywords:
            start = 0

            while True:
                position = text_lower.find(keyword, start)

                if position == -1:
                    break

                left = max(0, position - 500)
                right = min(len(text), position + 1100)

                fragment = text[left:right]
                fragment_lower = fragment.lower()

                score = len(keyword)

                if "2025" in fragment and "2024" in fragment:
                    score += 100

                if "консолидирован" in fragment_lower:
                    score += 30

                if "итого" in fragment_lower:
                    score += 20

                candidates.append({
                    "start": left,
                    "end": right,
                    "text": fragment,
                    "score": score
                })

                start = position + len(keyword)

        if not candidates:
            continue

        candidates.sort(
            key=lambda item: item["score"],
            reverse=True
        )

        best = candidates[0]

        selected.append({
            "group": group,
            "text": best["text"],
            "start": best["start"],
            "score": best["score"]
        })

    selected.sort(key=lambda item: item["start"])

    result = []

    for fragment in selected:
        result.append(
            f"\n\n### {fragment['group']}\n"
            f"{fragment['text']}"
        )

    return "".join(result)[:limit]


def analyze_report(text):
    financial_text = find_relevant_text(text)

    if not financial_text:
        raise ValueError("Не удалось найти финансовые показатели в отчете")

    print("Размер исходного текста:", len(text))
    print("Размер выбранных фрагментов:", len(financial_text))
    print("\n========== ТЕКСТ ДЛЯ ИИ ==========\n")
    print(financial_text)
    print("\n========== КОНЕЦ ТЕКСТА ==========\n")
    response = client.chat.completions.create(
        model="openai/gpt-oss-120b",
        messages=[
            {
                "role": "system",
                "content": """
Ты специалист по анализу финансовой отчетности.

Извлекай показатели только из предоставленного документа.

Правила извлечения:
1. Извлекай показатели только из предоставленного документа.
2. Используй консолидированную финансовую отчетность группы,
   если она присутствует.
3. Не смешивай данные группы и отдельного юридического лица.
4. Для каждого показателя используй соответствующую финансовую форму:

   - revenue — консолидированный отчет о прибылях и убытках;
   - net_income — строка чистой прибыли или убытка
     в консолидированном отчете о прибылях и убытках;
   - total_assets — консолидированный бухгалтерский баланс;
   - equity — итоговая строка капитала в том же балансе;
   - operating_cash_flow — консолидированный отчет
     о движении денежных средств;
   - capital_expenditures — строка приобретения основных
     средств и нематериальных активов в отчете о движении
     денежных средств.

5. Не бери чистую прибыль из отчета об изменениях капитала,
   отчета о совокупном доходе или примечаний, если есть
   соответствующая строка в отчете о прибылях и убытках.
6. Не используй данные отдельных организаций вместо
   консолидированных данных группы.
7. Значения 2025 и 2024 годов должны соответствовать
   заголовкам именно той таблицы, из которой они извлечены.
8. Не используй числа из соседних строк.
9. Если нельзя однозначно связать значение с показателем
   и отчетным периодом, возвращай null.
10. Не придумывай и не рассчитывай значения самостоятельно.
11. Сохраняй исходные числовые значения, валюту и единицу измерения.
12. Для банков company_type = bank.
13. Для остальных компаний company_type = ordinary.
14. Возвращай только JSON.
"""
            },
            {
                "role": "user",
                "content": f"""
Извлеки финансовые показатели за два последних отчетных года.

Нужны:

- company_type: bank или ordinary
- periods: два отчетных года
- revenue: выручка
- net_income: чистая прибыль
- total_assets: итого активов
- equity: собственный капитал
- operating_cash_flow: денежный поток от операционной деятельности
- capital_expenditures: капитальные затраты
- free_cash_flow: свободный денежный поток, только если прямо указан в тексте

Для каждого денежного показателя верни массив из двух объектов.

Каждый объект должен содержать:
- value — исходное числовое значение;
- currency — ISO-код валюты;
- unit — единица измерения.

Допустимые значения unit:
- RUB — рубли;
- thousand — тысячи;
- million — миллионы;
- billion — миллиарды.

Если показатель отсутствует, укажи null.
Если единицу или валюту невозможно определить, укажи null.
Не рассчитывай свободный денежный поток самостоятельно.

Верни JSON следующего вида:

{{
    "company_type": "ordinary",
    "periods": ["2025", "2024"],
    "revenue": [
        {{"value": 3767768, "currency": "RUB", "unit": "million"}},
        {{"value": 4420565, "currency": "RUB", "unit": "million"}}
    ],
    "net_income": [null, null],
    "total_assets": [null, null],
    "equity": [null, null],
    "operating_cash_flow": [null, null],
    "capital_expenditures": [null, null],
    "free_cash_flow": [null, null]
}}

Текст отчетности:

{financial_text}
"""
            }
        ],
        response_format={"type": "json_object"}
    )

    return json.loads(response.choices[0].message.content)
