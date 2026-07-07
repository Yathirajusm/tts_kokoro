import streamlit as st
from kokoro import KPipeline
import soundfile as sf
import numpy as np
import io

# 1. Set Page Configuration
st.set_page_config(page_title="Kokoro TTS Web Studio", page_icon="🎙️", layout="centered")

st.title("🎙️ Kokoro TTS Web Studio")
st.caption("High-fidelity, lightning-fast open-weight text-to-speech generation.")

# 2. Cache the pipeline to prevent reloading model weights on every button click
@st.cache_resource
def load_pipeline(lang):
    # 'a' = American English, 'b' = British English
    return KPipeline(lang_code=lang)

# 3. Sidebar Selection configuration
st.sidebar.header("Voice Settings")
lang_choice = st.sidebar.selectbox("Language / Accent", ["American English", "British English"])
lang_code = 'a' if lang_choice == "American English" else 'b'

# Predefined stable voices included in the Kokoro weights
available_voices = {
    'a': ["af_heart", "af_bella", "am_adam", "am_michael", "af_nicole", "am_fenrir"],
    'b': ["bf_emma", "bf_isabella", "bm_george", "bm_lewis"]
}

voice_choice = st.sidebar.selectbox("Select Voice Model", available_voices[lang_code])
speed_rate = st.sidebar.slider("Speech Pacing Speed", min_value=0.5, max_value=2.0, value=1.0, step=0.1)

# 4. User Input Body
text_input = st.text_area(
    "Enter Text to Convert:",
    value="Kokoro is an open-weight text-to-speech engine with only eighty-two million parameters. Despite its tiny footprint, it delivers elite natural cadence.",
    height=150
)

# 5. Core Execution Logic
if st.button("Synthesize Voice", type="primary"):
    if not text_input.strip():
        st.error("Please provide valid text before generating.")
    else:
        with st.spinner("Processing text and rendering audio tensors..."):
            try:
                # Initialize local runtime pipeline
                pipeline = load_pipeline(lang_code)
                
                # Kokoro yields generator chunks as they calculate
                generator = pipeline(text_input, voice=voice_choice, speed=speed_rate)
                
                audio_chunks = []
                for gs, ps, audio in generator:
                    audio_chunks.append(audio)
                
                if audio_chunks:
                    # Stitch sequential audio fragments seamlessly 
                    combined_audio = np.concatenate(audio_chunks)
                    
                    # Convert to memory stream to feed directly to native HTML5 player
                    buffer = io.BytesIO()
                    # Kokoro native samplerate is fixed at 24000Hz
                    sf.write(buffer, combined_audio, 24000, format='WAV')
                    buffer.seek(0)
                    
                    st.success("Generation complete!")
                    
                    # Embed an interactive audio player and download chip
                    st.audio(buffer, format="audio/wav")
                    st.download_button(
                        label="Download Audio File (.wav)",
                        data=buffer,
                        file_name=f"kokoro_{voice_choice}.wav",
                        mime="audio/wav"
                    )
                else:
                    st.error("Failed to generate audio fragments.")
                    
            except Exception as e:
                st.error(f"An unexpected inference error occurred: {str(e)}")
                st.info("Check if espeak-ng is configured correctly in your system PATH variables.")