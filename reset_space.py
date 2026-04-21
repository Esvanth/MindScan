"""
Wipe and rebuild the HF Space with ONLY the files needed to run the app.
XLM-RoBERTa weights live in Esvanth/mindscan-xlmr and are fetched at startup.
"""
import os
import sys
import traceback
import time
from huggingface_hub import HfApi

SPACE_ID = "Esvanth/mindscan"

# Exact allowlist — only these paths get uploaded.
FILES = [
    "app.py",
    "predict.py",
    "requirements.txt",
    "Dockerfile",
    "README.md",
    ".gitattributes",
    "templates/index.html",
    # classical models (15 pkls)
    "models/classical/le_d1.pkl",
    "models/classical/le_d2.pkl",
    "models/classical/le_d3.pkl",
    "models/classical/tfidf_d1.pkl",
    "models/classical/tfidf_d2.pkl",
    "models/classical/tfidf_d3.pkl",
    "models/classical/logistic_regression_d1.pkl",
    "models/classical/logistic_regression_d2.pkl",
    "models/classical/logistic_regression_d3.pkl",
    "models/classical/svm_d1.pkl",
    "models/classical/svm_d2.pkl",
    "models/classical/svm_d3.pkl",
    "models/classical/xgboost_d1.pkl",
    "models/classical/xgboost_d2.pkl",
    "models/classical/xgboost_d3.pkl",
]

api = HfApi()

print("=== Checking all files exist locally ===", flush=True)
missing = [f for f in FILES if not os.path.isfile(f)]
if missing:
    print("MISSING:", flush=True)
    for m in missing:
        print(f"  {m}", flush=True)
    sys.exit(1)
print(f"All {len(FILES)} files present locally.", flush=True)

try:
    print(f"\n=== Deleting existing Space {SPACE_ID} ===", flush=True)
    try:
        api.delete_repo(repo_id=SPACE_ID, repo_type="space")
        print("Deleted. Waiting 5s before recreate...", flush=True)
        time.sleep(5)
    except Exception as e:
        print(f"(Delete skipped: {e})", flush=True)

    print(f"\n=== Recreating Space {SPACE_ID} ===", flush=True)
    api.create_repo(
        repo_id=SPACE_ID,
        repo_type="space",
        space_sdk="docker",
        exist_ok=True,
    )
    print("Created.", flush=True)

    print("\n=== Uploading files ===", flush=True)
    for f in FILES:
        size_kb = os.path.getsize(f) / 1024
        print(f"  {f}  ({size_kb:.1f} KB)", flush=True)
        url = api.upload_file(
            path_or_fileobj=f,
            path_in_repo=f.replace("\\", "/"),
            repo_id=SPACE_ID,
            repo_type="space",
            commit_message=f"Add {f}",
        )
        print(f"    -> {url}", flush=True)

    print("\n=== VERIFYING ===", flush=True)
    files_on_hf = api.list_repo_files(SPACE_ID, repo_type="space")
    for f in sorted(files_on_hf):
        print(f"  {f}", flush=True)
    print(f"\nTOTAL: {len(files_on_hf)} files on Space", flush=True)
    print("DONE", flush=True)
except Exception:
    traceback.print_exc()
    sys.exit(1)
