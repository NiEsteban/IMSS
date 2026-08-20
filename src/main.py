import requests
from bs4 import BeautifulSoup
import csv
import time
import random
from datetime import datetime

CATEGORIES = {
    1: "Alergia e Inmunología", 2: "Analgesia y Anestesia", 3: "Angiología",
    4: "Cardiología", 5: "Cirugía General", 6: "Cirugía Maxilofacial",
    7: "Cirugía Plástica", 8: "Dermatología", 9: "Endocrinología",
    10: "Enfermedades Lisosomales", 11: "Enfermería", 12: "Gastroenterología",
    13: "Genética", 14: "Geriatría", 15: "Gineco Obstetricia",
    16: "Hematología", 17: "Infectología", 18: "Medicina Familiar",
    19: "Medicina Física y Rehabilitación", 20: "Medicina Interna",
    21: "Nefrología", 22: "Neumología", 23: "Neurocirugía",
    24: "Neurología", 25: "Nutriología", 26: "Oftalmología",
    27: "Oncología", 28: "Otorrinolaringología", 29: "Pediatría",
    30: "Psiquiatría", 31: "Reumatología", 32: "Transplantes",
    33: "Traumatología y Ortopedia", 34: "Urgencias Médico Quirúrgicas", 35: "Urología"
}

BASE_URL = "https://www.imss.gob.mx/guias_practicaclinica?field_categoria_gs_value={}"
HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) Chrome/124.0.0.0 Safari/537.36"}

results = []
scrape_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

for cat_id, cat_name in CATEGORIES.items():
    url = BASE_URL.format(cat_id)
    print(f"\n[{cat_id}/35] {cat_name} — {url}")

    try:
        response = requests.get(url, headers=HEADERS, timeout=30)
        print(f"  Status: {response.status_code}")
    except Exception as e:
        print(f"  ❌ Failed: {e}")
        continue

    soup = BeautifulSoup(response.text, "html.parser")

    for item in soup.select("div.view-content li"):
        title_tag  = item.select_one("a[href*='/node/']")
        pdfs       = [a["href"] for a in item.select("a[href$='.pdf']")]
        pdf_names  = [a.get_text(strip=True) for a in item.select("a[href$='.pdf']")]

        if not title_tag:
            continue

        title    = title_tag.get_text(strip=True)
        node_url = "https://www.imss.gob.mx" + title_tag["href"] if title_tag["href"].startswith("/") else title_tag["href"]

        # Extract IMSS code from title e.g. "IMSS-041-08"
        import re
        code_match = re.search(r"(IMSS-\d+-\d+|SS \d+-\d+)", title)
        code = code_match.group(0) if code_match else ""

        # Extract year from PDF filename e.g. "806GER.pdf" → code, or from IMSS code
        year_match = re.search(r"-(\d{2})$", code)
        year = "20" + year_match.group(1) if year_match else ""

        row = {
            "imss_code":    code,
            "title":        title,
            "category_id":  cat_id,
            "category":     cat_name,
            "year":         year,
            "node_url":     node_url,
            "ger_pdf":      pdfs[0] if len(pdfs) > 0 else "",
            "ger_label":    pdf_names[0] if len(pdf_names) > 0 else "",
            "grr_pdf":      pdfs[1] if len(pdfs) > 1 else "",
            "grr_label":    pdf_names[1] if len(pdf_names) > 1 else "",
            "total_pdfs":   len(pdfs),
            "institution":  "IMSS",
            "country":      "México",
            "source_url":   url,
            "scraped_at":   scrape_time,
        }
        results.append(row)
        print(f"  ✅ {code or '?':15} {title[:60]}")

    # Random sleep 2–5s between pages to avoid rate limiting
    sleep_time = random.uniform(2, 5)
    print(f"  💤 Sleeping {sleep_time:.1f}s...")
    time.sleep(sleep_time)

# Save CSV
filename = f"imss_guidelines_{datetime.now().strftime('%Y%m%d_%H%M')}.csv"
with open(filename, "w", newline="", encoding="utf-8") as f:
    fieldnames = ["imss_code","title","category_id","category","year","node_url",
                  "ger_pdf","ger_label","grr_pdf","grr_label","total_pdfs",
                  "institution","country","source_url","scraped_at"]
    writer = csv.DictWriter(f, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)

print(f"\n{'='*60}")
print(f"✅  {len(results)} guidelines scraped across {len(CATEGORIES)} specialties")
print(f"📄  Saved to: {filename}")
print(f"🕐  Scraped at: {scrape_time}")