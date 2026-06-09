import streamlit as st
from deep_translator import GoogleTranslator
from langdetect import detect
from gtts import gTTS
from pypdf import PdfReader
from docx import Document
import tempfile
import re

st.set_page_config(
page_title="AI Language Translator",
page_icon="🌍",
layout="wide"
)

# -----------------------------

# Session State

# -----------------------------

if "history" not in st.session_state:
    st.session_state.history = []

# -----------------------------

# Languages

# -----------------------------

languages = {
"English": "en",
"Hindi": "hi",
"Telugu": "te",
"Tamil": "ta",
"Kannada": "kn",
"Malayalam": "ml",
"Marathi": "mr",
"Gujarati": "gu",
"Punjabi": "pa",
"Bengali": "bn",
"Urdu": "ur",
"French": "fr",
"German": "de",
"Spanish": "es",
"Italian": "it",
"Portuguese": "pt",
"Russian": "ru",
"Chinese": "zh-CN",
"Japanese": "ja",
"Korean": "ko",
"Arabic": "ar"
}

# -----------------------------

# Helper Functions

# -----------------------------

def looks_romanized(text):
    return bool(
    re.fullmatch(
    r"[A-Za-z0-9\s.,!?'-]+",
    text.strip()
    )
    )

# -----------------------------

# Title

# -----------------------------

st.title("🌍 AI Language Translation Tool")
st.markdown(
"Translate text, PDF, DOCX and TXT files between multiple languages."
)

# -----------------------------

# Language Selection

# -----------------------------

col1, col2 = st.columns(2)

with col1:
    source_lang = st.selectbox(
    "Source Language",
    list(languages.keys())
    )

with col2:
    target_lang = st.selectbox(
    "Target Language",
    list(languages.keys()),
    index=1
    )

# -----------------------------

# File Upload

# -----------------------------

uploaded_file = st.file_uploader(
"📂 Upload TXT, PDF or DOCX",
type=["txt", "pdf", "docx"]
)

text = ""

if uploaded_file is not None:


    try:

        extension = uploaded_file.name.split(".")[-1].lower()

        if extension == "txt":
            text = uploaded_file.read().decode("utf-8")

        elif extension == "pdf":

            pdf = PdfReader(uploaded_file)

            for page in pdf.pages:

                page_text = page.extract_text()

                if page_text:
                    text += page_text + "\n"

        elif extension == "docx":

            doc = Document(uploaded_file)

            for para in doc.paragraphs:
                text += para.text + "\n"

        st.success("File loaded successfully.")

    except Exception as e:
        st.error(f"File Error: {e}")


# -----------------------------

# Manual Input

# -----------------------------

manual_text = st.text_area(
"✍ Enter Text",
value=text,
height=200
)

if manual_text.strip():
    text = manual_text

# -----------------------------

# Buttons

# -----------------------------

c1, c2, c3, c4 = st.columns(4)

with c1:
    translate_btn = st.button("🔄 Translate")

with c2:
    detect_btn = st.button("🔍 Detect Language")

with c3:
    clear_btn = st.button("🗑 Clear History")

with c4:
    show_history = st.button("📜 Show History")

# -----------------------------

# Detect Language

# -----------------------------

if detect_btn and text.strip():


    try:
        detected = detect(text)
        st.info(f"Detected Language Code: {detected}")

    except Exception:
        st.error("Could not detect language.")


# -----------------------------

# Clear History

# -----------------------------

if clear_btn:
    st.session_state.history = []
    st.success("History cleared.")

# -----------------------------

# Translate

# -----------------------------

if translate_btn:


    if text.strip() == "":

        st.warning("Please enter some text.")

    else:

        try:

            translated_text = GoogleTranslator(
                source=languages[source_lang],
                target=languages[target_lang]
            ).translate(text)

            st.subheader("🌐 Translation")

            st.text_area(
                "Translated Text",
                translated_text,
                height=250
            )

            if looks_romanized(text):
                st.info(
                    "Romanized text detected. For maximum accuracy, native script is recommended."
                )

            st.download_button(
                label="📥 Download Translation",
                data=translated_text,
                file_name="translation.txt",
                mime="text/plain"
            )

            st.session_state.history.append(
                {
                    "source": source_lang,
                    "target": target_lang,
                    "original": text,
                    "translated": translated_text
                }
            )

            try:

                tts = gTTS(
                    text=translated_text,
                    lang=languages[target_lang]
                )

                with tempfile.NamedTemporaryFile(
                    delete=False,
                    suffix=".mp3"
                ) as temp_audio:

                    tts.save(temp_audio.name)

                    with open(temp_audio.name, "rb") as f:

                        st.subheader("🔊 Audio")

                        st.audio(
                            f.read(),
                            format="audio/mp3"
                        )

            except Exception:
                st.warning(
                    "Audio not available for this language."
                )

        except Exception as e:

            st.error(
                f"Translation Error: {e}"
            )


# -----------------------------

# History

# -----------------------------

if show_history:


    st.subheader("📜 Translation History")

    if len(st.session_state.history) == 0:

        st.info("No previous translations.")

    else:

        for i, item in enumerate(
            reversed(st.session_state.history)
        ):

            with st.expander(
                f"Translation #{len(st.session_state.history)-i}"
            ):

                st.write(
                    f"Source: {item['source']}"
                )

                st.write(
                    f"Target: {item['target']}"
                )

                st.write("Original Text")

                st.code(item["original"])

                st.write("Translated Text")

                st.code(item["translated"])

