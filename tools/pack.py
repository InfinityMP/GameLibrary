"""Checks the game library and packs it as the launcher downloads it: out/<id>.zip for each game and out/library.json,
which says where each one is, its size and its SHA-256.

The archives are the same bytes whenever the files are (names sorted, no dates), so a launcher downloads only the games
that changed.

Usage:
  python tools/pack.py           check, then write out/
  python tools/pack.py --check   check only
"""

import hashlib
import json
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "out"
REPO = "InfinityMP/GameLibrary"
ART = ("square", "hero", "logo", "cover")


def files_of(game: Path) -> list[Path]:
    return sorted([game / "recomplauncher.json", game / "infinity.json", *(game / "art").glob("*.png"), *(game / "i18n").glob("*.lang")],
                  key=lambda p: p.relative_to(game).as_posix())


def problems(library: dict) -> list[str]:
    out = []
    if library.get("format") != 1 or not isinstance(library.get("revision"), int) or library["revision"] < 1:
        out.append("library.json: needs format 1 and a revision from 1")
    ids = library.get("games", [])
    if len(set(ids)) != len(ids):
        out.append("library.json: a game is listed twice")
    for folder in ROOT.iterdir():
        if (folder / "infinity.json").is_file() and folder.name not in ids:
            out.append(f"{folder.name}: not listed in library.json")
    for gid in ids:
        game = ROOT / gid
        if not re.fullmatch(r"[a-z0-9_-]{1,40}", gid):
            out.append(f"{gid}: an id is lower-case letters, digits, - and _")
        data = {}
        for name in ("recomplauncher.json", "infinity.json"):
            try:
                data[name] = json.loads((game / name).read_text(encoding="utf-8"))
            except (OSError, ValueError) as e:
                out.append(f"{gid}/{name}: {e}")
        if len(data) < 2:
            continue
        profile = data["infinity.json"]
        if profile.get("id") != gid:
            out.append(f"{gid}/infinity.json: its id is {profile.get('id')!r}")
        if profile.get("channel") not in ("official", "fork"):
            out.append(f"{gid}/infinity.json: channel is \"official\" (another author's recomp) or \"fork\" (Infinity's build)")
        if profile.get("stage", "released") not in ("soon", "beta", "released"):
            out.append(f"{gid}/infinity.json: stage is \"soon\", \"beta\" or \"released\"")
        if profile.get("stage") == "soon" and tuple(int(n) for n in profile.get("min_launcher", "0").split(".")) < (0, 1, 9):
            out.append(f"{gid}/infinity.json: a game coming soon needs min_launcher 0.1.9 or later (older launchers would offer it)")
        assets = [a for group in profile.get("packages", {}).values() for a in group]
        assets += [profile["mod"]["asset"]] if profile.get("mod") else []
        for a in assets: # never downloaded unchecked
            if not re.fullmatch(r"[0-9a-f]{64}", a.get("sha256", "")) or not a.get("size"):
                out.append(f"{gid}: {a.get('name')} has no SHA-256 or size")
        for kind in ART:
            png = game / "art" / f"{kind}.png"
            if not png.is_file() or png.read_bytes()[:8] != b"\x89PNG\r\n\x1a\n":
                out.append(f"{gid}/art/{kind}.png: not there, or not a PNG")
    return out


def pack(game: Path, to: Path) -> None:
    with zipfile.ZipFile(to, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for file in files_of(game):
            info = zipfile.ZipInfo(file.relative_to(game).as_posix(), (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.create_system = 3  # the same on every system
            info.external_attr = 0o644 << 16
            z.writestr(info, file.read_bytes())


def main() -> int:
    library = json.loads((ROOT / "library.json").read_text(encoding="utf-8"))
    wrong = problems(library)
    for p in wrong:
        print(p)
    texts = subprocess.run([sys.executable, str(ROOT / "tools/game_texts.py"), "--check"], check=False).returncode
    if wrong or texts:
        return 1
    print(f"revision {library['revision']}: {len(library['games'])} games, nothing wrong")
    if "--check" in sys.argv[1:]:
        return 0
    OUT.mkdir(exist_ok=True)
    entries = []
    for gid in library["games"]:
        zip_file = OUT / f"{gid}.zip"
        pack(ROOT / gid, zip_file)
        data = zip_file.read_bytes()
        entry = {"id": gid, "url": f"https://github.com/{REPO}/releases/download/r{library['revision']}/{gid}.zip",
                 "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}
        oldest = json.loads((ROOT / gid / "infinity.json").read_text(encoding="utf-8")).get("min_launcher")
        if oldest:
            entry["min_launcher"] = oldest
        entries.append(entry)
        print(f"{gid}: {len(data):,} bytes")
    index = {"format": 1, "revision": library["revision"], "games": entries}
    (OUT / "library.json").write_bytes((json.dumps(index, indent=2) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
