import nltk

# Ensure the tokenizers are available
try:
    nltk.data.find('tokenizers/punkt_tab')
except LookupError:
    nltk.download('punkt_tab')
    nltk.download('punkt')

def segment_text(narrative_text: str) -> list[str]:
    """
    Splits the given narrative text block into logical scenes.
    As a baseline, it tokenizes the text into sentences using NLTK.
    """
    if not narrative_text or not narrative_text.strip():
        return []
    sentences = nltk.tokenize.sent_tokenize(narrative_text)
    # Filter out empty sentences or ones that are too short (e.g., just punctuation)
    return [s.strip() for s in sentences if len(s.strip()) > 3]
