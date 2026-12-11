"""Hindi / Marathi news voice generator, running IndicF5 on a ZeroGPU Space."""
import os
import tempfile
import urllib.request

import spaces  # must be imported before torch
import gradio as gr
import numpy as np
import soundfile as sf
import torch
from transformers import AutoModel

from text_utils import normalize, split_chunks

SAMPLE_RATE = 24000
MAX_CHARS = 1500
PAUSE = np.zeros(int(SAMPLE_RATE * 0.35), dtype=np.float32)

# Official AI4Bharat sample voices. The transcript must match the clip exactly.
PROMPT_URL = "https://github.com/AI4Bharat/IndicF5/raw/refs/heads/main/prompts/"
VOICES = {
    "female": (
        "MAR_F_WIKI_00001.wav",
        "दिगंतराव्दारे अंतराळ कक्षेतला कचरा चिन्हित करण्यासाठी प्रयत्न केले जात आहे.",
    ),
    "male": (
        "MAR_M_WIKI_00001.wav",
        "या प्रथाला एकोणीसशे पंचातर ईसवी पासून भारतीय दंड संहिताची धारा चारशे अठ्ठावीस आणि चारशे एकोणतीसच्या अन्तर्गत निषेध केला.",
    ),
}


def download_voices():
    folder = tempfile.mkdtemp()
    paths = {}
    for name, (filename, _) in VOICES.items():
        paths[name] = os.path.join(folder, filename)
        urllib.request.urlretrieve(PROMPT_URL + filename, paths[name])
    return paths


VOICE_PATHS = download_voices()

model = AutoModel.from_pretrained("ai4bharat/IndicF5", trust_remote_code=True)
model = model.to("cuda" if torch.cuda.is_available() else "cpu")


def gpu_seconds(text, *_):
    # Ask for only as long as needed: ZeroGPU counts it against the daily quota.
    return min(120, 30 + 10 * len(split_chunks(text or "")))


@spaces.GPU(duration=gpu_seconds)
def synthesize(text, language, voice, custom_audio, custom_text):
    text = (text or "").strip()
    if not text:
        raise gr.Error("Please enter some text.")
    if len(text) > MAX_CHARS:
        raise gr.Error(f"Text is too long. The limit is {MAX_CHARS} characters.")
    if language not in ("hi", "mr"):
        raise gr.Error("Language must be Hindi or Marathi.")

    if voice == "custom":
        if not custom_audio or not (custom_text or "").strip():
            raise gr.Error("For your own voice, add a recording and type exactly what it says.")
        ref_audio, ref_text = custom_audio, custom_text.strip()
    elif voice in VOICES:
        ref_audio, ref_text = VOICE_PATHS[voice], VOICES[voice][1]
    else:
        raise gr.Error("Unknown voice.")

    parts = []
    for chunk in split_chunks(normalize(text, language)):
        audio = np.asarray(model(chunk, ref_audio_path=ref_audio, ref_text=ref_text))
        if audio.dtype == np.int16:
            audio = audio.astype(np.float32) / 32768.0
        parts += [audio.astype(np.float32).reshape(-1), PAUSE]

    output = tempfile.NamedTemporaryFile(suffix=".wav", delete=False).name
    sf.write(output, np.concatenate(parts[:-1]), SAMPLE_RATE)
    return output


with gr.Blocks(title="News Voice") as demo:
    gr.Markdown("# News Voice\nHindi and Marathi speech with IndicF5.")
    inputs = [
        gr.Textbox(label="News script", lines=6),
        gr.Radio([("Hindi", "hi"), ("Marathi", "mr")], value="hi", label="Language"),
        gr.Radio(["female", "male", "custom"], value="female", label="Voice"),
        gr.Audio(type="filepath", label="Your own voice (5-10 seconds)"),
        gr.Textbox(label="Exact words in your recording"),
    ]
    output = gr.Audio(type="filepath", label="Result")
    gr.Button("Generate", variant="primary").click(
        synthesize, inputs, output, api_name="synthesize"
    )

demo.queue().launch()
