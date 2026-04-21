#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从简历 PDF 提取图片到 assets/，并挑选一张作为头像 avatar.(ext)。

示例：
  python3 tools/extract_images_from_pdf.py --pdf "../.uploads/xxx.pdf"

依赖：
  pip install pymupdf --break-system-packages
"""

from __future__ import annotations

import argparse
import os
from dataclasses import dataclass
from typing import List

import fitz  # PyMuPDF


@dataclass
class ImgInfo:
    xref: int
    width: int
    height: int
    ext: str


def score(w: int, h: int) -> float:
    area = w * h
    if area <= 0:
        return 0.0
    ratio = w / h if h else 999.0
    penalty = abs(ratio - 1.0)
    if ratio < 0.5 or ratio > 2.0:
        penalty += 2.0
    return area / (1.0 + penalty * 2.0)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True, help="简历 PDF 路径")
    ap.add_argument("--outdir", default="./assets", help="输出目录（默认：./assets）")
    args = ap.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    doc = fitz.open(args.pdf)

    infos: List[ImgInfo] = []

    for page_idx in range(doc.page_count):
        for img in doc.get_page_images(page_idx):
            xref = img[0]
            base = doc.extract_image(xref)
            if not base:
                continue
            ext = base.get("ext", "bin")
            w = int(base.get("width") or 0)
            h = int(base.get("height") or 0)
            b = base.get("image", b"")
            infos.append(ImgInfo(xref=xref, width=w, height=h, ext=ext))
            with open(os.path.join(args.outdir, f"extracted_{page_idx+1}_{xref}.{ext}"), "wb") as f:
                f.write(b)

    if not infos:
        raise SystemExit("未发现可提取图片。")

    best = max(infos, key=lambda it: score(it.width, it.height))
    base = doc.extract_image(best.xref)
    ext = base.get("ext", "png")
    with open(os.path.join(args.outdir, f"avatar.{ext}"), "wb") as f:
        f.write(base.get("image", b""))

    print(f"提取图片：{len(infos)} 张；头像：avatar.{ext}")


if __name__ == "__main__":
    main()

