import re
from pypdf import PdfReader

LEGAL_KEYWORDS = [
    "breach", "contract", "arbitration", "damages", "injunction",
    "termination", "negligence", "liability", "indemnity",
    "default", "notice", "settlement",
]

MONTHS = (
    "January|February|March|April|May|June|July|August|"
    "September|October|November|December"
)


def extract_text_from_pdf(uploaded_file):
    reader = PdfReader(uploaded_file)
    pages = []
    for page in reader.pages:
        pages.append(page.extract_text() or "")
    return "\n".join(pages)


def extract_monetary_amounts(text):
    patterns = [
        # PKR 100,000,000 / Rs. 25,000,000 / PKR 15 million
        r"(?:PKR|Rs\.?)\s?[\d,]+(?:\.\d+)?\s?(?:million|billion|M|Bn)?",
        # 5 million rupees / 100 million rupees
        r"\d[\d,]*(?:\.\d+)?\s?(?:million|billion)\s+rupees",
        # one hundred million rupees (words)
        r"(?:one|two|three|four|five|six|seven|eight|nine|ten|"
        r"twenty|thirty|forty|fifty|hundred)(?:\s+(?:one|two|three|four|"
        r"five|six|seven|eight|nine|ten|twenty|thirty|forty|fifty|hundred))*"
        r"\s+(?:million|billion)\s+rupees",
    ]
    found = []
    for p in patterns:
        found += re.findall(p, text, flags=re.IGNORECASE)
    # duplicates hatao, order barkarar rakho
    return list(dict.fromkeys(m.strip() for m in found))


def extract_dates(text):
    pattern = (
        r"\b(?:\d{1,2}[-/]\d{1,2}[-/]\d{2,4}"
        rf"|(?:{MONTHS})\s\d{{1,2}},?\s\d{{4}}"
        rf"|\d{{1,2}}\s(?:{MONTHS}),?\s\d{{4}})\b"
    )
    return list(dict.fromkeys(re.findall(pattern, text, flags=re.IGNORECASE)))


def detect_dispute_keywords(text):
    lowered = text.lower()
    return [k for k in LEGAL_KEYWORDS if k in lowered]


def analyze_document(uploaded_file):
    text = extract_text_from_pdf(uploaded_file)
    return {
        "text": text,
        "word_count": len(text.split()),
        "amounts": extract_monetary_amounts(text),
        "dates": extract_dates(text),
        "keywords": detect_dispute_keywords(text),
    }