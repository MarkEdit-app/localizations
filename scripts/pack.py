"""Validate an editable translation and optionally write a local MarkEdit pack."""

import argparse
import json
import plistlib
import re
import sys
from pathlib import Path


REFERENCE = Path(__file__).resolve().parents[1] / "reference.json"
LANGUAGE = re.compile(r"[a-z]{2,3}(?:-[A-Za-z0-9]{2,8})*")
MENU_ID = re.compile(r"[A-Za-z0-9][A-Za-z0-9_-]*\.title")
TOKEN = re.compile(r"%(?:[1-9]\$)?[d@]|%")

# XML forbids most control characters and normalizes carriage returns to newlines.
UNSAFE_XML_TEXT = re.compile(r"[\x00-\x08\x0b-\x1f\ufffe\uffff]")
SNIPPETS = {"title": "[]", "Column": "|", "Item": "|"}


def unique_keys(pairs):
    result = {}
    for key, value in pairs:
        if key in result:
            raise ValueError(f"duplicate key: {key!r}")
        result[key] = value

    return result


def read_json(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"), object_pairs_hook=unique_keys)
    except ValueError as error:
        raise ValueError(f"{path}: {error}") from error


def check_reference(reference):
    if not isinstance(reference, dict) or not isinstance(reference.get("labels"), dict):
        raise ValueError("reference.json: expected a labels object")
    if not isinstance(reference.get("menu"), dict) or not reference["menu"]:
        raise ValueError("reference.json: expected a nonempty menu object")

    for section in ("labels", "menu"):
        for key, entry in reference[section].items():
            comments = entry.get("comments") if isinstance(entry, dict) else None
            if not isinstance(comments, list) or not all(isinstance(c, str) and c.strip() for c in comments):
                raise ValueError(f"reference.json: {section} entry {key!r} needs a list of comments")

    owners = {}
    for path, entry in reference["menu"].items():
        identifiers = entry.get("ids")
        if not isinstance(identifiers, list) or not identifiers:
            raise ValueError(f"reference.json: {path!r} needs a nonempty list of menu IDs")
        for identifier in identifiers:
            if not isinstance(identifier, str) or not MENU_ID.fullmatch(identifier):
                raise ValueError(f"reference.json: invalid menu ID {identifier!r} for {path!r}")
            if identifier in owners:
                raise ValueError(
                    f"reference.json: duplicate menu ID {identifier!r} in {owners[identifier]!r} and {path!r}"
                )

            owners[identifier] = path


def check_label(key, value):
    if key in SNIPPETS:
        forbidden = SNIPPETS[key] + "{}\\"
        if value.splitlines() != [value] or any(c in value for c in forbidden):
            raise ValueError(f"{key!r}: unsafe Markdown or snippet delimiter")

    # MarkEdit accepts either the original sequence or fully numbered arguments.
    expected = TOKEN.findall(key)
    actual = TOKEN.findall(value)

    if not expected:
        if any(token != "%" for token in actual):
            raise ValueError(f"{key!r}: unexpected placeholder")
        return

    numbered = [f"%{index}${token[-1]}" for index, token in enumerate(expected, 1)]
    if "%" in expected or (actual != expected and sorted(actual) != numbered):
        raise ValueError(f"{key!r}: expected {expected} or numbered {numbered}, found {actual}")


def compile_pack(language, source, reference):
    if not LANGUAGE.fullmatch(language):
        raise ValueError(f"invalid language identifier: {language!r}")
    if not isinstance(source, dict) or source.keys() != {"labels", "menu"}:
        raise ValueError("expected exactly two objects: labels and menu")

    check_reference(reference)
    pack = {"version": 1, "language": language, "labels": {}, "menu": {}}

    for section in ("labels", "menu"):
        if not isinstance(source[section], dict):
            raise ValueError(f"{section} must be an object")

        for key, value in source[section].items():
            if key not in reference[section]:
                raise ValueError(f"unknown {section} key: {key!r}")
            if not isinstance(value, str) or not value.strip():
                raise ValueError(f"{key!r}: supply a nonblank string or omit the key")
            if match := UNSAFE_XML_TEXT.search(value):
                raise ValueError(f"{key!r}: XML cannot preserve U+{ord(match.group()):04X}")
            if len(value.encode("utf-8")) > 8192:
                print(f"warning: {key!r} exceeds 8 KiB", file=sys.stderr)
            if section == "labels":
                check_label(key, value)
                pack["labels"][key] = value
            else:
                for identifier in reference["menu"][key]["ids"]:
                    pack["menu"][identifier] = value

        # Keep metadata first and translation keys stable across source reordering.
        pack[section] = dict(sorted(pack[section].items()))

    if not pack["labels"] and not pack["menu"]:
        raise ValueError("translate at least one label or menu title")
    data = plistlib.dumps(pack, fmt=plistlib.FMT_XML, sort_keys=False)

    if len(data) > 1_048_576:
        print("warning: language pack exceeds 1 MiB", file=sys.stderr)

    return data


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path, help="translations/<language>.json")
    parser.add_argument("-o", "--output", type=Path, help="optional local .markeditlang file")
    args = parser.parse_args()

    if args.source.suffix != ".json":
        parser.error("expected a .json source")
    if args.output and args.output.suffix != ".markeditlang":
        parser.error("expected a .markeditlang output")

    try:
        reference = read_json(REFERENCE)
        source = read_json(args.source)
        data = compile_pack(args.source.stem, source, reference)
        if args.output:
            args.output.write_bytes(data)
    except (OSError, ValueError) as error:
        parser.error(str(error))

    coverage = ", ".join(
        f"{len(source[key])}/{len(reference[key])} {key}" for key in ("labels", "menu")
    )

    print(f"{args.source}: {coverage}, {len(data)} bytes")


if __name__ == "__main__":
    main()
