# 開發說明


## Testing

### setuptool

```shell
python setup.py test
```

run unit tests after in-place build (deprecated)

### pytest

需要在 setup.cfg 設定檔設定資料庫連線，內容如下：

```ini
[db]
default=mssql2k+pymssql://username:pass@hostname:port/dbname?charset=utf8
```

```shell
pip -m venv .venv
source .venv/bin/activate
pip install -U pip
pip install pytest
pip install pytest-mypy
pip install '.[dev]'

pytest
```

## 待修

```
File "/home/allen/.asdf/installs/python/3.8.18/lib/python3.8/site-packages/sqlalchemy/engine/default.py", line 520, in initialize
    self.default_schema_name = self._get_default_schema_name(
  File "/home/allen/.asdf/installs/python/3.8.18/lib/python3.8/site-packages/sqlalchemy_mssql2k/base.py", line 2493, in _get_default_schema_name
    if self.server_version_info < MS_2005_VERSION:
TypeError: '<' not supported between instances of 'NoneType' and 'tuple'
```

在 pymssql 用 select @@version 會取得
Microsoft SQL Server  2000 - 8.00.2066 (Intel X86)   May 11 2012 18:41:14   Copyright (c) 1988-2003 Microsoft Corporation  Standard Edition on Windows NT 5.2 (Build 3790: Service Pack 1) 

Microsoft SQL Server 2019 (RTM-GDR) (KB5029377) - 15.0.2104.1 (X64)   Aug 16 2023 00:09:21   Copyright (C) 2019 Microsoft Corporation  Standard Edition (64-bit) on Windows Server 2019 Standard 10.0 <X64> (Build 17763: ) (Hypervisor) 


ischema = information_schema.py
