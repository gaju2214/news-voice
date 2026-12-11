"""Prepare Hindi / Marathi news text for the voice model."""
import re

from indic_numtowords import num2words

WORDS = {
    "hi": {"point": "दशमलव", "percent": "प्रतिशत", "rupees": "रुपये"},
    "mr": {"point": "दशांश", "percent": "टक्के", "rupees": "रुपये"},
}

DEVANAGARI_DIGITS = str.maketrans("०१२३४५६७८९", "0123456789")
NUMBER = r"\d+(?:,\d+)*(?:\.\d+)?"
SCALE = r"हजार|हज़ार|लाख|करोड़|करोड|कोटी|अरब|अब्ज"


def _integer(digits, lang):
    words = num2words(int(digits), lang=lang)
    if lang == "mr":
        words = words.replace("हज़ार", "हजार")
    return words


def _digit_by_digit(digits, lang):
    return " ".join(_integer(d, lang) for d in digits)


def _number(token, lang):
    whole, _, fraction = token.replace(",", "").partition(".")
    # Phone numbers, codes and the like are read one digit at a time.
    if len(whole) > 9 or (len(whole) > 1 and whole.startswith("0")):
        words = _digit_by_digit(whole, lang)
    else:
        words = _integer(whole, lang)
    if fraction:
        words += f" {WORDS[lang]['point']} {_digit_by_digit(fraction, lang)}"
    return words


def normalize(text, lang):
    """Replace digits, % and ₹ with words in the given language ('hi' or 'mr')."""
    text = text.translate(DEVANAGARI_DIGITS)
    # "₹5 करोड़" is spoken "पाँच करोड़ रुपये", so the currency moves to the end.
    text = re.sub(
        rf"₹\s*({NUMBER})(\s*(?:{SCALE}))?",
        lambda m: f"{m[1]}{m[2] or ''} {WORDS[lang]['rupees']}",
        text,
    )
    text = re.sub(r"\s*%", f" {WORDS[lang]['percent']}", text)
    return re.sub(NUMBER, lambda m: _number(m[0], lang), text)


def split_chunks(text, limit=150):
    """Split a script into pieces of at most `limit` characters, on sentence ends."""
    sentences = [s.strip() for s in re.split(r"(?<=[।.?!])\s+|\n+", text) if s.strip()]

    pieces = []
    for sentence in sentences:
        while len(sentence) > limit:
            cut = sentence.rfind(" ", 0, limit + 1)
            cut = cut if cut > 0 else limit
            pieces.append(sentence[:cut].strip())
            sentence = sentence[cut:].strip()
        pieces.append(sentence)

    chunks = []
    for piece in pieces:
        if chunks and len(chunks[-1]) + 1 + len(piece) <= limit:
            chunks[-1] += " " + piece
        else:
            chunks.append(piece)
    return chunks
