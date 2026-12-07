# AI Video Summarizer

A Streamlit-based application that turns uploaded videos into
transcripts, timestamped transcripts, extracted topics, and AI-generated
summaries.

The application uses **OpenAI Whisper** for speech recognition, **YAKE**
for keyword and topic extraction, and a **Transformer summarization
model** for generating summaries.

## Features

### Video and audio processing

-   Upload videos in MP4, MOV, AVI, or MKV format.
-   Preview the uploaded video in the app.
-   Extract audio and convert it to 16 kHz WAV format.

### Speech-to-text transcription

-   Transcribe audio using OpenAI Whisper.
-   Automatically detect the spoken language or select a language
    manually.
-   Save and download the transcript as a text file.

### Timestamped transcription

-   Display each Whisper speech segment with its start and end time.
-   Save and download the timestamped transcript.

### Topic extraction

-   Extract up to 10 important keywords or key phrases using YAKE.
-   Display relevance scores.
-   Save and download the extracted topics.

### AI-powered summarization

Generate three summary formats: - **Short Summary** - **Detailed
Summary** - **Executive Summary**

The summaries are saved locally and can be downloaded together.

## Tech Stack

-   Python
-   Streamlit
-   OpenAI Whisper
-   YAKE
-   Hugging Face Transformers
-   PyTorch
-   MoviePy
-   FFmpeg

## Project Structure

``` text
P5-ai-video-summarizer/
│
├── audio/                 # Extracted WAV audio (generated)
├── videos/                # Uploaded videos (generated)
├── transcripts/           # Normal and timestamped transcripts
├── summaries/             # Generated summaries
├── topics/                # Extracted keywords and topics
│
├── app.py                 # Streamlit application
├── summarizer.py          # Transformer summarization logic
├── topic_extractor.py     # YAKE topic extraction logic
├── requirements.txt       # Python dependencies
├── .gitignore
└── README.md
```

Generated media and text files are excluded from Git by the `.gitignore`
file.

## Requirements

-   Python 3.10 or later recommended.
-   FFmpeg installed and available on your system PATH.
-   Internet access for the first-time download of Whisper and
    Transformer models.
-   A CPU is sufficient, although transcription and summarization may
    take longer than on a GPU.

## Installation and Setup

### 1. Clone the repository

``` bash
git clone https://github.com/AnshSingh109/ai-video-summarizer.git
cd P5-ai-video-summarizer
```

### 2. Create a virtual environment

Windows PowerShell:

``` powershell
python -m venv venv
venv\Scripts\activate
```

### 3. Install dependencies

``` powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If you have not added all dependencies to `requirements.txt`, make sure
it includes:

``` text
streamlit
openai-whisper
moviepy
torch
transformers<5
pandas
numpy
yake
```

FFmpeg is a separate system dependency; installing the Python packages
does not install the FFmpeg executable.

### 4. Verify FFmpeg

``` powershell
ffmpeg -version
```

If PowerShell cannot find `ffmpeg`, install FFmpeg and add the directory
containing `ffmpeg.exe` to your Windows PATH. Open a new terminal after
changing PATH.

### 5. Run the application

``` powershell
streamlit run app.py
```

Streamlit will display a local URL in the terminal. Open that URL in
your browser.

## How to Use

1.  Upload a supported video file.
2.  Select **Extract Audio**.
3.  Choose **Auto-detect** or select the spoken language.
4.  Select **Generate Transcript**.
5.  Review or download the normal and timestamped transcripts.
6.  Select **Extract Topics** to identify important keywords and
    phrases.
7.  Select **Generate AI Summaries** to create the short, detailed, and
    executive summaries.
8.  Download the generated outputs.

## Models and Processing Notes

-   Whisper uses the `base` model in this project. The first run
    downloads the model; processing speed depends on the computer and
    video length.
-   Whisper's timestamp output represents speech segments, not
    guaranteed sentence-level or word-level timestamps.
-   The current YAKE extractor is configured for English (`lan="en"`).
    Topic extraction may be less reliable for non-English transcripts.
-   The configured Transformer summarization model is intended primarily
    for English text. Multilingual transcription does not automatically
    mean multilingual summarization.
-   The application processes uploaded files locally after the required
    models and dependencies have been installed.

## Troubleshooting

### FFmpeg not found

Check that FFmpeg is installed and available in PATH:

``` powershell
where.exe ffmpeg
ffmpeg -version
```

Restart the terminal and Streamlit after updating PATH.

### Model downloads or first run take time

Whisper and the Transformer model may need to download model files the
first time they are used. Allow the initial download to finish.

### Transcription is slow

The project can run on CPU. Longer videos may take some time to
transcribe. A compatible GPU can improve processing speed.

### Summarization pipeline compatibility

This project uses the Transformers 4.x summarization pipeline. Keep
`transformers<5` in the dependencies unless the summarization
implementation is updated for a newer major version.

## Future Improvements

Possible future enhancements include: - YouTube video URL
summarization. - Meeting minutes and action-item extraction. - Speaker
identification and diarization. - Improved multilingual topic extraction
and summarization. - PDF export for summaries and notes.

## Disclaimer

Transcription, topic extraction, and summaries are machine-generated and
may contain errors. Review important information against the original
video.

## License

Add a license file if you intend to distribute this project publicly.
