from parser import extract_text
from ai import analyze_report
import json

text = extract_text("report.pdf")
for keyword in ["активы", "капитал", "собственные средства"]:
    print("\n" + "=" * 70)
    print("ПОИСК:", keyword)

    position = 0
    count = 0

    while count < 10:
        position = text.lower().find(keyword, position)

        if position == -1:
            break

        print(text[max(0, position - 200):position + 500])

        position += len(keyword)
        count += 1
keywords = [
    "Итого активы",
    "Итого собственные средства",
    "Итого капитал",
    "Всего активов",
    "Собственный капитал",
    "Капитал и резервы"
]

for keyword in keywords:
    position = 0

    while True:
        position = text.lower().find(keyword.lower(), position)

        if position == -1:
            break

        print("\n" + "=" * 70)
        print("НАЙДЕНО:", keyword)
        print(text[max(0, position - 500):position + 1200])

        position += len(keyword)
data = analyze_report(text)

print(json.dumps(data, ensure_ascii=False, indent=4))