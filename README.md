# sqlalchemy-mssql2k

SQLAlchemy dialect for **Microsoft SQL Server 2000**，透過 [pymssql](https://pymssql.org/) 連線。

## 安裝

```shell
pip install sqlalchemy-mssql2k
```

或從原始碼安裝：

```shell
pip install -e .
```

## 連線字串

```
mssql2k+pymssql://username:password@hostname:1433/dbname?charset=utf8
```

## 支援的型別

`BIGINT`, `BINARY`, `BIT`, `CHAR`, `DATE`, `DATETIME`, `DECIMAL`, `FLOAT`, `IMAGE`, `INTEGER`, `MONEY`, `NCHAR`, `NTEXT`, `NUMERIC`, `NVARCHAR`, `REAL`, `ROWVERSION`, `SMALLDATETIME`, `SMALLINT`, `SMALLMONEY`, `SQL_VARIANT`, `TEXT`, `TIMESTAMP`, `TINYINT`, `UNIQUEIDENTIFIER`, `VARBINARY`, `VARCHAR`, `XML`

## SQL Server 2000 已知限制

| 功能 | 說明 |
|------|------|
| `LIMIT / OFFSET` | 無 `ROW_NUMBER()`，不支援 |
| `OUTPUT` 子句 | `INSERT/UPDATE/DELETE RETURNING` 不可用 |
| `VARCHAR(MAX)` | 需改用 `TEXT` / `NTEXT` |
| `DATETIME` 精度 | 最小間隔約 3.33ms，不支援微秒 |
| `IS DISTINCT FROM` | 無原生語法支援 |
| JSON | SQL Server 2016+ 功能，不支援 |
| Schema | 以資料庫使用者（owner）模擬，無 `CREATE SCHEMA` |

## 開發與測試

請參閱 [README.dev.md](README.dev.md)。
