# 粵語辭叢 CLI

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

> [粵語辭叢](https://jyutjyu.com)嘅命令行工具 | CLI for Jyutjyu.com

## 項目簡介

**粵語辭叢 CLI** 係一個面向 **Agent 時代** 嘅命令行工具：除咗畀人喺終端機快速查粵語詞典之外，更重要係令 **AI/Agent** 都可以用到一套可編排、可自動化、可整合嘅現代化粵語工具鏈。

支援網上 API 同離線數據兩種模式，方便你喺腳本、工作流、Agent 工具調用、同各類應用入面可靠噉做查詞、反查、瀏覽同資料整合。

### 核心功能

- 🔍 **智能搜尋**：支援詞頭、粵拼、釋義反查
- 📖 **詞典資訊**：一次過睇晒 11 部粵語詞典
- 🎯 **詞條查詢**：用 ID 或者詞頭搵詞條
- 🎲 **隨機詞條**：發掘新詞彙
- 💻 **REPL 模式**：互動式查詢，快速方便
- 🌐 **雙模式**：支援本地數據或網上 API

## 收錄詞典

| ID | 名稱 | 詞條數 |
|----|------|--------|
| gz-practical-classified | 實用廣州話分類詞典 | 7,549 |
| gz-colloquialisms | 廣州話俗語詞典 | 2,516 |
| hk-cantowords | 粵典 (words.hk) | 59,019 |
| wiktionary-cantonese | 維基辭典 | 102,195 |
| gz-word-origins | 粵語辭源 | 3,951 |
| gz-dialect | 廣州方言詞典 | 7,476 |
| gz-modern | 現代粵語詞典 | 16,347 |
| gz-dict | 廣州話詞典（第2版） | 10,823 |
| qz-jyutping | 欽州粵拼 | 12,657 |
| kp-dialect | 開平方言 | 3,725 |
| ts-english-dict | 台山話英文字典 | 42,499 |

## 安裝

```bash
pip install jyutjyu-cli
```

### 可選：OpenCC 繁簡轉換

```bash
pip install jyutjyu-cli[opencc]
```

## 快速開始

```bash
# 搜尋詞條
jyutjyu search "你好"

# 用粵拼搜尋
jyutjyu search "nei5 hou2"

# 反查（用釋義搵詞）
jyutjyu search "hello" --mode reverse

# 用 ID 搵詞條
jyutjyu entry hk-cantowords_119577

# 搵某個詞頭嘅所有詞條
jyutjyu word 你好

# 列出所有詞典
jyutjyu dict list

# 隨機詞條
jyutjyu random --count 5

# 互動模式
jyutjyu repl
```

## 數據來源

預設使用網上 API（https://jyutjyu.com）。

如果想離線用，可以下載本地數據：

```bash
# 下載詞典數據
git clone https://github.com/jyutjyucom/jyutjyu.git

# 指定本地數據目錄
jyutjyu -d /path/to/jyutjyu/public/dictionaries search "你好"
```

或者設環境變數：

```bash
export JYUTJYU_DATA_DIR=/path/to/jyutjyu/public/dictionaries
jyutjyu search "你好"
```

## Python API

```python
from jyutjyu_cli import JyutjyuClient, ClientConfig

# 用網上 API（預設）
client = JyutjyuClient()

# 或者用本地數據
config = ClientConfig(data_dir="/path/to/jyutjyu/public/dictionaries")
client = JyutjyuClient(config)

# 搜尋
results = client.search("你好", limit=10)
for r in results.results:
    print(f"{r.entry.headword.display}: {r.entry.senses[0].definition}")

# 用 ID 搵詞條
entry = client.get_entry("hk-cantowords_119577")
print(entry.headword.display)

# 搵某個詞頭嘅所有詞條
entries = client.get_word("你好")
for e in entries:
    print(f"{e.source_book}: {e.senses[0].definition}")
```

## 搜尋優先級

搜尋引擎採用同網頁版一樣嘅優先級邏輯：

1. **詞頭完全匹配**（優先級 100）
2. **詞頭前綴匹配**（優先級 90）
3. **詞頭包含匹配**（優先級 80）
4. **粵拼完全匹配**（優先級 70）
5. **粵拼包含匹配**（優先級 60）
6. **關鍵詞匹配**（優先級 50）

## 命令一覽

```
jyutjyu [OPTIONS] COMMAND [ARGS]...]

Options:
  -u, --site-url TEXT  API 網址（預設：https://www.jyutjyu.com）
  -d, --data-dir PATH  本地數據目錄（離線模式）
  -j, --json           輸出 JSON 格式
  -D, --dict TEXT      篩選指定詞典
  --help               顯示幫助

Commands:
  search     搜尋詞條（詞頭、粵拼或釋義）
  entry      用 ID 搵詞條
  word       搵某個詞頭嘅所有詞條
  dict       列出詞典或顯示詞典資訊
  suggest    詞頭建議（自動完成）
  random     隨機詞條
  browse     按粵拼聲母瀏覽
  repl       啟動互動模式
```

## 開發

```bash
# Clone 倉庫
git clone https://github.com/jyutjyucom/jyutjyu-cli.git
cd jyutjyu-cli

# 開發模式安裝
pip install -e ".[dev]"

# 跑測試
pytest

# 跑測試（加覆蓋率）
pytest --cov=jyutjyu_cli
```

## 內容授權

本工具查詢嘅詞典內容根據來源有唔同授權：

- **出版詞典**：如《實用廣州話分類詞典》、《廣州方言詞典》等，受著作權法保護，**僅供學術研究同技術演示，不可商用**。
- **粵典 (words.hk)**：採用 [Non-Commercial Open Data License 1.0](https://words.hk/base/hoifong/)，允許非商業使用。
- **維基辭典**：採用 [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/)，允許商用（需署名及相同方式分享）。
- **欽州粵拼**：採用 [GPL-3.0](https://www.gnu.org/licenses/gpl-3.0.html)，允許商用。

## 許可證

- **代碼**: [MIT License](./LICENSE)
- **數據**: 見上文[內容授權](#內容授權)

## 相關項目

- [粵語辭叢網頁版](https://github.com/jyutjyucom/jyutjyu) - 主要網頁應用
- [jyutjyu.com](https://jyutjyu.com) - 網上詞典網站

## 致謝

感謝所有為粵語文化保育做出貢獻嘅學者、編者同義工。

---

**網站**: https://jyutjyu.com  
**討論**: [GitHub Discussions](https://github.com/jyutjyucom/jyutjyu-cli/discussions)  
**反饋**: [GitHub Issues](https://github.com/jyutjyucom/jyutjyu-cli/issues)