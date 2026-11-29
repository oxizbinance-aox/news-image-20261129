#!/usr/bin/env python3
"""OCR density gate for NI29 v1 (parent re-run after card-11 tag fix).

Reads the rendered entry.png with RapidOCR and checks that the page is
actually readable by a machine: every story number 1-46 must show up as
its own token, and the page's headers must be recognised.

PASS bar: 46/46 numbers AND >= 8/10 headers. Any miss is printed so it
can be visually verified on the render before judging the gate.
"""
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

HEADERS = [
    ("kicker", [r"the\s*world\s*in\s*one\s*day"]),
    ("date", [r"sunday\s*29\s*november\s*2026"]),
    ("header count", [r"46\s*dated\s*stories"]),
    ("utc label", [r"sunday\s*in\s*utc"]),
    ("also", [r"also\s*on\s*sunday\s*29\s*november"]),
    ("map title", [r"where\s*it\s*happened"]),
    ("how sure", [r"how\s*sure"]),
    ("date check", [r"date\s*check"]),
    ("left out", [r"left\s*out"]),
    ("sources", [r"read\s*at"]),
]


def main():
    from rapidocr_onnxruntime import RapidOCR

    engine = RapidOCR()
    result, _ = engine(os.path.join(HERE, "entry.png"))
    if not result:
        print("OCR returned no text at all")
        sys.exit(1)
    raw = "\n".join(t for _, t, _ in result)
    text = re.sub(r"\s+", " ", raw.lower())
    print("OCR boxes:", len(result))

    found_numbers = []
    missing_numbers = []
    for n in range(1, 47):
        if re.search(r"(?<!\d)%d(?!\d)" % n, text):
            found_numbers.append(n)
        else:
            missing_numbers.append(n)
    print("numbers found: %d/46" % len(found_numbers))
    print("numbers missing:", missing_numbers)

    found_headers = []
    missing_headers = []
    for name, patterns in HEADERS:
        if all(re.search(p, text) for p in patterns):
            found_headers.append(name)
        else:
            missing_headers.append(name)
    print("headers found: %d/%d" % (len(found_headers), len(HEADERS)))
    print("headers missing:", missing_headers)

    ok = not missing_numbers and len(found_headers) >= 8
    print("OCR DENSITY GATE:", "PASS" if ok else "FAIL")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
