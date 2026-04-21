import re

def clean_response(text: str) -> str:
    
    text = re.sub(r"[^\w\s.,!?-]", "", text)

    
    text = re.sub(r"#\w+", "", text)

    
    text = re.sub(r"^\s*[\-\*\d]+\.\s*", "", text, flags=re.MULTILINE)

    
    sentences = re.split(r"(?<=[.!?])\s+", text.strip())

    
    sentences = sentences[:5]

    
    filtered = []
    for s in sentences:
        if any(x in s.lower() for x in ["good luck", "wish you", "you can do it", "keep going"]):
            continue
        filtered.append(s)

    
    cleaned = " ".join(filtered).strip()

    return cleaned
