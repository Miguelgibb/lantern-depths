# Lantern Depths

A turn-based pixel-art dungeon crawler for phones.

- `game/index.html` is the whole game. Change it here.
- `build.py` makes the website and the Android app from it. See the notes at the top of that file.
- `site/` is what the download page serves.

For a new release, raise `VERSION`, run `python3 build.py all`, and commit the result.
The signing key is not in this repository. Android only accepts updates signed with the same key.

The font is Press Start 2P, under the SIL Open Font License (`site/play/FONT-LICENSE.txt`).
