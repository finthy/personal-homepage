#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
从简历 PDF 提取文本并输出到 data/resume.json（供个人主页渲染）。

示例：
  python3 tools/extract_text_from_pdf.py --pdf "../.uploads/xxx.pdf"

依赖：
  pip install pymupdf --break-system-packages
"""

from __future__ import annotations

import argparse
import json
import re
from typing import Any, Dict, List, Optional, Tuple

import fitz  # PyMuPDF


def _clean_lines(text: str) -> List[str]:
    lines = []
    for raw in text.splitlines():
        s = re.sub(r"\s+", " ", raw).strip()
        if s:
            lines.append(s)
    return lines


def _all_text(pdf_path: str) -> str:
    doc = fitz.open(pdf_path)
    return "\n".join(doc.load_page(i).get_text("text") for i in range(doc.page_count))


def _extract_name(full_text: str) -> str:
    lines = _clean_lines(full_text)
    return lines[0] if lines else "未命名"


def _section(full_text: str, start: str, end: str) -> str:
    if start not in full_text:
        return ""
    after = full_text.split(start, 1)[1].lstrip("\n")
    if end and end in after:
        return after.split(end, 1)[0].strip()
    return after.strip()


def _section_last(full_text: str, start: str, end: str) -> str:
    starts = [m.start() for m in re.finditer(re.escape(start), full_text)]
    if not starts:
        return ""
    if end and end in full_text:
        end_pos = full_text.find(end)
        starts = [p for p in starts if p < end_pos] or starts
    pos = starts[-1]
    after = full_text[pos + len(start) :].lstrip("\n")
    if end and end in after:
        return after.split(end, 1)[0].strip()
    return after.strip()


def _extract_contacts(contacts_text: str) -> Dict[str, Any]:
    phones = re.findall(r"(\+\d{1,3}\s?\d{6,15})", contacts_text)
    phones += re.findall(r"(?<!\d)(1\d{10})(?!\d)", contacts_text)
    phones = list(dict.fromkeys([p.strip() for p in phones if p.strip()]))

    emails = re.findall(r"([A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,})", contacts_text)
    emails = list(dict.fromkeys([e.strip() for e in emails if e.strip()]))

    return {"phones": phones, "emails": emails, "github": "", "linkedin": ""}


def _parse_education(edu_text: str) -> List[Dict[str, str]]:
    lines = _clean_lines(edu_text)
    items: List[Dict[str, str]] = []
    date_re = re.compile(r"^\d{4}\.\d{2}-\d{4}\.\d{2}$")
    i = 0
    while i < len(lines):
        if date_re.match(lines[i]):
            items.append(
                {
                    "time": lines[i],
                    "school": lines[i + 1] if i + 1 < len(lines) else "",
                    "major": lines[i + 2] if i + 2 < len(lines) else "",
                }
            )
            i += 3
        else:
            i += 1
    return [x for x in items if x["school"] or x["major"]]


def _parse_timeline(section_text: str, t: str) -> List[Dict[str, Any]]:
    lines = _clean_lines(section_text)
    date_re = re.compile(r"^\d{4}\.\d{2}-\d{4}\.\d{2}$")
    out: List[Dict[str, Any]] = []
    cur: Optional[Dict[str, Any]] = None
    for ln in lines:
        if date_re.match(ln):
            if cur:
                out.append(cur)
            cur = {"type": t, "time": ln, "org": "", "title": "", "highlights": []}
            continue
        if cur is None:
            continue
        if not cur["org"]:
            cur["org"] = ln
            continue
        s = re.sub(r"^\d+\.\s*", "", ln).strip()
        if s:
            cur["highlights"].append(s)
    if cur:
        out.append(cur)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pdf", required=True, help="简历 PDF 路径")
    ap.add_argument("--out", default="./data/resume.json", help="输出 JSON 路径（默认：./data/resume.json）")
    args = ap.parse_args()

    full = _all_text(args.pdf)
    name = _extract_name(full)

    personal_info = _section(full, "个人信息", "联系方式")
    contacts_text = _section(full, "联系方式", "个人技能")
    edu_text = _section(full, "教育背景", "项目经历")
    project_text = _section(full, "项目经历", "实习经历") or _section(full, "项目经历", "个人分析")
    intern_text = _section(full, "实习经历", "个人技能") or _section(full, "实习经历", "个人分析")
    skill_detail = _section_last(full, "个人技能", "个人分析")
    about = _section(full, "个人分析", "")

    data = {
        "name": name,
        "hero": {
            "title": "信息科技（AI 方向）｜全栈基础",
            "intro": "专注机器学习/深度学习与计算机视觉方向，具备从数据处理、模型训练评估到简单 Web 落地的项目经验。",
        },
        "personalInfoText": personal_info,
        "contacts": _extract_contacts(contacts_text),
        "education": _parse_education(edu_text),
        # 这里导出为“合并后的时间轴”，页面会按 type 筛选
        "timeline": _parse_timeline(project_text, "项目经历") + _parse_timeline(intern_text, "实习经历"),
        "skillTags": [],
        "skillDetailText": skill_detail,
        "about": about,
    }

    with open(args.out, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    print(f"已写入：{args.out}")


if __name__ == "__main__":
    main()

