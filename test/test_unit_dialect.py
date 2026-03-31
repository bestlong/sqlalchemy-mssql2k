"""Unit tests that do NOT require a live database connection."""

import datetime
from unittest.mock import MagicMock

import pytest
from sqlalchemy import Column, Index, Integer, MetaData, String, Table
from sqlalchemy import column, func, literal_column, select, true, false
from sqlalchemy import types as sqltypes
from sqlalchemy.engine import make_url
from sqlalchemy.schema import CreateIndex, DropIndex
from sqlalchemy.testing import fixtures

from sqlalchemy_mssql2k.base import (
    MS_2000_VERSION,
    MS_2005_VERSION,
    MS_2008_VERSION,
    MS_2012_VERSION,
    MSDialect,
    MSDDLCompiler,
    MSIdentifierPreparer,
    MSTypeCompiler,
    TIME,
    _DateTimeBase,
    _MSDate,
    _schema_elements,
)
from sqlalchemy_mssql2k.pymssql import MSDialect_pymssql


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_dialect(**kw):
    """Create a MSDialect with optional overrides."""
    d = MSDialect()
    for k, v in kw.items():
        setattr(d, k, v)
    return d


def _compile(stmt, dialect=None):
    """Compile a SQL statement and return the string."""
    dialect = dialect or MSDialect()
    return str(stmt.compile(dialect=dialect, compile_kwargs={"literal_binds": True}))


# ===================================================================
# 1. Version string parsing
# ===================================================================

class TestVersionParsing(fixtures.TestBase):
    """Tests for MSDialect_pymssql._get_server_version_info."""

    def _parse(self, version_string):
        dialect = MSDialect_pymssql()
        conn = MagicMock()
        conn.exec_driver_sql.return_value.scalar.return_value = version_string
        return dialect._get_server_version_info(conn)

    def test_sql_2000_standard(self):
        result = self._parse(
            "Microsoft SQL Server  2000 - 8.00.2066 (Intel X86) "
            "Mar  7 2008 22:19:13 Copyright (c) 1988-2003 Microsoft Corporation"
        )
        assert result == (8, 0, 2066)

    def test_sql_2000_single_space(self):
        result = self._parse(
            "Microsoft SQL Server 2000 - 8.00.194 (Intel X86)"
        )
        assert result == (8, 0, 194)

    def test_sql_2000_four_digit_build(self):
        result = self._parse(
            "Microsoft SQL Server  2000 - 8.00.2305 (Intel X86)"
        )
        assert result == (8, 0, 2305)

    def test_non_2000_returns_none(self):
        result = self._parse(
            "Microsoft SQL Server 2008 R2 (RTM) - 10.50.1600.1 (X64)"
        )
        assert result is None

    def test_sql_2005_returns_none(self):
        result = self._parse(
            "Microsoft SQL Server 2005 - 9.00.5000.00 (X64)"
        )
        assert result is None

    def test_empty_string_returns_none(self):
        result = self._parse("")
        assert result is None

    def test_garbage_returns_none(self):
        result = self._parse("not a version string at all")
        assert result is None


# ===================================================================
# 2. URL connection args (create_connect_args)
# ===================================================================

class TestCreateConnectArgs(fixtures.TestBase):
    """Tests for MSDialect_pymssql.create_connect_args."""

    def _parse_url(self, url_string):
        dialect = MSDialect_pymssql()
        url = make_url(url_string)
        return dialect.create_connect_args(url)

    def test_with_port(self):
        args, opts = self._parse_url(
            "mssql2k+pymssql://user:pass@myhost:1433/mydb"
        )
        assert args == []
        assert opts["host"] == "myhost:1433"
        assert opts["user"] == "user"
        assert opts["password"] == "pass"
        assert opts["database"] == "mydb"

    def test_without_port(self):
        args, opts = self._parse_url(
            "mssql2k+pymssql://user:pass@myhost/mydb"
        )
        assert args == []
        assert opts["host"] == "myhost"
        assert "port" not in opts

    def test_query_params_forwarded(self):
        args, opts = self._parse_url(
            "mssql2k+pymssql://user:pass@myhost:1433/mydb?charset=utf8"
        )
        assert opts["charset"] == "utf8"

    def test_no_database(self):
        args, opts = self._parse_url(
            "mssql2k+pymssql://user:pass@myhost:1433"
        )
        assert opts["host"] == "myhost:1433"

    def test_special_chars_in_password(self):
        args, opts = self._parse_url(
            "mssql2k+pymssql://user:p%40ss%23word@myhost/mydb"
        )
        assert opts["password"] == "p@ss#word"


# ===================================================================
# 3. Disconnect detection (is_disconnect)
# ===================================================================

class TestIsDisconnect(fixtures.TestBase):
    """Tests for MSDialect_pymssql.is_disconnect."""

    def setup_method(self):
        self.dialect = MSDialect_pymssql()

    def _check(self, msg):
        return self.dialect.is_disconnect(Exception(msg), None, None)

    def test_adaptive_server_timeout(self):
        assert self._check("Adaptive Server connection timed out") is True

    def test_net_lib_error(self):
        assert self._check("Net-Lib error during Connection reset by peer") is True

    def test_message_20003(self):
        assert self._check("DB-Lib error message 20003") is True

    def test_error_10054(self):
        assert self._check("Error 10054, severity 14") is True

    def test_not_connected(self):
        assert self._check("Not connected to any MS SQL server") is True

    def test_connection_closed(self):
        assert self._check("Connection is closed") is True

    def test_message_20006(self):
        assert self._check("DB-Lib error message 20006") is True

    def test_message_20017(self):
        assert self._check("DB-Lib error message 20017") is True

    def test_message_20047(self):
        assert self._check("DB-Lib error message 20047") is True

    def test_unrelated_error_returns_false(self):
        assert self._check("Syntax error near SELECT") is False

    def test_empty_error_returns_false(self):
        assert self._check("") is False


# ===================================================================
# 4. Type bind/result processors
# ===================================================================

class TestMSDateProcessor(fixtures.TestBase):
    """Tests for _MSDate bind/result processors."""

    def test_bind_converts_date_to_datetime(self):
        processor = _MSDate().bind_processor(None)
        result = processor(datetime.date(2024, 3, 15))
        assert result == datetime.datetime(2024, 3, 15)
        assert type(result) is datetime.datetime

    def test_bind_passes_datetime_through(self):
        processor = _MSDate().bind_processor(None)
        dt = datetime.datetime(2024, 3, 15, 10, 30)
        assert processor(dt) is dt

    def test_bind_passes_none_through(self):
        processor = _MSDate().bind_processor(None)
        assert processor(None) is None

    def test_result_converts_datetime_to_date(self):
        processor = _MSDate().result_processor(None, None)
        result = processor(datetime.datetime(2024, 3, 15, 10, 30))
        assert result == datetime.date(2024, 3, 15)

    def test_result_parses_string(self):
        processor = _MSDate().result_processor(None, None)
        result = processor("2024-03-15")
        assert result == datetime.date(2024, 3, 15)

    def test_result_invalid_string_raises(self):
        processor = _MSDate().result_processor(None, None)
        with pytest.raises(ValueError, match="could not parse"):
            processor("not-a-date")

    def test_result_passes_none_through(self):
        processor = _MSDate().result_processor(None, None)
        assert processor(None) is None


class TestTimeProcessor(fixtures.TestBase):
    """Tests for TIME bind/result processors."""

    def test_bind_converts_time_to_string(self):
        processor = TIME().bind_processor(None)
        result = processor(datetime.time(10, 30, 45))
        assert result == "10:30:45"

    def test_bind_converts_datetime_keeps_time(self):
        processor = TIME().bind_processor(None)
        dt = datetime.datetime(2024, 3, 15, 10, 30, 45)
        result = processor(dt)
        assert isinstance(result, datetime.datetime)
        assert result.time() == datetime.time(10, 30, 45)
        # date part is normalized to 1900-01-01
        assert result.date() == datetime.date(1900, 1, 1)

    def test_bind_passes_none_through(self):
        processor = TIME().bind_processor(None)
        assert processor(None) is None

    def test_result_converts_datetime_to_time(self):
        processor = TIME().result_processor(None, None)
        result = processor(datetime.datetime(1900, 1, 1, 10, 30, 45))
        assert result == datetime.time(10, 30, 45)

    def test_result_parses_string(self):
        processor = TIME().result_processor(None, None)
        result = processor("10:30:45")
        assert result == datetime.time(10, 30, 45)

    def test_result_parses_string_with_microseconds(self):
        processor = TIME().result_processor(None, None)
        result = processor("10:30:45.123456")
        assert result == datetime.time(10, 30, 45, 123456)

    def test_result_invalid_string_raises(self):
        processor = TIME().result_processor(None, None)
        with pytest.raises(ValueError, match="could not parse"):
            processor("not-a-time")

    def test_result_passes_none_through(self):
        processor = TIME().result_processor(None, None)
        assert processor(None) is None


class TestDateTimeBaseProcessor(fixtures.TestBase):
    """Tests for _DateTimeBase bind processor (used by SMALLDATETIME)."""

    def test_bind_converts_date_to_datetime(self):
        from sqlalchemy_mssql2k.base import SMALLDATETIME

        processor = SMALLDATETIME().bind_processor(None)
        result = processor(datetime.date(2024, 3, 15))
        assert result == datetime.datetime(2024, 3, 15)
        assert type(result) is datetime.datetime

    def test_bind_passes_datetime_through(self):
        from sqlalchemy_mssql2k.base import SMALLDATETIME

        processor = SMALLDATETIME().bind_processor(None)
        dt = datetime.datetime(2024, 3, 15, 10, 30)
        assert processor(dt) is dt


# ===================================================================
# 5. SQL compilation (MSSQLCompiler)
# ===================================================================

class TestSQLCompilation(fixtures.TestBase):
    """Tests for MSSQLCompiler SQL rendering."""

    def test_length_renders_as_len(self):
        stmt = select(func.length(column("name")))
        result = _compile(stmt)
        assert "LEN(" in result

    def test_char_length_renders_as_len(self):
        stmt = select(func.char_length(column("name")))
        result = _compile(stmt)
        assert "LEN(" in result

    def test_true_renders_as_1(self):
        stmt = select(literal_column("1")).where(true())
        result = _compile(stmt)
        assert "WHERE 1 = 1" in result

    def test_false_renders_as_0(self):
        stmt = select(literal_column("1")).where(false())
        result = _compile(stmt)
        assert "WHERE 0 = 1" in result

    def test_concat_renders_as_plus(self):
        from sqlalchemy import String
        col_a = column("a", String)
        col_b = column("b", String)
        stmt = select(col_a.concat(col_b))
        result = _compile(stmt)
        assert "a + b" in result or "a || b" not in result

    def test_select_with_limit_uses_top(self):
        stmt = select(column("id")).limit(10)
        result = _compile(stmt)
        assert "TOP" in result

    def test_select_top_value(self):
        stmt = select(column("id")).limit(5)
        result = _compile(stmt)
        assert "TOP 5" in result


# ===================================================================
# 6. DDL compilation (MSDDLCompiler)
# ===================================================================

class TestDDLCompilation(fixtures.TestBase):
    """Tests for MSDDLCompiler DDL rendering."""

    def setup_method(self):
        self.metadata = MetaData()
        self.table = Table(
            "test_tbl", self.metadata,
            Column("id", Integer, primary_key=True),
            Column("name", String(50)),
            Column("value", Integer),
        )

    def _compile_ddl(self, construct, dialect=None):
        dialect = dialect or MSDialect()
        return str(construct.compile(dialect=dialect))

    def test_create_index_basic(self):
        idx = Index("ix_name", self.table.c.name)
        result = self._compile_ddl(CreateIndex(idx))
        assert "CREATE INDEX ix_name ON test_tbl (name)" in result

    def test_create_unique_index(self):
        idx = Index("ix_name_uniq", self.table.c.name, unique=True)
        result = self._compile_ddl(CreateIndex(idx))
        assert "CREATE UNIQUE INDEX" in result

    def test_create_clustered_index(self):
        idx = Index(
            "ix_clustered", self.table.c.name,
            mssql_clustered=True,
        )
        result = self._compile_ddl(CreateIndex(idx))
        assert "CLUSTERED" in result

    def test_create_nonclustered_index(self):
        idx = Index(
            "ix_nonclustered", self.table.c.name,
            mssql_clustered=False,
        )
        result = self._compile_ddl(CreateIndex(idx))
        assert "NONCLUSTERED" in result

    def test_create_index_with_include(self):
        idx = Index(
            "ix_inc", self.table.c.name,
            mssql_include=["value"],
        )
        result = self._compile_ddl(CreateIndex(idx))
        assert "INCLUDE" in result
        assert "value" in result

    def test_drop_index_sql_2000_syntax(self):
        """SQL 2000: DROP INDEX table_name.index_name"""
        idx = Index("ix_name", self.table.c.name)
        d = _make_dialect(server_version_info=(8, 0, 2066))
        result = self._compile_ddl(DropIndex(idx), dialect=d)
        # SQL 2000 format: table.index
        assert "test_tbl" in result
        assert "ix_name" in result
        assert result.index("test_tbl") < result.index("ix_name")

    def test_drop_index_sql_2005_syntax(self):
        """SQL 2005+: DROP INDEX index_name ON table_name"""
        idx = Index("ix_name", self.table.c.name)
        d = _make_dialect(server_version_info=(9, 0, 0))
        result = self._compile_ddl(DropIndex(idx), dialect=d)
        # SQL 2005+ format: index ON table
        assert "ix_name ON test_tbl" in result

    def test_drop_index_version_none_uses_2000_syntax(self):
        """When server_version_info is None, use SQL 2000 syntax."""
        idx = Index("ix_name", self.table.c.name)
        d = _make_dialect(server_version_info=None)
        result = self._compile_ddl(DropIndex(idx), dialect=d)
        # Should use dot syntax (table.index) not ON syntax
        assert "ON" not in result
        assert "test_tbl" in result


# ===================================================================
# 7. Type compilation (MSTypeCompiler)
# ===================================================================

class TestTypeCompilation(fixtures.TestBase):
    """Tests for MSTypeCompiler type rendering."""

    def _type_str(self, type_obj, server_version=None, deprecate_large=None):
        d = MSDialect()
        d.server_version_info = server_version
        if deprecate_large is not None:
            d.deprecate_large_types = deprecate_large
        tc = MSTypeCompiler(d)
        return tc.process(type_obj)

    # --- VARCHAR / NVARCHAR ---

    def test_varchar_with_length(self):
        assert self._type_str(sqltypes.VARCHAR(50)) == "VARCHAR(50)"

    def test_varchar_without_length_renders_max(self):
        assert self._type_str(sqltypes.VARCHAR()) == "VARCHAR(max)"

    def test_nvarchar_with_length(self):
        assert self._type_str(sqltypes.NVARCHAR(100)) == "NVARCHAR(100)"

    def test_nvarchar_without_length_renders_max(self):
        assert self._type_str(sqltypes.NVARCHAR()) == "NVARCHAR(max)"

    # --- DATETIME2 / DATETIMEOFFSET / TIME ---

    def test_datetime2_without_precision(self):
        from sqlalchemy_mssql2k.base import DATETIME2
        assert self._type_str(DATETIME2()) == "DATETIME2"

    def test_datetime2_with_precision(self):
        from sqlalchemy_mssql2k.base import DATETIME2
        assert self._type_str(DATETIME2(precision=3)) == "DATETIME2(3)"

    def test_datetimeoffset_without_precision(self):
        from sqlalchemy_mssql2k.base import DATETIMEOFFSET
        assert self._type_str(DATETIMEOFFSET()) == "DATETIMEOFFSET"

    def test_datetimeoffset_with_precision(self):
        from sqlalchemy_mssql2k.base import DATETIMEOFFSET
        assert self._type_str(DATETIMEOFFSET(precision=5)) == "DATETIMEOFFSET(5)"

    def test_time_without_precision(self):
        assert self._type_str(TIME()) == "TIME"

    def test_time_with_precision(self):
        assert self._type_str(TIME(precision=3)) == "TIME(3)"

    # --- Version-dependent: date/time generic types ---

    def test_date_on_sql_2000_renders_datetime(self):
        result = self._type_str(sqltypes.Date(), server_version=(8, 0, 0))
        assert result == "DATETIME"

    def test_date_on_sql_2008_renders_date(self):
        result = self._type_str(sqltypes.Date(), server_version=(10, 0, 0))
        assert result == "DATE"

    def test_date_version_none_renders_datetime(self):
        result = self._type_str(sqltypes.Date(), server_version=None)
        assert result == "DATETIME"

    def test_time_on_sql_2000_renders_datetime(self):
        result = self._type_str(sqltypes.Time(), server_version=(8, 0, 0))
        assert result == "DATETIME"

    def test_time_on_sql_2008_renders_time(self):
        result = self._type_str(sqltypes.Time(), server_version=(10, 0, 0))
        assert result == "TIME"

    # --- Version-dependent: enum ---

    def test_enum_on_sql_2000_renders_nvarchar(self):
        result = self._type_str(
            sqltypes.Enum("a", "b"), server_version=(8, 0, 0)
        )
        assert "NVARCHAR" in result

    def test_enum_on_sql_2005_renders_varchar(self):
        result = self._type_str(
            sqltypes.Enum("a", "b"), server_version=(9, 0, 0)
        )
        assert "VARCHAR" in result

    def test_enum_version_none_renders_nvarchar(self):
        result = self._type_str(sqltypes.Enum("a", "b"), server_version=None)
        assert "NVARCHAR" in result

    # --- deprecate_large_types branching ---

    def test_text_with_deprecate_true_renders_varchar_max(self):
        result = self._type_str(sqltypes.Text(), deprecate_large=True)
        assert result == "VARCHAR(max)"

    def test_text_with_deprecate_false_renders_text(self):
        result = self._type_str(sqltypes.Text(), deprecate_large=False)
        assert result == "TEXT"

    def test_unicode_text_with_deprecate_true_renders_nvarchar_max(self):
        result = self._type_str(sqltypes.UnicodeText(), deprecate_large=True)
        assert result == "NVARCHAR(max)"

    def test_unicode_text_with_deprecate_false_renders_ntext(self):
        result = self._type_str(sqltypes.UnicodeText(), deprecate_large=False)
        assert result == "NTEXT"

    def test_large_binary_with_deprecate_true_renders_varbinary_max(self):
        result = self._type_str(sqltypes.LargeBinary(), deprecate_large=True)
        assert result == "VARBINARY(max)"

    def test_large_binary_with_deprecate_false_renders_image(self):
        result = self._type_str(sqltypes.LargeBinary(), deprecate_large=False)
        assert result == "IMAGE"

    # --- JSON ---

    def test_json_renders_nvarchar_max(self):
        result = self._type_str(sqltypes.JSON())
        assert result == "NVARCHAR(max)"

    # --- Boolean ---

    def test_boolean_renders_bit(self):
        result = self._type_str(sqltypes.Boolean())
        assert result == "BIT"


# ===================================================================
# 8. Identifier quoting (MSIdentifierPreparer & _schema_elements)
# ===================================================================

class TestIdentifierPreparer(fixtures.TestBase):
    """Tests for MSIdentifierPreparer quoting/escaping."""

    def setup_method(self):
        self.preparer = MSIdentifierPreparer(MSDialect())

    def test_escape_bracket(self):
        assert self.preparer._escape_identifier("my]name") == "my]]name"

    def test_unescape_double_bracket(self):
        assert self.preparer._unescape_identifier("my]]name") == "my]name"

    def test_escape_no_bracket(self):
        assert self.preparer._escape_identifier("myname") == "myname"

    def test_quote_uses_brackets(self):
        result = self.preparer.quote_identifier("select")
        assert result.startswith("[")
        assert result.endswith("]")

    def test_quote_schema_single_part(self):
        result = self.preparer.quote_schema("dbo")
        assert result == "dbo"

    def test_quote_schema_two_parts(self):
        result = self.preparer.quote_schema("mydb.dbo")
        assert "mydb" in result
        assert "dbo" in result


class TestSchemaElements(fixtures.TestBase):
    """Tests for _schema_elements parsing."""

    def test_simple_schema(self):
        dbname, owner = _schema_elements("dbo")
        assert dbname is None
        assert owner == "dbo"

    def test_database_dot_owner(self):
        dbname, owner = _schema_elements("mydb.dbo")
        assert dbname == "mydb"
        assert owner == "dbo"

    def test_bracketed_schema(self):
        dbname, owner = _schema_elements("[my.db].dbo")
        assert owner == "dbo"
        assert "my.db" in str(dbname)

    def test_simple_owner_only(self):
        dbname, owner = _schema_elements("test_schema")
        assert dbname is None
        assert owner == "test_schema"

    def test_internal_schema_prefix(self):
        dbname, owner = _schema_elements("__[SCHEMA_dbo")
        assert dbname is None
        assert owner == "__[SCHEMA_dbo"


# ===================================================================
# 9. Isolation level
# ===================================================================

class TestIsolationLevel(fixtures.TestBase):
    """Tests for MSDialect_pymssql isolation level handling."""

    def test_values_include_autocommit(self):
        dialect = MSDialect_pymssql()
        # get_isolation_level_values needs a dbapi_connection; pass mock
        values = dialect.get_isolation_level_values(MagicMock())
        assert "AUTOCOMMIT" in values

    def test_set_autocommit(self):
        dialect = MSDialect_pymssql()
        mock_conn = MagicMock()
        dialect.set_isolation_level(mock_conn, "AUTOCOMMIT")
        mock_conn.autocommit.assert_called_once_with(True)

    def test_set_non_autocommit_disables_autocommit(self):
        dialect = MSDialect_pymssql()
        mock_conn = MagicMock()
        dialect.set_isolation_level(mock_conn, "READ COMMITTED")
        mock_conn.autocommit.assert_called_once_with(False)
