
import yake


def extract_topics(text, max_topics=10):

    if not text or not text.strip():
        return []

    # Initialize YAKE keyword extractor
    keyword_extractor = yake.KeywordExtractor(
        lan="en",
        n=3,
        dedupLim=0.7,
        top=max_topics
    )

    # Extract keywords and their scores
    keywords = keyword_extractor.extract_keywords(text)

    return keywords
