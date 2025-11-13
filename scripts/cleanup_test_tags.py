#!/usr/bin/env python3
"""Remove pkm-sync-test tag from Raindrop bookmarks."""

import requests
import json
from pathlib import Path
import time

TOKEN_FILE = Path(__file__).parent.parent / ".metadata" / "raindrop-token.txt"
token = TOKEN_FILE.read_text().strip()
headers = {"Authorization": f"Bearer {token}"}

# Get all items with test tag
params = {"search": '[{"key":"tag","val":"pkm-sync-test"}]', "perpage": 50}
response = requests.get("https://api.raindrop.io/rest/v1/raindrops/0", headers=headers, params=params)

if response.status_code != 200:
    print(f"Error fetching: {response.status_code}")
    exit(1)

items = response.json().get("items", [])
print(f"Found {len(items)} bookmarks to clean")

for item in items:
    raindrop_id = item["_id"]
    tags = item.get("tags", [])

    # Remove pkm-sync-test tag
    new_tags = [t for t in tags if t != "pkm-sync-test"]

    # Update raindrop
    update_response = requests.put(
        f"https://api.raindrop.io/rest/v1/raindrop/{raindrop_id}",
        headers=headers,
        json={"tags": new_tags}
    )

    if update_response.status_code == 200:
        print(f"✓ Cleaned: {item.get('title', '')[:50]}...")
    else:
        print(f"✗ Failed: {item.get('title', '')[:50]}...")

    time.sleep(0.3)  # Rate limiting

print(f"\n✅ Cleanup complete!")
