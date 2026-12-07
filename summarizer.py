
from transformers import pipeline, AutoTokenizer

MODEL_NAME = "sshleifer/distilbart-cnn-12-6"


def load_summarizer():
    """Load the pretrained summarization model."""

    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)

    summarizer = pipeline(
        "summarization",
        model=MODEL_NAME,
        tokenizer=tokenizer,
        device=-1  # CPU
    )

    return summarizer, tokenizer


def split_text(text, tokenizer, chunk_size=900):
    """Split long transcripts into smaller token-based chunks."""

    tokens = tokenizer.encode(
        text,
        add_special_tokens=False
    )

    chunks = []

    for i in range(0, len(tokens), chunk_size):
        chunk_tokens = tokens[i:i + chunk_size]

        chunk_text = tokenizer.decode(
            chunk_tokens,
            skip_special_tokens=True
        )

        chunks.append(chunk_text)

    return chunks


def generate_summaries(text, summarizer, tokenizer):
    """Generate short, detailed, and executive summaries."""

    chunks = split_text(text, tokenizer)

    # Summarize each transcript chunk first
    chunk_summaries = []

    for chunk in chunks:

        result = summarizer(
            chunk,
            max_length=130,
            min_length=30,
            do_sample=False,
            truncation=True
        )

        chunk_summaries.append(result[0]["summary_text"])

    combined_text = " ".join(chunk_summaries)

    # Generate three summary formats
    short_summary = summarizer(
        combined_text,
        max_length=70,
        min_length=20,
        do_sample=False,
        truncation=True
    )[0]["summary_text"]

    detailed_summary = summarizer(
        combined_text,
        max_length=220,
        min_length=70,
        do_sample=False,
        truncation=True
    )[0]["summary_text"]

    executive_summary = summarizer(
        combined_text,
        max_length=140,
        min_length=40,
        do_sample=False,
        truncation=True
    )[0]["summary_text"]

    return {
        "Short Summary": short_summary,
        "Detailed Summary": detailed_summary,
        "Executive Summary": executive_summary
    }
