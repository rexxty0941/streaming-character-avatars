# Streaming Character Avatars

A reference-only catalog of every avatar in the public
[Fusion Profile Avatars source repository](https://github.com/eueueue292/Fusion-Profile-Avatars).
This repository contains **47 collections** and **659 metadata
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

### Netflix (8 collections, 85 image references)

Avatar: The Last Airbender, Big Mouth, Black Mirror, BoJack Horseman, Cyberpunk Edgerunners, Squid Game, Stranger Things, Voltron Legendary Defender

Category API: `api/netflix.json`.
### Disney Plus (14 collections, 269 image references)

Animation, Avatar, Classics, Kids, King Of The Hill, Marvel, Muppets, NatGeo, Pixar, Snoopy, Star Wars, TV, The Simpsons, X-Men

Category API: `api/disney-plus.json`.
### Prime Video (6 collections, 82 image references)

Fallout, Hazbin Hotel, Invincible, The Boys, The Classics, The Mighty Nein

Category API: `api/prime-video.json`.
### Crunchyroll (17 collections, 202 image references)

Attack On Titan, Bleach, Chainsaw Man, Crunchyroll Classic Collection, Death Note, Dragon Ball DAIMA, Frieren Beyond Journey's End, Gachiakuta, Hell's Paradise, Hunter X Hunter, Jujutsu Kaisen, Naruto, One Piece, Solo Leveling S1, Solo Leveling S2, Soul Eater, Witch Hat Atelier

Category API: `api/crunchyroll.json`.
### HBO Max (2 collections, 21 image references)

Harry Potter, Rick And Morty

Category API: `api/hbo-max.json`.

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
