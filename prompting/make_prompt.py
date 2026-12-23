#!/usr/bin/env python3
"""Check a layout draft and print the one-line MOSS-Image prompt.

Usage: make_prompt.py draft.json [--no-style]
Same rules, rounding and output as MOSS's own prompt compiler. Python 3 only, no packages.
"""
import json, math, re, sys

# The Life LoRA's style tags. They must be the words the LoRA was trained with, so change them only here.
STYLE_TAGS = ["life_illustration", "flat vector illustration", "no outlines", "no gradients",
              "flat tone steps", "faceless figures", "white background"]
STYLE_WORDS = r"\b(photo\w*|realistic|3d|gradients?|outlines?|shad(?:ing|ows?)|vector|cartoon|anime|minimal(?:ist)?)\b"
FACE_WORDS = r"\b(smil\w*|grin\w*|frown\w*|eyes?|nose|mouth|lips|eyebrows?|facial expression)\b"


class Bad(Exception):
    pass


def need(ok, msg):
    if not ok:
        raise Bad(msg)


def no_repeats(pairs):
    seen = {}
    for k, v in pairs:
        need(k not in seen, f"Duplicate JSON key: {k}")
        seen[k] = v
    return seen


def fields(v, allowed, required, where):
    need(isinstance(v, dict), f"{where} must be an object")
    need(not set(v) - allowed, f"{where}: unknown fields {sorted(set(v) - allowed)}")
    need(not required - set(v), f"{where}: missing fields {sorted(required - set(v))}")


def text(v, where):
    need(isinstance(v, str) and v.strip(), f"{where} must be nonempty text")
    return v


def texts(v, where):
    need(isinstance(v, list), f"{where} must be an array")
    return [text(x, f"{where}[{i}]") for i, x in enumerate(v)]


def centred(box, w, h, where):
    need(isinstance(box, list) and len(box) == 4, f"{where} must be [left, top, right, bottom]")
    need(all(type(n) in (int, float) and math.isfinite(n) for n in box), f"{where} must contain four finite numbers")
    x1, y1, x2, y2 = box
    need(x1 < x2 and y1 < y2, f"{where} must have positive width and height")
    need(0 <= x1 and x2 <= w and 0 <= y1 and y2 <= h, f"{where} exceeds the {w}x{h} canvas")
    lo, hi = (lambda v: math.floor(round(v, 9))), (lambda v: math.ceil(round(v, 9)))
    return [lo(y1) - h // 2, lo(x1) - w // 2, hi(y2) - h // 2, hi(x2) - w // 2]


def compile_draft(d, style=True):
    root = {"width", "height", "bbox_coord_space", "bbox_format", "summary", "items"}
    fields(d, root, root, "Layout draft")
    w, h = d["width"], d["height"]
    for n, v in (("width", w), ("height", h)):
        need(type(v) is int and v > 0 and v % 16 == 0, f"{n} must be a positive integer multiple of 16")
    need(d["bbox_coord_space"] == "abs", "Draft bbox_coord_space must be abs")
    need(d["bbox_format"] == "xyxy", "Draft bbox_format must be xyxy")
    s = d["summary"]
    fields(s, {"caption", "meta", "canvas", "palette"}, {"caption"}, "summary")
    meta = texts(s.get("meta", []), "summary.meta")
    if style:
        meta = STYLE_TAGS + [m for m in meta if m not in STYLE_TAGS]
    out = {}
    if meta:
        out["meta"] = meta
    if "canvas" in s:
        need(s["canvas"] in ("single", "multi_panel", "collage"), "summary.canvas must be single, multi_panel or collage")
        out["canvas"] = s["canvas"]
    out["caption"] = text(s["caption"], "summary.caption")
    if "palette" in s:
        out["palette"] = texts(s["palette"], "summary.palette")
    need(isinstance(d["items"], list) and d["items"], "items must be a nonempty flat array")
    items = []
    for i, it in enumerate(d["items"]):
        at = f"items[{i}]"
        fields(it, {"label", "caption", "bbox", "text", "tags", "palette"}, {"label", "caption", "bbox"}, at)
        need(it["label"] in ("object", "character", "text"), f"{at}.label must be object, character or text")
        need(it["label"] != "text" or "text" in it, f"{at}: text items require literal text")
        o = {"label": it["label"], "caption": text(it["caption"], f"{at}.caption")}
        if "text" in it:
            o["text"] = text(it["text"], f"{at}.text")
        for k in ("tags", "palette"):
            if k in it:
                o[k] = texts(it[k], f"{at}.{k}")
        o["bbox"] = centred(it["bbox"], w, h, f"{at}.bbox")
        items.append(o)
    return {"summary": out, "items": items, "bbox_coord_space": "abs_centralized", "bbox_format": "yxyx"}


def warnings(d):
    w, h, out = d["width"], d["height"], []
    area = w * h
    if not 800_000 <= area <= 1_300_000:
        out.append(f"canvas {w}x{h} is far from one megapixel; use a size from the table")
    for where, c in [("summary", d["summary"]["caption"])] + [(f"items[{i}]", x["caption"]) for i, x in enumerate(d["items"])]:
        for rx, why in ((STYLE_WORDS, "style word; the tags bring the style"), (FACE_WORDS, "face detail; figures have no facial features")):
            for m in sorted({m.group(0).lower() for m in re.finditer(rx, c, re.I)}):
                out.append(f'{where}: "{m}" is a {why}')
    if len(d["items"]) > 8:
        out.append(f'{len(d["items"])} items; more than about six gets unreliable')
    for i, it in enumerate(d["items"]):
        x1, y1, x2, y2 = it["bbox"]
        if (x2 - x1) * (y2 - y1) < area * 0.004:
            out.append(f"items[{i}]: the box is very small")
        if it["label"] == "character" and re.search(r"\bstand(s|ing)?\b", it["caption"], re.I) and (y2 - y1) < 1.5 * (x2 - x1):
            out.append(f"items[{i}]: a standing person needs a tall, narrow box")
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if len(args) != 1:
        sys.exit(__doc__)
    try:
        with open(args[0], encoding="utf-8") as f:
            draft = json.load(f, object_pairs_hook=no_repeats)
        result = compile_draft(draft, "--no-style" not in sys.argv)
    except (Bad, json.JSONDecodeError, OSError) as e:
        sys.exit(f"ERROR: {e}")
    for m in warnings(draft):
        print("WARNING:", m, file=sys.stderr)
    print(f'Canvas: {draft["width"]} x {draft["height"]}', file=sys.stderr)
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
