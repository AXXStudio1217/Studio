#!/usr/bin/env python3
"""asmcfg.py -- a tiny control-flow-graph extractor for assembly snippets.

Reads a small asm listing (x86-64 AT&T or AArch64), splits it into basic
blocks, and emits:
  * JSON  {"name", "arch", "blocks", "edges"}
  * a plain-text rendering (blocks / edges / one-line ASCII)
  * optional PNG (needs ../pngcanvas/pngcanvas.py)

Usage:
  python3 asmcfg.py examples/r287.asm --json out/r287-cfg.json \
          --txt out/r287-cfg.txt --png out/r287-cfg.png --name "r287 x86-64 CFG"

Scope (deliberately small):
  x86-64: labels, jmp / jcc (ja jae jb jbe je jne jz jnz jg jge jl jle js jns jo jno), ret
  AArch64: labels, b / b.cond / cbz / cbnz / tbz / tbnz / ret
  Leading 8-hex-digit machine code words and ; / # comments are skipped.
Anything else is kept as a plain instruction inside its block.
"""
import argparse
import json
import re
import sys
from pathlib import Path

X86_COND = {"ja", "jae", "jb", "jbe", "je", "jne", "jz", "jnz", "jg", "jge",
            "jl", "jle", "js", "jns", "jo", "jno", "jp", "jnp"}
ARM_COND = {"cbz", "cbnz", "tbz", "tbnz"}


def detect_arch(src):
    low = src.lower()
    if any(k in low for k in ("movz ", "b.ne", "b.eq", "cbz ", "cbnz ", "ldr ", "str ", "sub  sp", "mov  x")):
        return "aarch64"
    return "x86-64"


def parse_items(src, arch):
    items = []
    for line in src.splitlines():
        s = line.strip()
        if not s or s.startswith(";"):
            continue
        if arch == "aarch64":
            if ";" in s:
                s = s.split(";", 1)[0].strip()
        else:
            if "#" in s:
                s = s.split("#", 1)[0].strip()
        if not s:
            continue
        m = re.match(r"^[0-9A-Fa-f]{8}\s+(.*)$", s)
        if m:
            s = m.group(1).strip()
        m = re.match(r"^([A-Za-z_.$][\w.$]*):\s*(.*)$", s)
        if m:
            items.append(("label", m.group(1)))
            if m.group(2):
                items.append(("insn", m.group(2).strip()))
            continue
        items.append(("insn", s))
    return items


def term_kind(insn, arch):
    """Return ('cond'|'uncond'|'ret'|None, target_label_or_None)."""
    tok = insn.split()[0].lower() if insn.split() else ""
    if tok in ("ret", "retq"):
        return ("ret", None)
    if arch == "x86-64":
        if tok == "jmp":
            return ("uncond", insn.split()[-1])
        if tok in X86_COND:
            return ("cond", insn.split()[-1])
        return (None, None)
    # aarch64
    if tok == "b":
        return ("uncond", insn.split()[-1])
    if tok.startswith("b.") or tok in ARM_COND:
        return ("cond", insn.split()[-1].strip(","))
    return (None, None)


def build(items, arch):
    blocks = []
    labels = {}
    cur = None

    def new_block(lbl=None):
        b = {"id": lbl if lbl else None, "label": lbl, "insns": [], "term": None}
        blocks.append(b)
        if lbl:
            labels[lbl] = b
        return b

    for kind, val in items:
        if kind == "label":
            if cur is not None and not cur["insns"] and cur["term"] is None and cur["label"] is None:
                cur["id"] = val
                cur["label"] = val
                labels[val] = cur
            else:
                cur = new_block(val)
            continue
        if cur is None:
            cur = new_block()
        cur["insns"].append(val)
        k, _ = term_kind(val, arch)
        if k:
            cur["term"] = val
            cur = None

    n = 0
    for b in blocks:
        if b["id"] is None:
            b["id"] = "B%d" % n
            n += 1

    edges = []
    for i, b in enumerate(blocks):
        kind, target = term_kind(b["term"], arch) if b["term"] else (None, None)
        if kind == "ret":
            continue
        if kind in ("uncond", "cond") and target:
            tgt = labels.get(target)
            edges.append({"from": b["id"], "to": tgt["id"] if tgt else target,
                          "kind": kind, "label": b["term"].split()[0].lower()})
        if kind in (None, "cond") and i + 1 < len(blocks):
            edges.append({"from": b["id"], "to": blocks[i + 1]["id"], "kind": "fall", "label": "fallthrough"})

    return {
        "name": None,
        "arch": arch,
        "blocks": [{"id": b["id"], "label": b["label"], "insns": b["insns"], "term": b["term"]} for b in blocks],
        "edges": edges,
    }


def short(b):
    if b["term"]:
        return b["term"]
    if b["insns"]:
        return b["insns"][0]
    return ""


def to_text(g):
    out = ["# %s  [%s]" % (g["name"], g["arch"]), ""]
    out.append("## blocks (%d)" % len(g["blocks"]))
    for i, b in enumerate(g["blocks"]):
        out.append("%s  (%d insns): %s" % (b["id"], len(b["insns"]), short(b)))
    out.append("")
    out.append("## edges (%d)" % len(g["edges"]))
    for e in g["edges"]:
        out.append("%s -> %s  [%s %s]" % (e["from"], e["to"], e["kind"], e["label"]))
    out.append("")
    out.append("## ASCII")
    for e in g["edges"]:
        out.append("%-10s ---> %-10s (%s)" % (e["from"], e["to"], e["label"]))
    return "\n".join(out) + "\n"


def to_png(g, path):
    here = Path(__file__).resolve().parent
    sys.path.insert(0, str(here.parent / "pngcanvas"))
    import pngcanvas as P

    ids = [b["id"] for b in g["blocks"]]
    byid = {b["id"]: b for b in g["blocks"]}
    # shortest-path layering (BFS) from the entry block
    adj = {}
    for e in g["edges"]:
        adj.setdefault(e["from"], []).append(e["to"])
    lvl = {ids[0]: 0}
    queue = [ids[0]]
    while queue:
        cur = queue.pop(0)
        for nxt in adj.get(cur, []):
            if nxt not in lvl:
                lvl[nxt] = lvl[cur] + 1
                queue.append(nxt)
    for i in ids:
        lvl.setdefault(i, 0)
    levels = {}
    for i in ids:
        levels.setdefault(lvl.get(i, 0), []).append(i)

    bw, bh, gx, gy, m = 230, 62, 90, 80, 28
    nlev = max(levels) + 1
    box = {}
    for lv, ids_ in levels.items():
        for k, i in enumerate(ids_):
            box[i] = (m + lv * (bw + gx), m + 40 + k * (bh + gy))

    w = m * 2 + (nlev - 1) * (bw + gx) + bw
    h = m * 2 + 60 + max(len(v) for v in levels.values()) * (bh + gy)
    c = P.Canvas(w, h)
    c.text(m, m, g["name"] or "cfg", P.YEL, scale=2)

    for i in ids:
        x, y = box[i]
        b = byid[i]
        fill = P.FILL
        outline = P.YEL if (b["term"] and term_kind(b["term"], g["arch"])[0] == "cond") else P.BLUE
        c.rect(x, y, bw, bh, fill=fill, outline=outline, t=2)
        c.text(x + 8, y + 8, i, P.TXT, scale=2)
        c.text(x + 8, y + 32, short(b)[:34], P.GRAY, scale=1)

    for e in g["edges"]:
        if e["from"] not in box or e["to"] not in box:
            continue
        x0, y0 = box[e["from"]]
        x1, y1 = box[e["to"]]
        if y1 > y0:
            c.arrow(x0 + bw // 2, y0 + bh, x1 + bw // 2, y1 - 2, P.EDGE, 2)
        elif y1 == y0:
            yy = y0 + bh + 26
            c.line(x0 + bw // 2, y0 + bh, x0 + bw // 2, yy, P.EDGE, 2)
            c.line(x0 + bw // 2, yy, x1 + bw // 2, yy, P.EDGE, 2)
            c.arrow(x1 + bw // 2, yy, x1 + bw // 2, y1 + bh + 2, P.EDGE, 2)
        else:
            yt = y0 - 16
            c.line(x0 + bw // 2, y0, x0 + bw // 2, yt, P.EDGE, 2)
            c.line(x0 + bw // 2, yt, x1 + bw // 2, yt, P.EDGE, 2)
            c.arrow(x1 + bw // 2, yt, x1 + bw // 2, y1 - 2, P.EDGE, 2)
    c.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--json")
    ap.add_argument("--txt")
    ap.add_argument("--png")
    ap.add_argument("--name")
    a = ap.parse_args()

    src = Path(a.file).read_text(encoding="utf-8")
    arch = detect_arch(src)
    g = build(parse_items(src, arch), arch)
    g["name"] = a.name or Path(a.file).stem

    if a.json:
        Path(a.json).parent.mkdir(parents=True, exist_ok=True)
        Path(a.json).write_text(json.dumps(g, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    txt = to_text(g)
    if a.txt:
        Path(a.txt).parent.mkdir(parents=True, exist_ok=True)
        Path(a.txt).write_text(txt, encoding="utf-8")
    if a.png:
        Path(a.png).parent.mkdir(parents=True, exist_ok=True)
        to_png(g, a.png)
    if not (a.json or a.txt or a.png):
        print(txt)
    else:
        print("%s: %d blocks, %d edges" % (g["name"], len(g["blocks"]), len(g["edges"])))


if __name__ == "__main__":
    main()
