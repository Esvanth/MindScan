from huggingface_hub import HfApi, CommitOperationAdd

REPO_ID = "Esvanth/mindscan"
FILES = [
    "templates/index.html",
    "templates/flow_diagram.html",
]

api = HfApi()
ops = [
    CommitOperationAdd(path_in_repo=f, path_or_fileobj=f)
    for f in FILES
]
api.create_commit(
    repo_id=REPO_ID,
    repo_type="space",
    operations=ops,
    commit_message="Update templates (index.html + flow_diagram.html)",
)
for f in FILES:
    print(f"Uploaded {f}")
