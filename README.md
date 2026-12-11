# News Voice

Hindi and Marathi news-anchor voice using [IndicF5](https://huggingface.co/ai4bharat/IndicF5).

- `web/` – the web page (plain HTML + JS), runs on your computer
- `space/` – the voice model server, runs free on Hugging Face ZeroGPU

## Setup (once)

1. Sign in at https://huggingface.co (account older than 30 days, email verified).
2. Open https://huggingface.co/ai4bharat/IndicF5 and accept the terms.
3. At https://huggingface.co/settings/tokens create two tokens:
   one **Write** (for uploading) and one **Read** (for the app).
4. In a terminal:

       hf auth login          # paste the WRITE token
       python3 deploy.py      # paste the READ token when asked

5. Wait for the Space page to show **Running** (the first build takes several minutes).

## Use

    cd web
    python3 -m http.server 8000

Open http://localhost:8000, enter the Space name and your **Read** token, type a
script and press **Generate voice**.

## Good to know

- Free accounts get 5 minutes of GPU time per day.
- Maximum 1500 characters per generation.
- For the best anchor style, choose **My own sample** and upload 5–10 seconds of
  clear news-style reading, with its exact words. Only use voices you have
  permission to copy.
- The model page says MIT license, but commercial use has an open question:
  https://github.com/AI4Bharat/IndicF5/issues/35

## Tests

    pip install indic-numtowords==1.1.0
    python3 -m unittest discover -s tests
