import html
import io
import re
import zipfile
from pathlib import Path

import requests


def test_moex_reports():
    url = "https://iss.moex.com/iss/cci/info/companies.json"

    response = requests.get(
        url,
        params={"q": "Сбербанк"},
        verify=False,
        timeout=30
    )

    print("Статус:", response.status_code)
    print("Маркер доступа:", response.headers.get("X-MicexPassport-Marker"))

    if response.status_code == 200:
        print(response.text[:2000])
    else:
        print("Нет доступа к сервису.")


def search_interfax_company(name):
    url = "https://www.e-disclosure.ru/poisk-po-kompaniyam"

    response = requests.get(
        url,
        params={"query": name},
        headers={
            "User-Agent": "Mozilla/5.0 (Linux; Android 16; Pixel 10) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 Mobile Safari/537.36",
            "Cookie": "spid=1797342000862_127f2caec88f05ea4d5edaa9e8a4d540_2sn56bqtpm3ew9vb; spsc=1797773847777_c3e7385dd2441371137dac1af40ca26d_PIgPxIvJQzwEUMMKhS6xkqVadmOrP9UVDC4dfGyT.tQHVAinfre0-zMMcCubsOlUZ; spjs=1797773847777_60b03e48711afca1f3b92ccb0d86b976_Xv59.4.ou9IblR2C2B3W4zgI8syRKMjNxiDHjKsbNdwDnInnfsJZSf0zqjDWtGUKOWTJkXUabrHSRodjIn3EPQ; .AspNetCore.Antiforgery.tl_-DOxheG0=CfDJ8Ab8hB9k6-lJmuxXttFJ9484KOHFmJ8U-AoRcFvRJgga1iF05l6sayJLtZMQRmh_f9BNQSe_pbPzbzIBmEpUNMOPBiHLSYKDFSbMjniZCbxwz3gAXhSz5JR0UOuBptZPqCwSSPnD_47QbzvWxyI8Abk"},
        verify=False,
        timeout=30
    )

    response.raise_for_status()

    page = response.text
    pattern = (
        r'<a[^>]+href=["\']([^"\']*portal/company\.aspx\?id=\d+[^"\']*)["\']'
        r'[^>]*>(.*?)</a>'
    )

    matches = re.findall(pattern, page, re.IGNORECASE | re.DOTALL)

    companies = []

    for link, company_name in matches:
        company_name = re.sub(r"<[^>]+>", "", company_name)
        company_name = html.unescape(company_name).strip()

        if not company_name:
            continue

        if link.startswith("/"):
            link = "https://www.e-disclosure.ru" + link

        if not link.startswith("http"):
            continue

        item = {
            "name": company_name,
            "url": link
        }

        if item not in companies:
            companies.append(item)
    print("Найдено компаний:", len(companies))
    return companies


def download_report(url, company, year):
    reports_dir = Path("reports")
    reports_dir.mkdir(exist_ok=True)

    safe_company = re.sub(r'[\\/:*?"<>|]', "_", company)
    response = requests.get(url, verify=False, timeout=60)
    response.raise_for_status()

    content = response.content
    pdf_files = []

    if content.startswith(b"%PDF"):
        file_path = reports_dir / f"{safe_company}_{year}.pdf"
        file_path.write_bytes(content)
        pdf_files.append(str(file_path))

    elif zipfile.is_zipfile(io.BytesIO(content)):
        archive_path = reports_dir / f"{safe_company}_{year}.zip"
        archive_path.write_bytes(content)

        with zipfile.ZipFile(io.BytesIO(content), "r") as archive:
            for item in archive.infolist():
                if item.filename.lower().endswith(".pdf"):
                    filename = Path(item.filename).name

                    if not filename:
                        continue

                    file_path = reports_dir / filename
                    file_path.write_bytes(archive.read(item.filename))
                    pdf_files.append(str(file_path))

    else:
        print("Полученный файл не является PDF или ZIP-архивом.")
        return None

    if not pdf_files:
        print("В архиве не найдены PDF-файлы.")
        return None

    print("\nЗагруженные документы:")
    for file_path in pdf_files:
        print(file_path)

    return pdf_files


if __name__ == "__main__":
    test_moex_reports()
