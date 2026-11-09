"""Collect public YouTube video titles/descriptions about a region (YouTube Data API v3).

    YOUTUBE_API_KEY=... python pipelines/youtube_collect.py --query "Malam Jabba hidden places" --max 200
Quota: search = 100 units/call (10k units/day free).
"""

from __future__ import annotations

import argparse
import os

import httpx

from common import MAX_SNIPPET, RAW, hash_author, write_jsonl

API = "https://www.googleapis.com/youtube/v3/search"


def collect(query: str, max_items: int) -> list[dict]:
    key = os.environ["YOUTUBE_API_KEY"]
    out, token = [], None
    while len(out) < max_items:
        params = {"part": "snippet", "q": query, "type": "video", "maxResults": 50, "regionCode": "PK", "key": key}
        if token:
            params["pageToken"] = token
        data = httpx.get(API, params=params, timeout=30).json()
        for it in data.get("items", []):
            sn = it["snippet"]
            out.append({
                "id": f"yt-{it['id']['videoId']}",
                "source": "youtube_desc",
                "text": f"{sn['title']}. {sn['description']}"[:MAX_SNIPPET],
                "author_hash": hash_author(sn["channelId"]),
                "date": sn["publishedAt"][:10],
                "geotag": None,
            })
        token = data.get("nextPageToken")
        if not token:
            break
    return out[:max_items]


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--query", required=True)
    ap.add_argument("--max", type=int, default=200)
    a = ap.parse_args()
    rows = collect(a.query, a.max)
    write_jsonl(rows, RAW / "youtube_posts.jsonl")
    print(f"appended {len(rows)} posts")
