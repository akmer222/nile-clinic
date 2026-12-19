import re
import unicodedata

# zero-width characters, direction marks, soft hyphen, BOM, Arabic tatweel
HIDDEN = re.compile("[\u200b-\u200f\u202a-\u202e\u2060-\u2064\u2066-\u2069\ufeff\u00ad\u0640]")
ARABIC_DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)  # turns Arabic presentation forms back into normal letters
    text = HIDDEN.sub("", text)
    text = text.translate(ARABIC_DIGITS)  # so a price is always 450, never ٤٥٠
    text = re.sub(r"[ \t]+", " ", text)
    text = re.sub(r" ?\n ?", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()