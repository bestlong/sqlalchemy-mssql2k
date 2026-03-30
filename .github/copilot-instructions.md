# Copilot Instructions

## Project Overview

`sqlalchemy-mssql2k` 是一個專注支援 Microsoft SQL Server 2000 的 SQLAlchemy dialect。實作了 SQLAlchemy 2.x 的 dialect 介面，讓 Python 應用程式可以透過 SQLAlchemy ORM/Core 連接到 MSSQL 2000。

- SQLAlchemy 最後支援 MSSQL 2000 是 1.3 版
- 基於 pymssql 在 SQLAlchemy 2.0.5 恢復支援並列入整合測試範圍內
- 複製 `mssql+pymssql` 的 dialect 程式來翻修

## Build & Test Commands

```bash
# 安裝開發依賴
pip install -U pip
pip install pytest pytest-mypy
pip install '.[dev]'

# 執行全部測試
pytest

# 執行單一測試
pytest test/test_mssql2k.py::Mssql2kTest::test_query

# 執行指定測試檔案
pytest test/test_mssql2k.py -v
```

測試需要在 `setup.cfg` 的 `[db]` 區段設定資料庫連線字串：

```ini
[db]
default=mssql2k+pymssql://username:password@hostname:port/dbname?charset=utf8
```

Pytest 預設參數（定義於 `setup.cfg`）：
```
--tb native -v -r fxX --maxfail=25 -p no:warnings
```

## Architecture

### 套件結構

```
sqlalchemy_mssql2k/
├── base.py            # 核心 dialect（MSDialect）、compiler、type 類別（~4000 行）
├── information_schema.py  # INFORMATION_SCHEMA 資料表映射（用於 metadata reflection）
├── json.py            # JSON 型別與 JSON_VALUE / JSON_QUERY 支援
├── pymssql.py         # PyMSSQL driver dialect（推薦使用）
├── pyodbc.py          # PyODBC driver dialect
├── adodbapi.py        # ADO DB API dialect（Windows-only）
├── provision.py       # 測試資料庫佈建
├── requirements.py    # 測試需求/排除清單
└── __init__.py        # 版本、型別匯出、dialect 登錄
```

根目錄的 `base.py` 和 `information_schema.py` 是舊版參考檔，**不被套件使用**。

### 繼承層級

每個 driver dialect 繼承自 `base.py` 的 `MSDialect`：

```
MSDialect (base.py)
├── MSDialect_pymssql (pymssql.py)
├── MSDialect_pyodbc  (pyodbc.py)
└── MSDialect_adodbapi (adodbapi.py)
```

### Compiler 類別（全在 base.py）

| 類別 | 用途 |
|------|------|
| `MSTypeCompiler` | DDL 中的型別編譯 |
| `MSSQLCompiler` | SQL 語句編譯 |
| `MSSQLStrictCompiler` | 嚴格模式 SQL 編譯 |
| `MSDDLCompiler` | DDL 語句編譯 |
| `MSIdentifierPreparer` | 識別符引號與跳脫 |
| `MSExecutionContext` | 執行上下文（含 identity 處理） |

### SQLAlchemy 入口點

套件透過 `setup.py` 的 entry_points 自動登錄為 `mssql2k.pymssql` dialect：

```python
entry_points={
    "sqlalchemy.dialects": ["mssql2k.pymssql = sqlalchemy_mssql2k.pymssql:dialect"]
}
```

## Key Conventions

### SQL Server 版本常數

比較版本時使用 `base.py` 中定義的 tuple 常數：

```python
MS_2017_VERSION = (14,)
MS_2016_VERSION = (13,)
MS_2014_VERSION = (12,)
MS_2012_VERSION = (11,)
MS_2008_VERSION = (10,)
MS_2005_VERSION = (9,)
MS_2000_VERSION = (8,)
```

透過 `dialect.server_version_info` 取得版本，**注意它可能為 `None`**（已知 bug）。

### 新增自訂型別

型別類別繼承自 SQLAlchemy `sqltypes`，在 `base.py` 中定義，實作 `bind_processor()` 和 `result_processor()` 做型別轉換：

```python
class MY_TYPE(sqltypes.TypeEngine):
    __visit_name__ = "MY_TYPE"

    def bind_processor(self, dialect):
        def process(value):
            ...
        return process

    def result_processor(self, dialect, coltype):
        def process(value):
            ...
        return process
```

新增後在 `MSTypeCompiler` 加入對應的 `visit_MY_TYPE()` 方法。

### 新增 Driver Dialect

在對應的 driver 檔案（如 `pymssql.py`）中，子類別需實作：

- `import_dbapi(cls)` — 匯入 driver 模組
- `_get_server_version_info(connection)` — 解析 `@@version` 字串
- `create_connect_args(url)` — 將 SQLAlchemy URL 轉為 driver 連線參數
- `is_disconnect(e, connection, cursor)` — 偵測斷線例外
- `colspecs` dict — 覆寫型別映射

### Information Schema vs sys catalog

目前 metadata reflection 使用 `INFORMATION_SCHEMA`（`information_schema.py`）。已知 TODO 是改用 `sys.` catalog（效能更好）。修改 reflection 邏輯時請注意這一點。

### 連線字串格式

```
mssql2k+pymssql://user:pass@host:port/dbname?charset=utf8
mssql+pyodbc://user:pass@dsn
```

## Known Issues

- `_get_default_schema_name()` 在 `server_version_info` 為 `None` 時會拋出 `TypeError`（`'<' not supported between 'NoneType' and 'tuple'`）。
- pymssql 的版本字串解析在不同 SQL Server 版本間格式不一致，需要 robust regex。
