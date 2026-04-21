import os
import sys
import traceback
from huggingface_hub import HfApi

REPO_ID = "Esvanth/mindscan-xlmr"

api = HfApi()

print(f"Uploading models/transformers/ to {REPO_ID} (model repo)...", flush=True)

print("\n=== Local files ===", flush=True)
total = 0
for root, _, files in os.walk("models/transformers"):
    for f in files:
        p = os.path.join(root, f)
        size = os.path.getsize(p)
        total += size
        print(f"  {p}  ({size/1024/1024:.1f} MB)", flush=True)
print(f"  TOTAL: {total/1024/1024/1024:.2f} GB", flush=True)

try:
    api.create_repo(
        repo_id=REPO_ID,
        repo_type="model",
        exist_ok=True,
        private=False,
    )
    print(f"\nRepo ready: https://huggingface.co/{REPO_ID}", flush=True)

    for ds in ["d1", "d2", "d3"]:
        folder = f"models/transformers/xlmr_{ds}_final"
        print(f"\n--- Uploading {folder} ---", flush=True)
        for fname in os.listdir(folder):
            local_path = os.path.join(folder, fname)
            repo_path = f"xlmr_{ds}_final/{fname}"
            size_mb = os.path.getsize(local_path) / 1024 / 1024
            print(f"  Uploading {repo_path} ({size_mb:.1f} MB)...", flush=True)
            url = api.upload_file(
                path_or_fileobj=local_path,
                path_in_repo=repo_path,
                repo_id=REPO_ID,
                repo_type="model",
                commit_message=f"Add {repo_path}",
            )
            print(f"    -> {url}", flush=True)

    print("\n=== VERIFYING ===", flush=True)
    files = api.list_repo_files(REPO_ID, repo_type="model")
    for f in sorted(files):
        print(f"  {f}", flush=True)
    print(f"\nTOTAL files in repo: {len(files)}", flush=True)
    print("DONE", flush=True)
except Exception:
    traceback.print_exc()
    sys.exit(1)
