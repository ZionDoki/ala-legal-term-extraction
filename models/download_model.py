from huggingface_hub import snapshot_download

snapshot_download(repo_id="mistralai/Mixtral-8x7B-Instruct-v0.1", cache_dir="./temp", local_dir="./models/Mixtral-8x7B-Instruct-v0.1")