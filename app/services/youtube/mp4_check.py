"""Is an MP4 finished? A file that ffmpeg is still writing looks like a video, but YouTube cannot process it.

Only the outer boxes are read, so it needs no ffmpeg (the upload jobs do not install it) and is instant."""

from __future__ import annotations

from pathlib import Path


def unfinished_mp4(path: Path) -> str | None:
    """Why the MP4 is not complete, or None when it is (or when it is not an MP4)."""
    size = path.stat().st_size
    boxes: list[bytes] = []
    with path.open("rb") as f:
        at = 0
        while at + 8 <= size:
            f.seek(at)
            head = f.read(16)
            length, kind = int.from_bytes(head[:4], "big"), head[4:8]
            if at == 0 and kind != b"ftyp":
                return None
            if length == 1:  # a big box: its real length comes after its name
                length = int.from_bytes(head[8:16], "big")
            elif length == 0:  # it goes on until the end of the file
                length = size - at
            if length < 8:
                return f"box {kind!r} at byte {at} is still open"
            boxes.append(kind)
            at += length
    if at != size:
        return f"the last box ends at byte {at}, but the file has {size}"
    missing = [name.decode() for name in (b"moov", b"mdat") if name not in boxes]
    return f"it has no {' or '.join(missing)} box" if missing else None
