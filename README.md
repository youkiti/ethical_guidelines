# 生命・医学系指針・ガイダンス 新旧差分（令和8年一部改正・改訂）

「人を対象とする生命科学・医学系研究に関する倫理指針」は令和8年（2026年）8月27日に一部改正（12月1日施行）され、同ガイダンスおよび様式集は令和8年11月30日に改訂されました。このうちガイダンスには公式の新旧対照表が公表されなかったため、前回版と今回版の全文の差分をコードで取りました。指針本文（前回：令和5年3月27日一部改正版）と様式集（Word）も同じ方法で比較・可視化しています（指針本文には公式の[新旧対照表](https://www.mhlw.go.jp/content/001743403.pdf)・[施行通知](https://www.mhlw.go.jp/content/001743404.pdf)もあります）。

- 差分ビューア：https://youkiti.github.io/ethical_guidelines/ （`docs/` を GitHub Pages で公開。`#guideline` / `#guidance` / `#forms` で各文書を直接表示）
- 差分の一覧（Markdown）：[`results/guideline/diff_summary.md`](results/guideline/diff_summary.md)、[`results/guidance/diff_summary.md`](results/guidance/diff_summary.md)、[`results/forms/diff_summary.md`](results/forms/diff_summary.md)
- スクリプト：[`scripts/diff_guidance.py`](scripts/diff_guidance.py)

## 結果の概要

| 文書 | 比較した版 | 旧版の文数 | 新版の文数 | 文単位の一致率 | 書き換え | 追加 | 削除 | 字句のみ |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| 指針本文 | 令和5年3月27日 → 令和8年8月27日 | 697 | 692 | 0.613 | 132 | 73 | 78 | 61 |
| ガイダンス本文 | 令和6年4月1日 → 令和8年11月30日 | 2,184 | 2,143 | 0.598 | 340 | 247 | 288 | 262 |
| 様式集 | 令和6年4月1日 → 令和8年11月30日 | 176 | 176 | 0.835 | 4 | 1 | 1 | 24 |

指針本文・ガイダンス本文ともに変更は第8（インフォームド・コンセントを受ける手続等）に集中しています。指針本文では第8だけで書き換え65、追加50、削除63（ガイダンス本文では書き換え181、追加169、削除243）でした。次に多いのはいずれも第2（用語の定義）、第7（研究計画書の記載事項）、第6（研究計画書に関する手続）です。項目ごとの件数は各 `diff_summary.md` の冒頭の表を見てください。

## Methods

**資料**　厚生労働省「研究に関する指針について」のページから取得しました。PDFとdocxはこのリポジトリには含めていないので、下のURLから取得してください。

| 文書 | URL | SHA-256 |
|---|---|---|
| 指針本文 令和5年3月27日一部改正版（旧） | https://www.mhlw.go.jp/content/001077424.pdf | `21ddf7b01f8c581f2dec7f051508740a167b39a89af7478b6d177e8c9e655916` |
| 指針本文 令和8年8月27日一部改正版（新） | https://www.mhlw.go.jp/content/001743409.pdf | `7086dc7f78c43f627f00a8a308a2088bd745657d4447c66225b85db3f1ce4957` |
| 指針 新旧対照表 令和8年8月27日（参考） | https://www.mhlw.go.jp/content/001743403.pdf | `dd4b26c4adf022ccfc09018972f3256acaa54299e515f94590ad92787b23539d` |
| 指針 施行通知 令和8年8月27日（参考） | https://www.mhlw.go.jp/content/001743404.pdf | `0a3ba4f867f69a06cf817af180a2d2e702c84217d60d9275e125de21554a7c29` |
| ガイダンス 令和6年4月1日版（旧） | https://www.mhlw.go.jp/content/001237478.pdf | `5da473636be7536454bbbe44b49120ef98a707296af228c2a395dc4f2ab4fc0c` |
| ガイダンス 令和8年11月30日版（新） | https://www.mhlw.go.jp/content/001774159.pdf | `880f819585bb16e25914a776b327f23ac10bba10bcbe0b53a4f6526998412578` |
| 様式集 令和6年4月1日版（旧） | https://www.mhlw.go.jp/content/001242380.docx | `f82a0c73180697987d396a440f630d55aa675325661f6ad9a2b4d9ba4f384e9a` |
| 様式集 令和8年11月30日版（新） | https://www.mhlw.go.jp/content/001774287.docx | `8fa94019cda14fb0d2595f8d672c7f2bdadefa7e10ec5ee4e9df7869623eacda` |

**テキスト抽出**
- PDF：`pdftotext -layout`（Poppler）で取り出しました。各ページの柱（ページ上部に中央寄せで置かれた見出し）とページ番号は除いています。
- docx：`word/document.xml` から全段落を文書順に取り出しました。表の中、入れ子の表、コンテンツコントロールの中も含みます。

**正規化と分割**　Unicode NFKC で正規化し、和文の行に含まれる空白をすべて除きました。PDFで生じる行の途中の改行は結合しています。そのうえで、次の2つを区切りとして「文」に分けました。
- 句点（。）
- 行頭の項目番号（第N、算用数字、(N)、丸数字、ア〜ン、・、○、※ など）

**差分**　Python 標準ライブラリの `difflib.SequenceMatcher`（`autojunk=False`）を使い、2段階で比較しました。
1. 文の並びどうしを比較しました。
2. 置換ブロックの中では、文字単位の類似度が0.5以上の文どうしを新旧の対として対応づけ、文字単位の差分を取りました。対にならなかった文は「追加」または「削除」としました。

対になった文のうち、違いが4文字以下のものは「字句のみ」に分類しました（「など→等」、句読点、番号の繰り下げなど）。各差分には、それが属する項目（第1〜第21、様式集は参考様式の番号）を付けています。

**実行環境**　Python 3.11+、Poppler（`pdftotext`）、lxml。

## 再現方法

```bash
# 必要なもの: Python 3.10+, poppler-utils (pdftotext), lxml
pip install lxml
python3 scripts/diff_guidance.py 001077424.pdf 001743409.pdf results/guideline 指針本文
python3 scripts/diff_guidance.py 001237478.pdf 001774159.pdf results/guidance ガイダンス
python3 scripts/diff_guidance.py 001242380.docx 001774287.docx results/forms 様式集
```

出力されるファイル：
- `old.txt` / `new.txt`：正規化した本文（1行1文）
- `diffs.json`：差分ブロック。`section`、`kind`（replace / insert / delete / wording）、`old`、`new`、`diff` を持ちます。
- `diff_summary.md`：項目別の件数と全差分。文字単位の差分は `[-削除-]{+追加+}` の形で示しています。

ビューアの `docs/data/*.json` は、`results/*/diffs.json` を空白を詰めて書き出したものです。

## 限界

- これは機械的な比較であり、公式の新旧対照表ではありません。条文の確認は必ず原文（指針本文については公式の新旧対照表も参照）で行ってください。
- PDFの改行やページ送りの位置が新旧で違うため、内容が同じ文でも「削除」と「追加」に分かれて出る箇所があります。とくに第8は構成自体が組み替えられているため、件数は実際の改訂量より多めに出ています。
- 図表やフローチャートの中の文字は、取り出せていなかったり、読む順序が崩れていたりする場合があります。
- 「字句のみ」の判定（4文字以下）は便宜上の基準です。「適切な→本人の」のように、短くても意味の変わる修正が含まれます。
