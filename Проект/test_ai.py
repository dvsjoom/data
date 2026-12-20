
from parser import extract_text
from ai import analyze_report
import json


text = extract_text("itogi_2025_aiready.pdf")

data = analyze_report(text)

print(json.dumps(data, ensure_ascii=False, indent=4))
