"""QQ Music downloads. Install with: python -m pip install -U yt-dlp"""

import argparse
import re
import subprocess
import sys
from pathlib import Path
from urllib.parse import urlsplit

QQ_MUSIC = "https://y.qq.com/n/ryqq"
DEFAULT_PLAYLIST = "9630613589"


def qq_url(value, kind, id_pattern):
    if re.fullmatch(id_pattern, value):
        return f"{QQ_MUSIC}/{kind}/{value}"

    url = urlsplit(value)
    match = re.fullmatch(
        rf"/n/ryqq(?:_v2)?/{kind}/({id_pattern})/?", url.path
    )
    if url.scheme in ("http", "https") and url.netloc == "y.qq.com" and match:
        return f"{QQ_MUSIC}/{kind}/{match[1]}"
    raise ValueError(f"Invalid QQ Music {kind} link or ID: {value}")


def main():
    parser = argparse.ArgumentParser(description="Download songs from QQ Music.")
    parser.add_argument("songs", nargs="*", help="song MIDs or QQ Music song links")
    parser.add_argument(
        "-p", "--playlist", nargs="?", const=DEFAULT_PLAYLIST,
        help=f"playlist ID or link (defaults to {DEFAULT_PLAYLIST} with -p alone)",
    )
    parser.add_argument("-o", "--output", type=Path, default=Path.home() / "Music")
    parser.add_argument("--cookies", type=Path, help="optional Netscape cookie file")
    args = parser.parse_args()

    if not args.songs and args.playlist is None:
        parser.print_help()
        return 0

    try:
        urls = [qq_url(song, "songDetail", r"[A-Za-z0-9]{10,20}") for song in args.songs]
        if args.playlist is not None:
            urls.append(qq_url(args.playlist, "playlist", r"[0-9]+"))
    except ValueError as error:
        parser.error(str(error))

    command = [
        sys.executable, "-m", "yt_dlp", "--ignore-config",
        "--no-abort-on-error", "--no-overwrites", "--socket-timeout", "30",
        "-f", "bestaudio/best", "-P", str(args.output.expanduser()),
        "-o", "%(title)s [%(id)s].%(ext)s",
    ]
    if args.cookies is not None:
        cookies = args.cookies.expanduser()
        if not cookies.is_file():
            parser.error(f"Cookie file does not exist: {cookies}")
        command.extend(["--cookies", str(cookies)])

    try:
        return subprocess.call([*command, "--", *dict.fromkeys(urls)])
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    raise SystemExit(main())
