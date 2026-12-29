
import fitz
import pdfplumber
import json
from pathlib import Path


def extract_pdf(pdf_path="data/document.pdf"):

    output = Path("processed")
    image_dir = output / "images"
    table_dir = output / "tables"

    image_dir.mkdir(parents=True, exist_ok=True)
    table_dir.mkdir(parents=True, exist_ok=True)

    text_data = []
    image_data = []
    table_data = []

    # Extract text and embedded images
    with fitz.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf, start=1):

            text_data.append({
                "source": Path(pdf_path).name,
                "page": page_number,
                "text": page.get_text(sort=True)
            })

            for i, image in enumerate(page.get_images(full=True)):

                xref = image[0]
                extracted = pdf.extract_image(xref)

                filename = (
                    f"page_{page_number}_image_{i+1}"
                    f".{extracted['ext']}"
                )

                image_path = image_dir / filename
                image_path.write_bytes(extracted["image"])

                image_data.append({
                    "image": filename,
                    "page": page_number,
                    "path": str(image_path),
                    "meaning": None
                })

    # Extract tables
    with pdfplumber.open(pdf_path) as pdf:

        for page_number, page in enumerate(pdf.pages, start=1):

            tables = page.extract_tables()

            for i, table in enumerate(tables):

                record = {
                    "source": Path(pdf_path).name,
                    "page": page_number,
                    "table_id": f"page_{page_number}_table_{i+1}",
                    "data": table
                }

                table_data.append(record)

                path = table_dir / f"{record['table_id']}.json"

                path.write_text(
                    json.dumps(record, indent=2),
                    encoding="utf-8"
                )

    for filename, records in [
        ("text.json", text_data),
        ("images.json", image_data),
        ("tables.json", table_data)
    ]:
        (output / filename).write_text(
            json.dumps(records, indent=2, ensure_ascii=False),
            encoding="utf-8"
        )

    print("Pages extracted:", len(text_data))
    print("Images extracted:", len(image_data))
    print("Tables extracted:", len(table_data))

    return text_data


if __name__ == "__main__":
    extract_pdf()
