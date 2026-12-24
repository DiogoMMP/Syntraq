#!/usr/bin/env python3
"""Make a plain .docx out of a Word template (.docx, .dotx, .dotm, .docm). Standard library only.

    python scripts/word_template.py <template> <new.docx>

Drops the macros and the custom ribbon, and marks the main part as a document instead of a template, so
Word opens the copy as an ordinary file. Styles, headers, images and text stay. The template is never
changed and an existing file is never overwritten.
"""
import argparse
import re
import sys
import zipfile
from pathlib import Path

DOCUMENT = "application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"
MAIN_TYPES = (
    "application/vnd.openxmlformats-officedocument.wordprocessingml.template.main+xml",
    "application/vnd.ms-word.template.macroEnabledTemplate.main+xml",
    "application/vnd.ms-word.document.macroEnabled.main+xml",
)
MACRO_PART = re.compile(r"^(word/(_rels/)?vba(Project|Data)|customUI/|userCustomization/)", re.IGNORECASE)
RELATIONSHIP = re.compile(r"<Relationship\b[^>]*?(?:/>|>\s*</Relationship>)")
OVERRIDE = re.compile(r"<Override\b[^>]*?(?:/>|>\s*</Override>)")
MACRO_REL = re.compile(r'Type="[^"]*/(vbaProject|wordVbaData|extensibility|userCustomization)"')


def clean(name: str, data: bytes) -> bytes:
    if name == "[Content_Types].xml":
        text = data.decode("utf-8")
        for t in MAIN_TYPES:
            text = text.replace(f'"{t}"', f'"{DOCUMENT}"')

        def keep(m):
            part = re.search(r'PartName="/([^"]*)"', m.group(0))
            return "" if part and MACRO_PART.match(part.group(1)) else m.group(0)
        return OVERRIDE.sub(keep, text).encode("utf-8")
    if name.endswith(".rels"):
        text = data.decode("utf-8")
        return RELATIONSHIP.sub(lambda m: "" if MACRO_REL.search(m.group(0)) else m.group(0), text).encode("utf-8")
    return data


def convert(template: Path, target: Path) -> None:
    with zipfile.ZipFile(template) as src:
        if "word/document.xml" not in src.namelist():
            raise ValueError(f"{template.name} is not a Word file")
        parts = [(i.filename, clean(i.filename, src.read(i))) for i in src.infolist() if not i.is_dir() and not MACRO_PART.match(i.filename)]
    with zipfile.ZipFile(target, "x", zipfile.ZIP_DEFLATED) as out:
        for name, data in parts:
            out.writestr(name, data)


def main() -> int:
    ap = argparse.ArgumentParser(description="Make a plain .docx out of a Word template.")
    ap.add_argument("template", type=Path)
    ap.add_argument("target", type=Path)
    args = ap.parse_args()
    if args.target.suffix.lower() != ".docx":
        ap.error("the new file must end in .docx")
    try:
        convert(args.template, args.target)
    except FileExistsError:
        print(f"{args.target} already exists: choose another name.", file=sys.stderr)
        return 1
    except (OSError, ValueError, zipfile.BadZipFile) as e:
        print(f"Cannot convert the template: {e}", file=sys.stderr)
        return 1
    print(f"Created {args.target}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
