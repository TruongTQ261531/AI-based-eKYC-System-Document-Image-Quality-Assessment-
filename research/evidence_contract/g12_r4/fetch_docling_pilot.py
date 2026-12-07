"""Acquire the pinned external benchmark's two archives, without page images."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import urllib.request

GITHUB_REPO = "darshilbabel/docling-degraded-scan-bench"
GITHUB_REVISION = "9e73af142a22bfc4ab3e2f9ffbd58cd0e5d4bcee"
HF_REPO = "Gritworks/docling-degraded-scan-bench"
HF_BASE = "https://huggingface.co/datasets/" + HF_REPO
HF_API = "https://huggingface.co/api/datasets/" + HF_REPO
ASSETS = ("ground_truth.zip", "predictions.zip")
REQUIRED_SOURCE = {"README.md", "LICENSE", "REVIEW_NOTES.md", "requirements.txt",
                   "data/pairs.jsonl", "results/page_scores.jsonl"}
SMALL_LIMIT = 4 * 1024 * 1024
ZIP_LIMIT = 24 * 1024 * 1024


def request(url, limit):
    headers = {"User-Agent": "External-OCR-Reproduction", "Accept-Encoding": "identity"}
    with urllib.request.urlopen(urllib.request.Request(url, headers=headers), timeout=45) as response:
        size = response.headers.get("Content-Length")
        if size is not None and int(size) > limit:
            raise ValueError("Server declared an oversized asset")
        data = response.read(limit + 1)
        if response.status != 200 or len(data) > limit or size is not None and len(data) != int(size):
            raise ValueError("Unexpected HTTP status or size")
        return data


def download(root, name, url, limit, git_blob=None, lfs_sha=None):
    data = request(url, limit)
    sha256 = hashlib.sha256(data).hexdigest()
    if git_blob:
        header = f"blob {len(data)}\0".encode()
        if hashlib.sha1(header + data).hexdigest() != git_blob:
            raise ValueError(f"Git blob mismatch for {name}")
    if lfs_sha and sha256 != lfs_sha:
        raise ValueError(f"LFS hash mismatch for {name}")
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)
    return {"name": name, "request_url": url, "http": 200, "bytes": len(data), "sha256": sha256,
            "git_blob": git_blob, "lfs_sha256": lfs_sha}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("cache", type=Path)
    cli.add_argument("--hf-revision", default="main")
    args = cli.parse_args()
    if args.hf_revision != "main" and not re.fullmatch(r"[0-9a-f]{40}", args.hf_revision):
        raise ValueError("Expected a Hugging Face Git revision")
    meta_url = HF_API + "/revision/" + args.hf_revision + "?blobs=true"
    concurrent_jobs = []
    with ThreadPoolExecutor(max_workers=4) as pool:
        tree_future = pool.submit(request, f"https://api.github.com/repos/{GITHUB_REPO}/git/trees/"
                                  f"{GITHUB_REVISION}?recursive=1", SMALL_LIMIT)
        hf = json.loads(request(meta_url, SMALL_LIMIT))
        revision = hf["sha"]
        if not re.fullmatch(r"[0-9a-f]{40}", revision) or hf["cardData"]["license"] != "cc-by-4.0":
            raise ValueError("Unverified dataset revision or different license")
        siblings = {item["rfilename"]: item for item in hf["siblings"]}
        for name in (*ASSETS, "README.md"):
            entry = siblings[name]
            source = f"{HF_BASE}/resolve/{revision}/{name}"
            lfs = entry.get("lfs")
            lfs_sha = None if not lfs else lfs.get("sha256", lfs.get("oid"))
            concurrent_jobs.append(pool.submit(download, args.cache, f"hf/{name}", source,
                                               ZIP_LIMIT, None if lfs else entry.get("blobId"), lfs_sha))

        tree = json.loads(tree_future.result())
        if tree["truncated"]:
            raise ValueError("GitHub tree listing truncated")
        entries = {item["path"]: item for item in tree["tree"] if item["type"] == "blob"}
        paths = REQUIRED_SOURCE | {path for path in entries if path.startswith("scripts/")
                                   and PurePosixPath(path).suffix == ".py"}
        for path in sorted(paths):
            source = f"https://raw.githubusercontent.com/{GITHUB_REPO}/{GITHUB_REVISION}/{path}"
            concurrent_jobs.append(pool.submit(download, args.cache, f"github/{path}", source,
                                               SMALL_LIMIT, entries[path]["sha"]))
        assets = [job.result() for job in concurrent_jobs]
    receipt = {"github_revision": GITHUB_REVISION, "github_tree_sha": tree["sha"], "hf_revision": revision,
               "hf_license": hf["cardData"]["license"], "hf_metadata_url": meta_url,
               "hf_image_asset_names": sorted(s for s in siblings if s.endswith(".parquet")),
               "image_downloads": 0, "reader_calls": 0, "fetched": assets}
    (args.cache / "acquisition.json").write_text(json.dumps(receipt, indent=2, sort_keys=True) + "\n",
                                                encoding="utf-8")


if __name__ == "__main__":
    main()
