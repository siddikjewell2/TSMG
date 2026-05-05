BIJOY_MAP = {
    "K": "ক", "v": "া", "w": "ি", "e": "ু", "g": "গ",
    "b": "ব", "A": "অ", "m": "ম", "x": "ং", "c": "চ",
    "d": "দ", "f": "ফ", "h": "হ", "j": "জ", "l": "ল",
    "n": "ন", "p": "প", "q": "ক", "r": "র", "s": "স",
    "t": "ত", "u": "উ", "y": "য", "z": "য"
}


def bijoy_to_unicode(text: str) -> str:
    if not text:
        return text
    
    result = ""
    for ch in text:
        result += BIJOY_MAP.get(ch, ch)
    return result