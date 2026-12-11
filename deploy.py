"""Create (or update) a private ZeroGPU Space from the space/ folder.

Run `hf auth login` with a WRITE token first, then:  python3 deploy.py
"""
import getpass
import os

from huggingface_hub import HfApi

NAME = "news-voice"

api = HfApi()
repo_id = f"{api.whoami()['name']}/{NAME}"

api.create_repo(
    repo_id,
    repo_type="space",
    space_sdk="gradio",
    space_hardware="zero-a10g",  # the API name for ZeroGPU
    private=True,
    exist_ok=True,
)

# The Space needs its own token to download the gated model.
token = os.environ.get("SPACE_HF_TOKEN") or getpass.getpass(
    "Paste a READ token for the Space (hidden, press Enter to skip if already set): "
)
if token:
    api.add_space_secret(repo_id, "HF_TOKEN", token.strip())

api.upload_folder(
    repo_id=repo_id,
    repo_type="space",
    folder_path=os.path.join(os.path.dirname(os.path.abspath(__file__)), "space"),
    ignore_patterns=["__pycache__/*", "*.pyc"],
)

print(f"\nUploaded. Build progress: https://huggingface.co/spaces/{repo_id}")
print(f"In the web page, use this Space name: {repo_id}")
