# 開發說明

## 測試環境需求

- SQL Server 2000（版本 8.00.x）
- Python 3.12+（建議透過 [asdf](https://asdf-vm.com/) 管理）
- [uv](https://github.com/astral-sh/uv) 套件管理工具

---

## 一、資料庫環境準備（由 DBA 執行）

### 1. 建立測試資料庫

以 `sa` 或具 `sysadmin` 權限的帳號連線後執行：

```sql
CREATE DATABASE PYTEST
```

### 2. 建立主測試帳號

此帳號須對 `PYTEST` 資料庫具備 `db_owner` 權限：

```sql
-- 建立 SQL Server 登入
EXEC sp_addlogin 'pytest_user', 'Pytest@2000'

-- 加入資料庫使用者並設為 db_owner
USE PYTEST
EXEC sp_adduser 'pytest_user'
EXEC sp_addrolemember 'db_owner', 'pytest_user'
```

### 3. 建立 schema 測試帳號（schemas 測試必要）

SQLAlchemy 的 `ComponentReflectionTest` 需要 `test_schema` 與 `test_schema_2` 兩個 schema。  
SQL Server 2000 以使用者（user）作為 schema，因此需要建立對應的登入與資料庫使用者：

```sql
-- 建立登入（以 sa 執行）
EXEC sp_addlogin 'test_schema',   'Pytest@2000'
EXEC sp_addlogin 'test_schema_2', 'Pytest@2000'

-- 加入 PYTEST 資料庫使用者並授予必要角色（以 db_owner 執行）
USE PYTEST
EXEC sp_adduser 'test_schema'
EXEC sp_addrolemember 'db_ddladmin',  'test_schema'
EXEC sp_addrolemember 'db_datareader','test_schema'
EXEC sp_addrolemember 'db_datawriter','test_schema'

EXEC sp_adduser 'test_schema_2'
EXEC sp_addrolemember 'db_ddladmin',  'test_schema_2'
EXEC sp_addrolemember 'db_datareader','test_schema_2'
EXEC sp_addrolemember 'db_datawriter','test_schema_2'
```

> **注意：** 不需要執行 `CREATE SCHEMA`。SQL Server 2000 直接以使用者名稱作為 owner prefix（例如 `test_schema.tablename`），只要使用者存在即可。

---

## 二、Python 環境設定

```shell
uv venv
source .venv/bin/activate
uv pip install -e ".[dev]"
```

---

## 三、設定資料庫連線

在專案根目錄的 `setup.cfg` 中加入 `[db]` 區塊：

```ini
[db]
default=mssql2k+pymssql://pytest_user:Pytest%402000@hostname:1433/PYTEST?charset=utf8
```

| 欄位 | 說明 |
|------|------|
| `pytest_user` | 具備 `db_owner` 的測試帳號 |
| `Pytest%402000` | 對應密碼（`Pytest@2000`，`@` URL encode 為 `%40`） |
| `hostname:1433` | SQL Server 2000 主機與連接埠 |
| `PYTEST` | 測試資料庫名稱 |
| `charset=utf8` | 字元集，建議保留 |

---

## 四、執行測試

```shell
uv run pytest test/ -q --no-header -p no:warnings \
    --override-ini="addopts=--tb short -r fxX"
```

### 預期結果

環境正確設定後（含 `test_schema` / `test_schema_2`）的預期結果：

```
856 passed, 441 skipped
```

`skipped` 主要原因：

| 原因 | 數量（約） |
|------|-----------|
| `LIMIT/OFFSET`（SQL 2000 無 `ROW_NUMBER`） | 27 |
| `OUTPUT` 子句（SQL 2000 不支援） | 6 |
| 其他 SQL 2000 不支援功能 | 其餘 |

---

## 五、GitHub Actions CI

CI 分兩個 job：

| Job | 觸發條件 | 說明 |
|-----|---------|------|
| `lint` | 每次 push / PR | 安裝套件 + import 檢查，不需要 DB |
| `integration` | `MSSQL2K_ENABLED = true` | 完整測試，需連線 SQL Server 2000 |

### 啟用整合測試

在 GitHub repo 設定以下兩項：

**Settings → Secrets and variables → Actions → Secrets**

| Name | Value |
|------|-------|
| `MSSQL2K_DB_URL` | `mssql2k+pymssql://pytest_user:Pytest%402000@hostname:1433/PYTEST?charset=utf8` |

**Settings → Secrets and variables → Actions → Variables**

| Name | Value |
|------|-------|
| `MSSQL2K_ENABLED` | `true` |

> `MSSQL2K_ENABLED` 設為 Variable（非 Secret）是因為它控制 job 的 `if` 條件，Secret 無法用於 `if` 判斷式。

