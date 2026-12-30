#!/usr/bin/env python3
"""比對台灣繁中文案的用字與標點。只讀取指定的 UTF-8 純文字、Markdown 或 HTML 檔。

範例
    python copy_stats.py "*.html" --base sample.txt --find 預約 報名
    python copy_stats.py draft.md --review --locations-only

純文字和 Markdown 每個非空行視為一段。HTML 取靜態區塊文字，標示段落起始行。
各組統計時，相同段落只算一次。查找和重複段落則保留原始位置。數字不代表文案品質。
"""
import argparse
import glob
import re
import sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

HAN = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff\uf900-\ufaff\U00020000-\U0002fa1f]")
HALF = re.compile(HAN.pattern + r"[,;:!?]|[,;:!?]" + HAN.pattern)
END = re.compile(r"[。！？!?\n]+|(?<!\d)\.|\.(?!\d)")
BLOCK = set("p h1 h2 h3 h4 h5 h6 br hr li ul ol section article main aside header footer nav "
            "div dt dd tr th td figure figcaption blockquote pre label button option title".split())
SKIP = {"script", "style", "svg", "template", "noscript"}


STRUCTURES = [
    ("對比句", r"不是[^。！？!?\n]{1,48}?而是"),
    ("遞進句", r"不(?:僅|只|但)[^。！？!?\n]{1,48}?(?:而且|更|還|也)"),
    ("破折號", r"——|—|⸺"),
]
# 只定位可見的文字，不推測作者的意圖。每一項都可能是合理用法。
CHECKS = [
    ("開頭鋪陳", r"在(?:現今|當今|這個)[^。！？\n]{0,20}(?:時代|世界|環境)|隨著[^。！？\n]{1,16}快速發展"),
    ("假親近或戲劇化反應", r"偷偷告訴你|不騙你|說真的|老實說|愣了(?:一|幾|三)|倒吸一口"),
    ("歸屬待核對", r"研究顯示|專家(?:指出|建議|認為)|廣受好評|有口皆碑"),
    ("制式轉折與結尾", r"綜上所述|總的來說|讓我們一起|這意味著|無限可能|接下來帶你"),
    ("台灣用語待確認", r"視頻|軟件|默認|屏幕|兼容|信息|打印|服務器|鼠標|網絡|包郵"),
    ("工具或樣板殘留", r"turn\d+(?:search|view|news)\d+|(?:utm_source=)(?:chatgpt|openai)|\{\{[^{}\n]{1,50}\}\}|\[(?:請填|待補|插入)[^\]\n]{0,30}\]"),
    ("純文字版面待確認", r"^#{1,6}\s|\*\*[^\n*]+\*\*"),
]


class Page(HTMLParser):
    """保留行內標籤間的文字，忽略指令碼、樣式與範本。"""

    def __init__(self):
        super().__init__()
        self.rows = []
        self.parts = []
        self.start = None
        self.skip = 0

    def flush(self):
        if self.start is not None:
            self.rows.append((self.start, " ".join("".join(self.parts).split())))
        self.parts.clear()
        self.start = None

    def handle_starttag(self, tag, attrs):
        if tag in SKIP:
            self.skip += 1
        elif not self.skip and tag in BLOCK:
            self.flush()

    def handle_endtag(self, tag):
        if tag in SKIP:
            self.skip = max(0, self.skip - 1)
        elif not self.skip and tag in BLOCK:
            self.flush()

    def handle_data(self, data):
        if self.skip:
            return
        if self.start is None and data.strip():
            leading = data[:len(data) - len(data.lstrip())]
            self.start = self.getpos()[0] + leading.count("\n")
        self.parts.append(data)


def paragraphs(path):
    raw = path.read_text(encoding="utf-8-sig")
    if path.suffix.lower() in {".html", ".htm"}:
        page = Page()
        page.feed(raw)
        page.close()
        page.flush()
        return page.rows
    return [(n, s.strip()) for n, s in enumerate(raw.splitlines(), 1) if s.strip()]


def load(names, group, locations_only):
    # 同一檔案可同時符合多個樣式，只讀一次。
    paths = {}
    for name in names:
        matches = [name] if Path(name).is_file() else sorted(glob.glob(name))
        if not matches:
            raise ValueError(f"{group}找不到檔案　{Path(name).name if locations_only else name}")
        for filename in matches:
            path = Path(filename)
            paths.setdefault(path.resolve(), path)

    index = defaultdict(list)
    for path in paths.values():
        label = path.name if locations_only else str(path)
        if not path.is_file() or path.suffix.lower() not in {".txt", ".md", ".html", ".htm"}:
            raise ValueError(f"請指定 TXT、MD、HTML 或 HTM 檔案　{label}")
        try:
            rows = paragraphs(path)
        except (OSError, UnicodeError):
            raise ValueError(f"無法讀取檔案，請檢查權限和 UTF-8 編碼　{label}") from None
        for number, text in rows:
            index[text].append(f"{label}:{number}")
    if not any(HAN.search(text) for text in index):
        raise ValueError(f"{group}沒有可統計的漢字")
    return index, len(paths)


def measure(index, patterns):
    text = "\n".join(index)
    lengths = [len(HAN.findall(s)) for s in END.split(text)]
    total = sum(lengths)
    average = total / sum(n > 0 for n in lengths)
    counts = [len(re.findall(pattern, text)) for _, pattern in patterns]
    return total, average, counts


def main():
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    parser = argparse.ArgumentParser(description="統計文案用字並列出段落起始行")
    parser.add_argument("files", nargs="+", help="稿件檔案或萬用字元樣式")
    parser.add_argument("--base", nargs="+", help="參考稿，可指定多個檔案")
    parser.add_argument("--find", nargs="+", default=[], help="按字面查找一個或多個詞")
    parser.add_argument("--locations-only", action="store_true",
                        help="隱去原文、查找詞和目錄，保留統計、檔名與行號")
    parser.add_argument("--review", action="store_true",
                        help="定位常見句型、語氣、用詞與格式線索，依上下文判斷")
    args = parser.parse_args()
    if any(not word.strip() or "\n" in word or "\r" in word for word in args.find):
        parser.error("查找詞須為非空白的單行文字")
    try:
        index, size = load(args.files, "稿件", args.locations_only)
        base = load(args.base, "參考稿", args.locations_only)[0] if args.base else None
    except ValueError as exc:
        parser.error(str(exc))

    terms = [(f"查找詞 {i}" if args.locations_only else f"「{word}」", word)
             for i, word in enumerate(args.find, 1)]
    patterns = [("你", "你"), ("您", "您"), ("問號", "[？?]"), ("驚嘆號", "[！!]")]
    patterns.extend(STRUCTURES)
    patterns.extend((name, re.escape(word)) for name, word in terms)
    total, average, counts = measure(index, patterns)
    print(f"稿件 {size} 個檔案，排除重複段落後共 {total} 個漢字，平均句長 {average:.1f} 字")
    if base:
        ref_total, ref_average, ref_counts = measure(base, patterns)
        print(f"參考稿排除重複段落後共 {ref_total} 個漢字，平均句長 {ref_average:.1f} 字")
    print("\n每千個漢字的出現次數")
    for i, (label, _) in enumerate(patterns):
        line = f"{label}　{counts[i] * 1000 / total:.1f}（共 {counts[i]} 次）"
        if base:
            line += f"　參考稿 {ref_counts[i] * 1000 / ref_total:.1f}"
        print(line)

    def show(title, rows, word="", pattern=None):
        print(f"\n{title}（{len(rows)} 種段落）")
        for text in rows[:20]:
            places = index[text]
            line = "、".join(places[:10])
            if len(places) > 10:
                line += f" 等 {len(places)} 處"
            if not args.locations_only:
                at = pattern.search(text).start() if pattern else text.find(word)
                start = max(0, at - 20)
                line += "｜" + text[start:start + max(60, len(word) + 20)]
            print(line)
        if len(rows) > 20:
            print(f"另有 {len(rows) - 20} 種段落未列出")

    if counts[0] and counts[1]:
        word = "你" if counts[0] <= counts[1] else "您"
        show(f"稿件有兩種稱呼，可核對「{word}」的位置", [t for t in index if word in t], word)
    repeats = [t for t in index if len(index[t]) > 1 and HAN.search(t)]
    if repeats:
        show("重複段落", sorted(repeats, key=lambda t: -len(index[t])))
    half = [t for t in index if HALF.search(t)]
    if half:
        show("漢字旁的半形標點", half)
    if args.review:
        print("\n校稿線索只供回看原文，不表示一定要改。")
        for title, pattern in STRUCTURES + CHECKS:
            expression = re.compile(pattern, re.I)
            hits = [t for t in index if expression.search(t)]
            if hits:
                show(title, hits, pattern=expression)
    for label, word in terms:
        show(label, [t for t in index if word in t], word)


if __name__ == "__main__":
    main()
