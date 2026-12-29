
import json
import re
import unicodedata
from pathlib import Path


def clean_text(text):

    text = unicodedata.normalize("NFC", text)

    # Remove null characters
    text = text.replace("\x00", "")

    # Remove unnecessary horizontal spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def clean_data():

    path = Path("processed/text.json")

    data = json.loads(path.read_text(encoding="utf-8"))

    cleaned_data = []
    empty_pages = []

    for record in data:

        text = clean_text(record["text"])

        if not text:
            empty_pages.append(record["page"])
            continue

        cleaned_data.append({
            **record,
            "text": text
        })

    if not cleaned_data:
        raise ValueError("No readable text found in PDF.")

    Path("processed/cleaned_text.json").write_text(
        json.dumps(cleaned_data, indent=2, ensure_ascii=False),
        encoding="utf-8"
    )

    print("Valid pages:", len(cleaned_data))
    print("Empty pages:", empty_pages)

    return cleaned_data


if __name__ == "__main__":
    clean_data()
