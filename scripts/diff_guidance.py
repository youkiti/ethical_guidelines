"""倫理指針本文・ガイダンス（PDF）・様式集（docx）の新旧全文差分。

usage:
  python3 diff_guidance.py OLD NEW OUTDIR [LABEL]
    OLD/NEW は .pdf または .docx
出力:
  OUTDIR/old.txt, new.txt   正規化済み本文（1行1文）
  OUTDIR/diffs.json         差分ブロック（項目・種別・新旧の文・文字単位差分）
  OUTDIR/diff_summary.md    項目別件数と全差分（文字単位で [-削除-]{+追加+} 表示）

正規化: PDFは各ページの柱（中央寄せの見出し）とページ番号を除去し、NFKC正規化、
和文の空白を詰め、句点と行頭の項目番号で文に分割する。
差分の種別:
  wording  : 実質的でない字句修正（「など」→「等」、句読点、空白、数字表記などで差が4字以下）
  replace  : 文の書き換え
  insert   : 新版で追加された文
  delete   : 旧版から削除された文
"""
import difflib
import json
import re
import subprocess
import sys
import unicodedata
from pathlib import Path

TITLES = {
    1: "目的及び基本方針", 2: "用語の定義", 3: "適用範囲", 4: "研究者等の基本的責務",
    5: "研究機関の長の責務等", 6: "研究計画書に関する手続", 7: "研究計画書の記載事項",
    8: "インフォームド・コンセントを受ける手続等",
    9: "代諾者等からインフォームド・コンセントを受ける場合の手続等",
    10: "研究により得られた結果等の説明", 11: "研究に係る適切な対応と報告",
    12: "利益相反の管理", 13: "研究に係る試料及び情報等の保管", 14: "モニタリング及び監査",
    15: "重篤な有害事象への対応", 16: "倫理審査委員会の設置等",
    17: "倫理審査委員会の役割・責務等", 18: "個人情報の保護等",
    19: "施行期日", 20: "経過措置", 21: "見直し",
}
ITEM_HEAD = re.compile(
    r"^(第\d+章|第\d+[^\d]|\d+ |\(\d+\)|[①-⑳]|[ア-ン][ 　]|・|○|●|※|【|<|例\)|\(注)")


def extract_pdf(pdf: Path) -> str:
    raw = subprocess.run(["pdftotext", "-layout", str(pdf), "-"],
                         capture_output=True, text=True, check=True).stdout
    body = []
    for pg in raw.split("\f"):
        lines = pg.splitlines()
        idx = [i for i, l in enumerate(lines) if l.strip()]
        if not idx:
            continue
        first, last = idx[0], idx[-1]
        if re.fullmatch(r"\s*[-‐–]?\s*\d+\s*[-‐–]?\s*", lines[last]):
            lines[last] = ""  # ページ番号
        head = lines[first]
        if len(head) - len(head.lstrip()) >= 10 and len(head.strip()) <= 40:
            lines[first] = ""  # 柱
        body.extend(lines)
        body.append("")
    return "\n".join(body)


def extract_docx(path: Path) -> str:
    """document.xml の全段落（表・入れ子表・コンテンツコントロール内も含む）を文書順に1行ずつ。
    チェックボックス記号(w:sym)は「□」として残す。"""
    import zipfile
    from lxml import etree
    W = "{http://schemas.openxmlformats.org/wordprocessingml/2006/main}"
    root = etree.fromstring(zipfile.ZipFile(path).read("word/document.xml"))
    lines = []
    for p in root.iter(W + "p"):
        buf = []
        for el in p.iter(W + "t", W + "sym", W + "tab"):
            if el.tag == W + "t":
                buf.append(el.text or "")
            elif el.tag == W + "sym":
                buf.append("□")
            else:
                buf.append(" ")
        lines.append("".join(buf))
        lines.append("")
    return "\n".join(lines)


def normalize(text: str) -> list[str]:
    text = unicodedata.normalize("NFKC", text)
    parts = []
    for ln in text.splitlines():
        s = ln.strip()
        if not s:
            parts.append("\n")
            continue
        if ITEM_HEAD.match(s):
            parts.append("\n")
        if re.search(r"[぀-ヿ一-鿿]", s):
            s = re.sub(r"\s+", "", s)
        parts.append(s)
    out = []
    for chunk in "".join(parts).split("\n"):
        for sent in re.split(r"(?<=。)", chunk):
            sent = sent.strip()
            if sent and not re.fullmatch(r"[.・…\d\s\-|+=]+", sent):
                out.append(sent)
    return out


def labels(sentences: list[str]) -> list[str]:
    cur, res, in_body = "冒頭・目次", [], False
    for s in sentences:
        if re.search(r"\.{5,}\d+", s):  # 目次行
            res.append("冒頭・目次")
            continue
        m = re.search(r"\(参考様式([\d\-]+)\)$", s)
        if m:
            cur, in_body = f"参考様式{m.group(1)}", True
        for n, t in TITLES.items():
            if re.search(rf"(^|章[^。]{{0,40}})第{n}{re.escape(t)}", s):
                cur = f"第{n} {t}"
                in_body = True
        res.append(cur if in_body else "冒頭・目次")
    return res


def char_diff(a: str, b: str) -> str:
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            out.append(a[i1:i2])
        else:
            if i2 > i1:
                out.append(f"[-{a[i1:i2]}-]")
            if j2 > j1:
                out.append(f"{{+{b[j1:j2]}+}}")
    return "".join(out)


def changed_chars(a: str, b: str) -> int:
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    return sum(max(i2 - i1, j2 - j1) for t, i1, i2, j1, j2 in sm.get_opcodes() if t != "equal")


def pair_block(old_s, new_s):
    """置換ブロック内で旧文と新文を対応づける（類似度0.5以上を対に、残りは追加/削除）。"""
    items, used = [], set()
    for o in old_s:
        best, bj = 0.0, None
        for j, n in enumerate(new_s):
            if j in used:
                continue
            r = difflib.SequenceMatcher(None, o, n, autojunk=False).ratio()
            if r > best:
                best, bj = r, j
        if bj is not None and best >= 0.5:
            used.add(bj)
            items.append(("pair", o, new_s[bj], bj))
        else:
            items.append(("delete", o, None, None))
    for j, n in enumerate(new_s):
        if j not in used:
            items.append(("insert", None, n, j))
    return items


def main(old_path, new_path, outdir, label="ガイダンス"):
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    ext = lambda p: extract_pdf(p) if p.suffix.lower() == ".pdf" else extract_docx(p)
    old = normalize(ext(Path(old_path)))
    new = normalize(ext(Path(new_path)))
    (outdir / "old.txt").write_text("\n".join(old), encoding="utf-8")
    (outdir / "new.txt").write_text("\n".join(new), encoding="utf-8")
    lo, ln = labels(old), labels(new)

    sm = difflib.SequenceMatcher(None, old, new, autojunk=False)
    diffs = []
    for tag, i1, i2, j1, j2 in sm.get_opcodes():
        if tag == "equal":
            continue
        sec = ln[j1] if j1 < j2 else (lo[i1] if i1 < len(old) else ln[-1])
        if tag == "replace":
            for kind, o, n, _ in pair_block(old[i1:i2], new[j1:j2]):
                if kind == "pair":
                    k = "wording" if changed_chars(o, n) <= 4 else "replace"
                    diffs.append(dict(section=sec, kind=k, old=o, new=n, diff=char_diff(o, n)))
                else:
                    diffs.append(dict(section=sec, kind=kind, old=o, new=n))
        elif tag == "delete":
            for o in old[i1:i2]:
                diffs.append(dict(section=lo[i1], kind="delete", old=o, new=None))
        else:
            for n in new[j1:j2]:
                diffs.append(dict(section=sec, kind="insert", old=None, new=n))
    (outdir / "diffs.json").write_text(json.dumps(
        dict(label=label, old_sentences=len(old), new_sentences=len(new),
             similarity=round(sm.ratio(), 3), diffs=diffs), ensure_ascii=False, indent=1),
        encoding="utf-8")

    secs = []
    for d in diffs:
        if d["section"] not in secs:
            secs.append(d["section"])
    kinds = ["replace", "insert", "delete", "wording"]
    md = [f"# {label} 差分サマリー", "",
          f"旧 {len(old)} 文 / 新 {len(new)} 文 / 文単位の一致率 {sm.ratio():.3f}", "",
          "| 項目 | 書き換え | 追加 | 削除 | 字句のみ |", "|---|---|---|---|---|"]
    for s in secs:
        c = [sum(1 for d in diffs if d["section"] == s and d["kind"] == k) for k in kinds]
        md.append(f"| {s} | " + " | ".join(map(str, c)) + " |")
    tot = [sum(1 for d in diffs if d["kind"] == k) for k in kinds]
    md.append("| 合計 | " + " | ".join(map(str, tot)) + " |")
    md.append("")
    for s in secs:
        md.append(f"## {s}")
        for d in (d for d in diffs if d["section"] == s):
            if d["kind"] in ("replace", "wording"):
                md.append(f"- **{d['kind']}** {d['diff']}")
            elif d["kind"] == "insert":
                md.append(f"- **追加** {d['new']}")
            else:
                md.append(f"- **削除** ~~{d['old']}~~")
        md.append("")
    (outdir / "diff_summary.md").write_text("\n".join(md), encoding="utf-8")
    print(f"{label}: old={len(old)} new={len(new)} ratio={sm.ratio():.3f}", dict(zip(kinds, tot)))


if __name__ == "__main__":
    main(*sys.argv[1:5])
