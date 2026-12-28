"""Write a data file safely: a stop during the write cannot damage it, and only the owner of the process can read it."""
from __future__ import annotations

import os
import tempfile
from pathlib import Path


def write_safe(path: Path, data: str | bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=f".{path.stem}-")        # mode 600
    try:
        with os.fdopen(fd, "wb") as f:
            f.write(data.encode() if isinstance(data, str) else data)
        os.replace(tmp, path)
    except BaseException:
        os.unlink(tmp)
        raise
