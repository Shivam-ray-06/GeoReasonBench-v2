import os
import json

def chunk_files():
    chunks = []
    current_chunk = []
    current_size = 0
    max_size = 20000

    for root, dirs, files in os.walk("."):
        if any(ignored in root for ignored in [".git", ".venv", "__pycache__", "data", "georeasonbench.egg-info", ".pytest_cache"]):
            continue
        for f in files:
            if f.endswith((".pyc", ".DS_Store", ".svg")): continue
            path = os.path.join(root, f)
            if not os.path.isfile(path): continue
            try:
                with open(path, "r", encoding="utf-8") as file:
                    content = file.read()
            except UnicodeDecodeError:
                continue
            
            # format path to not have leading ./
            repo_path = path[2:] if path.startswith("./") else path
            
            size = len(content)
            if current_size + size > max_size and current_chunk:
                chunks.append(current_chunk)
                current_chunk = []
                current_size = 0
            
            current_chunk.append({"path": repo_path, "content": content})
            current_size += size

    if current_chunk:
        chunks.append(current_chunk)

    for i, c in enumerate(chunks):
        with open(f"chunk_{i}.json", "w") as out:
            json.dump({"owner": "Shivam-ray-06", "repo": "GeoReasonBench-v2", "branch": "main", "message": f"Add files chunk {i}", "files": c}, out)
    print(f"Created {len(chunks)} chunks.")

chunk_files()
