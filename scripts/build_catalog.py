#!/usr/bin/env python3
"""Build a reference-only avatar catalog from Fusion Profile Avatars metadata."""

import json
import os
import re
import shutil
import unicodedata
import urllib.parse
import urllib.request
from collections import defaultdict
from pathlib import Path

SOURCE_OWNER = "eueueue292"
SOURCE_REPO = "Fusion-Profile-Avatars"
SOURCE_COMMIT = "d45287304717a441095003633a6643d6bae66289"
SOURCE_ROOT = f"https://raw.githubusercontent.com/{SOURCE_OWNER}/{SOURCE_REPO}"
LICENSE_STATUS = (
    "No redistribution license or permission found in the source repository; "
    "reference-only, not republished."
)
SOURCE_LABEL = "Fusion Profile Avatars"
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR.parent if SCRIPT_DIR.name == "scripts" else SCRIPT_DIR
OUTPUT = Path(os.environ.get("AVATAR_CATALOG_OUTPUT", REPO_ROOT))

COLLECTION_CATEGORIES = {
    "Attack On Titan": "Crunchyroll",
    "Avatar: The Last Airbender": "Netflix",
    "Big Mouth": "Netflix",
    "Black Mirror": "Netflix",
    "Bleach": "Crunchyroll",
    "Bojack Horseman": "Netflix",
    "Chainsaw Man": "Crunchyroll",
    "Crunchyroll Classic Collection": "Crunchyroll",
    "Cyberpunk Edgerunners": "Netflix",
    "Death Note": "Crunchyroll",
    "Dragon Ball DAIMA": "Crunchyroll",
    "Fallout": "Prime Video",
    "Frieren Beyond Journeys End": "Crunchyroll",
    "Gachiakuta": "Crunchyroll",
    "Harry Potter": "HBO Max",
    "Hazbin Hotel": "Prime Video",
    "Hells Paradise": "Crunchyroll",
    "Hunter X Hunter": "Crunchyroll",
    "Invincible": "Prime Video",
    "Jujutsu Kaisen": "Crunchyroll",
    "King Of The Hill": "Disney Plus",
    "Naruto": "Crunchyroll",
    "One Piece": "Crunchyroll",
    "Rick And Morty": "HBO Max",
    "Snoopy": "Disney Plus",
    "Solo Leveling S1": "Crunchyroll",
    "Solo Leveling S2": "Crunchyroll",
    "Soul Eater": "Crunchyroll",
    "Squid Game": "Netflix",
    "Stranger Things": "Netflix",
    "The Boys": "Prime Video",
    "The Classics": "Prime Video",
    "The Mighty Nein": "Prime Video",
    "Voltron Legendary Defender": "Netflix",
    "Witch Hat Atelier": "Crunchyroll",
}

CATEGORY_SLUGS = {
    "Netflix": "netflix",
    "Disney Plus": "disney-plus",
    "Prime Video": "prime-video",
    "Crunchyroll": "crunchyroll",
    "HBO Max": "hbo-max",
}


def fetch_json(url):
    request = urllib.request.Request(url, headers={"User-Agent": "streaming-character-avatars"})
    with urllib.request.urlopen(request, timeout=30) as response:
        return json.load(response)


def slugify(value):
    normalized = unicodedata.normalize("NFKD", value)
    ascii_value = normalized.encode("ascii", "ignore").decode("ascii").lower()
    slug = re.sub(r"[^a-z0-9]+", "-", ascii_value).strip("-")
    return slug or "unknown"


def safe_folder_name(value):
    cleaned = re.sub(r'[<>:"/\\|?*]', "", value).rstrip(". ")
    return cleaned or "Unknown"


def source_asset_path(url):
    parsed = urllib.parse.urlparse(url)
    path = urllib.parse.unquote(parsed.path)
    markers = (
        f"/{SOURCE_OWNER}/{SOURCE_REPO}/blob/main/",
        f"/{SOURCE_OWNER}/{SOURCE_REPO}/main/",
        f"/{SOURCE_OWNER}/{SOURCE_REPO}/refs/heads/main/",
    )
    for marker in markers:
        if marker in path:
            return path.split(marker, 1)[1]
    raise ValueError(f"Image URL is not in the expected source repository: {url}")


def pinned_image_url(path):
    encoded_path = urllib.parse.quote(path, safe="/")
    return f"{SOURCE_ROOT}/{SOURCE_COMMIT}/{encoded_path}"


def source_pack_url(path):
    encoded_path = urllib.parse.quote(path, safe="/")
    return f"{SOURCE_ROOT}/{SOURCE_COMMIT}/{encoded_path}"


def write_json(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        json.dumps(value, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


def category_for(pack_path):
    if pack_path.startswith("Disney+/"):
        return "Disney Plus"
    collection = pack_path.split("/", 1)[0]
    try:
        return COLLECTION_CATEGORIES[collection]
    except KeyError as error:
        raise ValueError(f"No category mapping for source pack: {pack_path}") from error


def main():
    tree_url = (
        f"https://api.github.com/repos/{SOURCE_OWNER}/{SOURCE_REPO}"
        f"/git/trees/{SOURCE_COMMIT}?recursive=1"
    )
    tree = fetch_json(tree_url)
    pack_paths = sorted(
        item["path"]
        for item in tree["tree"]
        if item["path"].rsplit("/", 1)[-1] in ("pack.json", "json.pack")
    )
    if tree.get("truncated"):
        raise RuntimeError("The source repository tree response was truncated.")

    collections = []
    avatars = []
    used_ids = set()

    for pack_path in pack_paths:
        pack_url = source_pack_url(pack_path)
        pack = fetch_json(pack_url)
        show = pack.get("title")
        if not show or not isinstance(pack.get("images"), list):
            raise ValueError(f"Invalid pack metadata: {pack_path}")
        category = category_for(pack_path)
        category_slug = CATEGORY_SLUGS[category]
        collection_slug = f"{category_slug}-{slugify(show)}"
        collection_avatars = []

        for image in pack["images"]:
            name = image.get("name")
            original_url = image.get("url")
            if not name or not original_url:
                raise ValueError(f"Missing character name or image URL in {pack_path}")
            asset_path = source_asset_path(original_url)
            character_id = f"{slugify(show)}-{slugify(name)}"
            if character_id in used_ids:
                character_id = f"{category_slug}-{character_id}"
            if character_id in used_ids:
                raise ValueError(f"Duplicate avatar ID: {character_id}")
            used_ids.add(character_id)

            avatar = {
                "id": character_id,
                "name": name,
                "character": name,
                "show": show,
                "category": category,
                "image": pinned_image_url(asset_path),
                "source": SOURCE_LABEL,
                "license": LICENSE_STATUS,
                "originalId": Path(asset_path).stem,
                "sourceUrl": original_url,
                "sourceAssetPath": asset_path,
                "sourcePack": pack_url,
            }
            avatars.append(avatar)
            collection_avatars.append(avatar)

        collections.append(
            {
                "slug": collection_slug,
                "name": show,
                "category": category,
                "categorySlug": category_slug,
                "sourcePack": pack_url,
                "avatarCount": len(collection_avatars),
                "avatars": collection_avatars,
            }
        )

        write_json(
            OUTPUT / "api" / "collections" / f"{collection_slug}.json",
            collection_avatars,
        )
        write_json(
            OUTPUT
            / "avatar-library"
            / category
            / safe_folder_name(show)
            / "source.json",
            {
                "collection": show,
                "category": category,
                "source": SOURCE_LABEL,
                "sourcePack": pack_url,
                "license": LICENSE_STATUS,
                "redistribution": "reference-only",
                "avatars": collection_avatars,
            },
        )

    if len(pack_paths) != len(collections):
        raise RuntimeError("One or more source packs were not processed.")

    category_avatars = defaultdict(list)
    category_collections = defaultdict(list)
    for avatar in avatars:
        category_avatars[avatar["category"]].append(avatar)
    for collection in collections:
        category_collections[collection["category"]].append(collection)

    for category, category_slug in CATEGORY_SLUGS.items():
        write_json(OUTPUT / "api" / f"{category_slug}.json", category_avatars[category])

    write_json(OUTPUT / "api" / "avatars.json", avatars)
    write_json(
        OUTPUT / "api" / "categories.json",
        [
            {
                "name": category,
                "slug": slug,
                "collectionCount": len(category_collections[category]),
                "avatarCount": len(category_avatars[category]),
            }
            for category, slug in CATEGORY_SLUGS.items()
        ],
    )
    write_json(
        OUTPUT / "api" / "collections.json",
        [
            {key: value for key, value in collection.items() if key != "avatars"}
            for collection in collections
        ],
    )

    category_sections = []
    for category, slug in CATEGORY_SLUGS.items():
        names = sorted(
            collection["name"]
            for collection in category_collections[category]
        )
        category_sections.append(
            f"### {category} ({len(names)} collections, "
            f"{len(category_avatars[category])} image references)\n\n"
            + ", ".join(names)
            + f"\n\nCategory API: `api/{slug}.json`."
        )

    readme = f"""# Streaming Character Avatars

A reference-only catalog of every avatar in the public
[Fusion Profile Avatars source repository](https://github.com/{SOURCE_OWNER}/{SOURCE_REPO}).
This repository contains **{len(collections)} collections** and **{len(avatars)} metadata
records**. It does not redistribute the character artwork: no image files are included.

## Rights and image hosting

The source repository has no license or permission statement covering redistribution
of its images. Accordingly, **0 image files are republished here**. The API preserves
the source pack metadata, original image URL, source asset path, and a commit-pinned
direct image URL. Referencing a public URL does not grant permission to display,
download, or redistribute its artwork. Obtain authorization from the relevant
rights holders before production use. Source-hosted URLs can disappear if the source
repository changes or is removed.

## Categories and collections

{chr(10).join(category_sections)}

The complete collection index is available at `api/collections.json`.

## Base44 / static JSON API

All JSON files in `api/` are public static files and require no GitHub API
authentication. Use the `raw.githubusercontent.com` endpoints:

```javascript
const response = await fetch(
  "https://raw.githubusercontent.com/rexxty0941/streaming-character-avatars/main/api/avatars.json"
);
const avatars = await response.json();
```

Retrieve by category:

```text
https://raw.githubusercontent.com/rexxty0941/streaming-character-avatars/main/api/netflix.json
https://raw.githubusercontent.com/rexxty0941/streaming-character-avatars/main/api/disney-plus.json
https://raw.githubusercontent.com/rexxty0941/streaming-character-avatars/main/api/prime-video.json
https://raw.githubusercontent.com/rexxty0941/streaming-character-avatars/main/api/crunchyroll.json
https://raw.githubusercontent.com/rexxty0941/streaming-character-avatars/main/api/hbo-max.json
```

Each category file is an array of avatar records. Filter a show or movie client-side
using its `show` field, for example:

```javascript
const strangerThings = avatars.filter(
  avatar => avatar.show === "Stranger Things"
);
```

Collection-specific arrays are in `api/collections/`. Find their slugs in
`api/collections.json`; for example, the Stranger Things API is
`api/collections/netflix-stranger-things.json`.

Each record includes `id`, `name`, `character`, `show`, `category`, `image`,
`source`, `license`, `originalId`, `sourceUrl`, `sourceAssetPath`, and `sourcePack`.
The `image` field points to the original source repository at a pinned commit, not
to an image hosted by this repository. GitHub raw files are publicly readable and
generally cross-origin accessible; GitHub does not provide an API uptime guarantee.

## Organized metadata

`avatar-library/<category>/<collection>/source.json` contains each collection's
source pack, rights status, and avatar metadata. Image binaries are deliberately
omitted pending clear redistribution permission.

## Adding collections

1. Confirm the new artwork has explicit redistribution permission before adding
   image files. Otherwise add source URLs and provenance only.
2. Add the collection's pack metadata path and service category to
   `scripts/build_catalog.py`.
3. Run `python scripts/build_catalog.py` from the repository root.
4. Review the generated category, collection, and master JSON files and confirm
   every source URL and character name against the pack metadata.

The build script never downloads or copies image binaries.
"""
    (OUTPUT / "README.md").write_text(readme, encoding="utf-8")
    (OUTPUT / ".gitattributes").write_text("*.json text eol=lf\n", encoding="utf-8")

    script_copy = OUTPUT / "scripts" / "build_catalog.py"
    script_copy.parent.mkdir(parents=True, exist_ok=True)
    if Path(__file__).resolve() != script_copy.resolve():
        shutil.copy2(Path(__file__).resolve(), script_copy)
    print(
        json.dumps(
            {
                "collections": len(collections),
                "avatars": len(avatars),
                "categories": len(CATEGORY_SLUGS),
                "redistributedImages": 0,
                "output": str(OUTPUT),
            },
            indent=2,
        )
    )


if __name__ == "__main__":
    main()
