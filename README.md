# Natural Copy TW｜台灣繁中自然文案

給 Claude Code 和 Codex 用的文案技能。把口語筆記、產品規格或讀來有點生硬的初稿，寫成適合網站、廣告、社群和電子報的繁體中文。

## v2.1.0 新增校稿與交稿檢查

想調整語氣、保留賣點，或先看看哪句話讀來不自然，可以直接選擇需要的做法。

| 這次想做什麼 | 可以這樣說 |
|---|---|
| 直接改完 | 「幫我改成一則讓人想下單的貼文，保留價格和優惠截止時間，只給成稿。」 |
| 先看問題 | 「先標出最像套話的地方，說明原因，先別改稿。」 |
| 保留自己的口吻 | 「前兩篇只看語氣，第三篇才是要改的。不要把範文的故事搬過來。」 |
| 比較兩稿 | 「兩稿各用 50 分評估，指出比較有說服力的句子和仍然缺的資訊。」 |

從[38 項校稿表](skills/natural-copy-tw/references/copy-review.md)看常見問題，或查看[台灣用語與作者口吻](skills/natural-copy-tw/references/taiwan-voice.md)、[交稿驗收方式](skills/natural-copy-tw/references/quality.md)和[完整改版紀錄](CHANGELOG.md)。

需要批次檢查時，在技能目錄執行下列指令，將檔名換成自己的稿件。

```sh
python scripts/copy_stats.py draft.md --review --locations-only
```

工具只找得到部分字面線索，仍會顯示檔名與行號。38 項校稿由技能依上下文判斷，不能用關鍵字命中數評斷稿件好壞。

## 一句話怎麼改

假設你賣的是一款**能當擦拭布的傘套**。它有吸水內裡，拉鍊能一路拉到底，整個攤平。

| 寫法 | 文案 |
|---|---|
| 只講感覺 | 雨天也能從容優雅，享受每一次出門的美好。 |
| 只講功能 | 採用吸水內裡與全開式拉鍊設計，兼具收納及擦拭功能。 |
| 放在商品頁 | **先擦掉包包上的雨滴，再把濕傘收起來。** 拉鍊拉到底，攤開傘套，吸水的那面就能當擦拭布。 |
| 放在短影音開頭 | **你手上的擦拭布，拉起來就是傘套。** |

最後兩句都從產品現有的用法出發。要寫得有吸引力，可以換個畫面、換個順序。至於能不能完全防水，就要看產品另外提供的規格。

## 試寫看看

把這段貼進對話就能試。裡面的商品和條件都是虛構的。

> 幫我寫兩版商品頁標題和副標。一版讓人想像怎麼用，另一版強調收納。商品是野餐墊，折好後用附帶的兩條帶子扣起來就能提著走。不要加上防水、尺寸或重量。

也可以直接指定怎麼改。

- 「這段像說明書。保留規格，把最能幫新手挑選的理由放前面。」
- 「主旨不要動，只改預覽文字，含標點最多 28 字。只給我成稿。」
- 「前兩篇只參考語氣，用第三段資料寫一篇新貼文。不要沿用前兩篇的活動內容。」

有品牌範文時，附上一兩段有代表性的公開文字即可。沒有範文也能先寫。若要長期維持同一種口吻，可以把[空白語氣卡](skills/natural-copy-tw/references/voice-card.md)另存到自己的專案。更多寫法見[七組改稿練習](skills/natural-copy-tw/references/cases.md)。

## 安裝

選一種方式即可。若已有同名版本，先另外保存原資料夾，避免混用。

### 直接安裝技能

若拿到完整專案，複製其中的 `skills/natural-copy-tw`。若拿到單獨的技能包，解壓縮後直接使用內含 `SKILL.md` 的 `natural-copy-tw` 資料夾。整個資料夾一起放，保留參考文件和腳本。

| 工具 | 安裝後應該看到的檔案 | 在新對話中指定使用 |
|---|---|---|
| Claude Code | `~/.claude/skills/natural-copy-tw/SKILL.md` | `/natural-copy-tw` |
| Codex | `~/.codex/skills/natural-copy-tw/SKILL.md` | `$natural-copy-tw` |

`~` 代表使用者家目錄。若另設 `CODEX_HOME`，使用該目錄下的 `skills`。

### 用 Claude Code 外掛安裝

使用完整專案，在含有 `.claude-plugin` 和 `skills` 的專案根目錄開啟 Claude Code，再依序輸入下列指令。安裝後請保留這份本機專案作為來源。

```text
/plugin marketplace add ./
/plugin install natural-copy-tw@natural-copy-tw
```

開新對話後，用 `/natural-copy-tw:natural-copy-tw` 指定這個技能。

## 選用的文案統計工具

一般寫稿不需要 Python。若有多篇文案要一起檢查，可以用 Python 3.8 以上版本，無須安裝額外套件。在含有 `SKILL.md` 的目錄執行，檔名換成自己的檔案。

```sh
python scripts/copy_stats.py draft.md
python scripts/copy_stats.py "*.html" --base sample.txt --find 預約 報名 --locations-only
```

[統計工具](skills/natural-copy-tw/scripts/copy_stats.py)只在本機讀取指定的 UTF-8 文字、Markdown 或靜態 HTML。純文字與 Markdown 按行取文，HTML 按區塊取文。各組分別排除完全相同的段落，再計算平均句長和每千個漢字的用詞頻率。重複段落、稱呼混用和半形標點會標出位置，方便回到原稿判讀。

- `--base` 加入參考稿，用自己的樣本比較。
- `--find` 查指定字詞，按字面比對。
- `--locations-only` 隱藏內文片段、查找詞和目錄，仍會列出檔名、段落起始行與統計。分享結果前請先看過檔名。

工具不會替文案打分數。所有練習均為虛構，請以實際商品資料核對價格、成效及適用條件。
