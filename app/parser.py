import fitz
import hashlib
import re


def read_pdf(path):
    doc = fitz.open(path)

    text = ""

    for page in doc:
        text += page.get_text()

    return text


def generate_hash(text):
    return hashlib.sha256(text.encode()).hexdigest()


def parse_sections(text):
    """
    Parses sections like:
    1. Device Overview
    1.1 Intended Use
    1.2 Contraindications
    2. Physical Specifications
    """

    lines = text.split("\n")

    sections = []

    current_heading = None
    current_body = []

    pattern = r'^(\d+(\.\d+)*)\s+(.*)$'

    for line in lines:

        line = line.strip()

        if not line:
            continue

        if re.match(pattern, line):

            if current_heading:

                sections.append({
                    "heading": current_heading,
                    "body": "\n".join(current_body).strip(),
                    "level": current_heading.count(".") + 1
                })

            current_heading = line
            current_body = []

        else:
            current_body.append(line)

    if current_heading:

        sections.append({
            "heading": current_heading,
            "body": "\n".join(current_body).strip(),
            "level": current_heading.count(".") + 1
        })

    return sections