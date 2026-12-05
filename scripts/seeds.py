#!/usr/bin/env python3
"""Build a seed corpus for one target from its crate's own published tests.

Downloads the crate tarball from static.crates.io and pulls the string
literals out of its test sources, its examples, and any inline test module, then
writes them as seed inputs. The inputs come from the crate itself, so the corpus
starts near what the parser is meant to accept instead of starting from nothing.

usage: seeds.py <crate> <version> <outdir>
"""

import io
import os
import re
import sys
import tarfile
import urllib.request

LIMIT = 300
MAX_INPUT = 4096
STRUCTURAL = re.compile(r"[0-9=&\[\]()<>;,.]")


def unescape(s):
    return (s.replace("\\\\", "\\")
             .replace('\\"', '"')
             .replace("\\n", "\n")
             .replace("\\t", "\t"))


def plausible(s):
    """Drop Rust identifiers and format templates; keep things that look like input."""
    if len(s) < 2 or "::" in s or "{" in s or "}" in s:
        return False
    return bool(STRUCTURAL.search(s))


def literals(text):
    for m in re.finditer(r'"((?:[^"\\\n]|\\.){1,2000})"', text):
        s = unescape(m.group(1))
        if plausible(s):
            yield s


def candidate_text(path, text):
    """Return the part of a source file worth mining, or None."""
    if path.startswith(("tests/", "examples/")):
        return text
    if path.startswith("src/"):
        cut = text.find("#[cfg(test)]")
        return text[cut:] if cut >= 0 else None
    return None


def main(crate, version, outdir):
    url = "https://static.crates.io/crates/{0}/{0}-{1}.crate".format(crate, version)
    req = urllib.request.Request(url, headers={"User-Agent": "rust-fuzz-rig"})
    with urllib.request.urlopen(req, timeout=120) as r:
        blob = r.read()

    seen = set()
    written = 0
    os.makedirs(outdir, exist_ok=True)

    with tarfile.open(fileobj=io.BytesIO(blob), mode="r:gz") as tf:
        for member in tf.getmembers():
            if written >= LIMIT:
                break
            if not member.isfile() or member.size > 2_000_000:
                continue
            path = member.name.split("/", 1)[-1]
            if not path.endswith((".rs", ".txt", ".json", ".ini", ".wkt")):
                continue
            text = candidate_text(path, tf.extractfile(member).read().decode("utf-8", "replace"))
            if text is None:
                continue
            for s in literals(text):
                b = s.encode("utf-8")
                if not (1 <= len(b) <= MAX_INPUT) or b in seen:
                    continue
                seen.add(b)
                written += 1
                with open(os.path.join(outdir, "seed-{:04d}".format(written)), "wb") as f:
                    f.write(b)
                if written >= LIMIT:
                    break

    print("{} {}: {} seeds -> {}".format(crate, version, written, outdir))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
