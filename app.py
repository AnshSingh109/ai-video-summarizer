
from summarizer import load_summarizer, generate_summaries
from topic_extractor import extract_topics

import streamlit as st
import os
import whisper
from moviepy import VideoFileClip


# Create folders
for folder in [
    "videos", "audio", "transcripts", "summaries", "topics"
]:
    os.makedirs(folder, exist_ok=True)


# Page configuration
st.set_page_config(
    page_title="AI Video Summarizer",
    page_icon="🎥",
    layout="wide"
)

st.title("🎥 AI Video Summarizer")
st.write(
    "Upload a video, extract audio, transcribe speech, "
    "and generate AI-powered summaries."
)


# Load Whisper model only once
@st.cache_resource
def load_whisper_model():
    return whisper.load_model("base")


# Load summarization model only once
@st.cache_resource
def get_summarization_model():
    return load_summarizer()


# Format timestamps
def format_timestamp(seconds):

    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    seconds = int(seconds % 60)

    return f"{hours:02d}:{minutes:02d}:{seconds:02d}"


# Get supported Whisper languages
language_options = {"Auto-detect": None}

for code, language in sorted(
    whisper.tokenizer.LANGUAGES.items(),
    key=lambda item: item[1]
):
    language_options[language.title()] = code


# Video uploader
uploaded_video = st.file_uploader(
    "Upload your video",
    type=["mp4", "mov", "avi", "mkv"]
)


if uploaded_video is not None:

    st.video(uploaded_video)

    st.write("**File name:**", uploaded_video.name)

    st.write(
        "**File size:**",
        round(uploaded_video.size / (1024 * 1024), 2),
        "MB"
    )

    # Audio extraction
    if st.button("Extract Audio"):

        video_path = os.path.join(
            "videos",
            os.path.basename(uploaded_video.name)
        )

        audio_path = os.path.join(
            "audio",
            os.path.splitext(
                os.path.basename(uploaded_video.name)
            )[0] + ".wav"
        )

        with open(video_path, "wb") as f:
            f.write(uploaded_video.getbuffer())

        try:

            with st.spinner("Extracting audio..."):

                video_clip = VideoFileClip(video_path)

                if video_clip.audio is None:

                    st.error("This video does not contain audio.")

                else:

                    video_clip.audio.write_audiofile(
                        audio_path,
                        fps=16000,
                        nbytes=2,
                        codec="pcm_s16le",
                        logger=None
                    )

                    st.session_state["audio_path"] = audio_path

                    # Clear previous results
                    for key in [
                        "transcript",
                        "timestamped_transcript",
                        "whisper_language",
                        "summaries",
                        "topics"
                    ]:
                        st.session_state.pop(key, None)

                    st.success("Audio extracted successfully!")

                    st.audio(audio_path)

        except Exception as e:

            st.error(f"Audio extraction failed: {e}")

        finally:

            if "video_clip" in locals():
                video_clip.close()


    # Speech-to-text section
    if "audio_path" in st.session_state:

        st.divider()

        st.subheader("📝 Speech-to-Text Transcription")

        # Language selection
        selected_language = st.selectbox(
            "Select spoken language",
            options=list(language_options.keys()),
            index=0,
            help=(
                "Choose Auto-detect to let Whisper identify "
                "the language, or select the spoken language."
            )
        )

        if selected_language == "Auto-detect":
            st.info("Whisper will automatically detect the language.")
        else:
            st.info(
                f"Whisper will transcribe the audio in "
                f"{selected_language}."
            )

        if st.button("Generate Transcript"):

            try:

                with st.spinner(
                    "Loading Whisper model and transcribing audio..."
                ):

                    model = load_whisper_model()

                    language_code = language_options[selected_language]

                    result = model.transcribe(
                        st.session_state["audio_path"],
                        language=language_code,
                        task="transcribe"
                    )

                    transcript = result["text"].strip()

                    audio_name = os.path.splitext(
                        os.path.basename(
                            st.session_state["audio_path"]
                        )
                    )[0]

                    # Save normal transcript
                    transcript_path = os.path.join(
                        "transcripts",
                        audio_name + ".txt"
                    )

                    with open(
                        transcript_path,
                        "w",
                        encoding="utf-8"
                    ) as f:

                        f.write(transcript)

                    # Generate timestamped transcript
                    timestamped_transcript = ""

                    for segment in result["segments"]:

                        start_time = format_timestamp(
                            segment["start"]
                        )

                        end_time = format_timestamp(
                            segment["end"]
                        )

                        segment_text = segment["text"].strip()

                        timestamped_transcript += (
                            f"[{start_time} - {end_time}] "
                            f"{segment_text}\n\n"
                        )

                    # Save timestamped transcript
                    timestamp_path = os.path.join(
                        "transcripts",
                        audio_name + "_timestamped.txt"
                    )

                    with open(
                        timestamp_path,
                        "w",
                        encoding="utf-8"
                    ) as f:

                        f.write(timestamped_transcript)

                    # Store results
                    st.session_state["transcript"] = transcript

                    st.session_state[
                        "timestamped_transcript"
                    ] = timestamped_transcript

                    st.session_state["whisper_language"] = (
                        result.get("language", "unknown")
                    )

                    st.session_state["transcription_mode"] = (
                        selected_language
                    )

                    # Clear old generated results
                    st.session_state.pop("summaries", None)
                    st.session_state.pop("topics", None)

                st.success("Transcript generated successfully!")

            except Exception as e:

                st.error(f"Transcription failed: {e}")


        # Display transcript
        if "transcript" in st.session_state:

            st.subheader("Generated Transcript")

            detected_language = st.session_state.get(
                "whisper_language", "unknown"
            )

            st.caption(
                f"Detected language: {detected_language.title()}"
            )

            st.text_area(
                "Transcript",
                value=st.session_state["transcript"],
                height=300
            )

            st.download_button(
                label="Download Transcript",
                data=st.session_state["transcript"],
                file_name="transcript.txt",
                mime="text/plain"
            )


            # Timestamped transcription
            st.divider()

            st.subheader("⏱️ Timestamped Transcription")

            st.text_area(
                "Timestamped Transcript",
                value=st.session_state["timestamped_transcript"],
                height=350
            )

            st.download_button(
                label="Download Timestamped Transcript",
                data=st.session_state["timestamped_transcript"],
                file_name="timestamped_transcript.txt",
                mime="text/plain"
            )


            # Topic extraction
            st.divider()

            st.subheader("🔍 Topic Extraction")

            st.write(
                "Extract the most important topics and "
                "keywords discussed in your video."
            )

            if st.button("Extract Topics"):

                try:

                    with st.spinner(
                        "Analyzing transcript and extracting topics..."
                    ):

                        topics = extract_topics(
                            st.session_state["transcript"],
                            max_topics=10
                        )

                        st.session_state["topics"] = topics

                        audio_name = os.path.splitext(
                            os.path.basename(
                                st.session_state["audio_path"]
                            )
                        )[0]

                        topic_path = os.path.join(
                            "topics",
                            audio_name + "_topics.txt"
                        )

                        with open(
                            topic_path,
                            "w",
                            encoding="utf-8"
                        ) as f:

                            f.write("Extracted Video Topics\n")
                            f.write("======================\n\n")

                            for index, (keyword, score) in enumerate(
                                topics, start=1
                            ):

                                f.write(
                                    f"{index}. {keyword} "
                                    f"(Score: {score:.4f})\n"
                                )

                    st.success("Topics extracted successfully!")

                except Exception as e:

                    st.error(f"Topic extraction failed: {e}")


            # Display topics
            if "topics" in st.session_state:

                topics = st.session_state["topics"]

                st.subheader("📌 Extracted Topics")

                if topics:

                    for index, (keyword, score) in enumerate(
                        topics, start=1
                    ):

                        st.markdown(
                            f"**{index}. {keyword}** "
                            f"— Relevance score: `{score:.4f}`"
                        )

                    topics_text = "Extracted Video Topics\n"
                    topics_text += "======================\n\n"

                    for index, (keyword, score) in enumerate(
                        topics, start=1
                    ):

                        topics_text += (
                            f"{index}. {keyword} "
                            f"(Score: {score:.4f})\n"
                        )

                    st.download_button(
                        label="Download Extracted Topics",
                        data=topics_text,
                        file_name="video_topics.txt",
                        mime="text/plain"
                    )

                else:

                    st.info("No topics could be extracted.")


            # AI summarization
            st.divider()

            st.subheader("🤖 AI Text Summarization")

            if st.button("Generate AI Summaries"):

                try:

                    with st.spinner(
                        "Loading Transformer model and generating summaries..."
                    ):

                        summarizer, tokenizer = (
                            get_summarization_model()
                        )

                        summaries = generate_summaries(
                            st.session_state["transcript"],
                            summarizer,
                            tokenizer
                        )

                        st.session_state["summaries"] = summaries

                        audio_name = os.path.splitext(
                            os.path.basename(
                                st.session_state["audio_path"]
                            )
                        )[0]

                        summary_path = os.path.join(
                            "summaries",
                            audio_name + "_summaries.txt"
                        )

                        with open(
                            summary_path,
                            "w",
                            encoding="utf-8"
                        ) as f:

                            for title, content in summaries.items():

                                f.write(title + "\n")
                                f.write("=" * len(title) + "\n")
                                f.write(content + "\n\n")

                    st.success(
                        "All summaries generated successfully!"
                    )

                except Exception as e:

                    st.error(f"Summarization failed: {e}")


            # Display summaries
            if "summaries" in st.session_state:

                summaries = st.session_state["summaries"]

                tab1, tab2, tab3 = st.tabs([
                    "Short Summary",
                    "Detailed Summary",
                    "Executive Summary"
                ])

                with tab1:
                    st.write(summaries["Short Summary"])

                with tab2:
                    st.write(summaries["Detailed Summary"])

                with tab3:
                    st.write(summaries["Executive Summary"])

                summary_text = ""

                for title, content in summaries.items():

                    summary_text += (
                        title + "\n"
                        + "=" * len(title) + "\n"
                        + content + "\n\n"
                    )

                st.download_button(
                    label="Download All Summaries",
                    data=summary_text,
                    file_name="video_summaries.txt",
                    mime="text/plain"
                )
