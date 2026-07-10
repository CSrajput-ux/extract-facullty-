import csv
import json
import re
import urllib.request
from pathlib import Path

USER_AGENT = (
    "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36"
)

ROOT = Path(__file__).resolve().parent
JS_URL = "https://mujstella.in/assets/index-D_eN18tt.js"
OUTPUT_JSON = ROOT / "faculty_data.json"
OUTPUT_CSV = ROOT / "faculty_data.csv"


def fetch_bundle(url: str) -> str:
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "text/javascript,application/javascript,*/*;q=0.8",
            "Referer": "https://mujstella.in/",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as response:
        return response.read().decode("utf-8", errors="ignore")


def extract_faculty_data(js_text: str):
    match = re.search(r"JSON\.parse\('((?:\\.|[^'])*)'\)", js_text)
    if not match:
        raise RuntimeError("Faculty data not found in JS bundle")

    payload = match.group(1)
    return json.loads(payload)


def save_json(data, path: Path) -> None:
    with path.open("w", encoding="utf-8") as fh:
        json.dump(data, fh, ensure_ascii=False, indent=2)
        fh.write("\n")


def save_csv(data, path: Path) -> None:
    if not data:
        return

    fieldnames = [
        "name",
        "designation",
        "department",
        "photo_url",
        "detail_url",
        "email",
        "phone",
        "linkedin",
    ]
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        for row in data:
            writer.writerow({field: row.get(field, "") for field in fieldnames})


def main() -> None:
    js_text = fetch_bundle(JS_URL)
    faculty_data = extract_faculty_data(js_text)
    save_json(faculty_data, OUTPUT_JSON)
    save_csv(faculty_data, OUTPUT_CSV)
    print(f"Extracted {len(faculty_data)} faculty records")
    print(f"Saved JSON: {OUTPUT_JSON}")
    print(f"Saved CSV: {OUTPUT_CSV}")
    if faculty_data:
        print("First record:")
        print(json.dumps(faculty_data[0], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
