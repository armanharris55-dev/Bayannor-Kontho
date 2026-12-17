"""Optional: download the speech models INTO ./models so the installer works offline from the very first run.
Run once before RUN_ME.bat:   .venv\\Scripts\\python.exe fetch_models.py
(Without this the app downloads the Bangla model on first launch instead. Note: Bangla ~1.5 GB + English small ~0.5 GB.)"""
import os, sys
from bayannor_kontho.stt import MODELS
from bayannor_kontho.hf import hf_download
here = os.path.dirname(os.path.abspath(__file__))
for key in ("bn", "small"):
    dest = os.path.join(here, "models", key)
    if os.path.isfile(os.path.join(dest, "model.bin")): print(key, "already there"); continue
    for repo in MODELS[key]:
        try:
            print("downloading", repo, "...")
            hf_download(repo, dest, lambda d, t, n: print(f"\r  {d * 100 // max(1, t)}%", end="")); print(" done"); break
        except Exception as e: print("\n  failed:", e)
