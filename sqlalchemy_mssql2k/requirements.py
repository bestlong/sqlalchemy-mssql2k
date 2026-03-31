from sqlalchemy.testing.requirements import SuiteRequirements

from sqlalchemy.testing import exclusions

class Requirements(SuiteRequirements):

    @property
    def schemas(self):
        """test_schema and test_schema_2 users exist in the SQL Server 2000
        test DB."""
        return exclusions.open()

    @property
    def array_type(self):
        # ARRAY type not implemented.
        return exclusions.closed()

    @property
    def sane_multi_rowcount(self):
        return exclusions.closed()

    @property
    def offset(self):
        """SQL Server 2000 does not support ROW_NUMBER(), so OFFSET cannot
        be emulated."""
        return exclusions.closed()

    @property
    def bound_limit_offset(self):
        """SQL Server 2000 does not support ROW_NUMBER(), so bound
        LIMIT/OFFSET cannot be emulated."""
        return exclusions.closed()

    @property
    def sql_expression_limit_offset(self):
        """SQL Server 2000 does not support ROW_NUMBER(), so expression-based
        LIMIT/OFFSET cannot be emulated."""
        return exclusions.closed()

    @property
    def datetime_microseconds(self):
        """SQL Server 2000 datetime has ~3.33ms precision, not microseconds."""
        return exclusions.closed()

    @property
    def datetime_implicit_bound(self):
        """SQL Server 2000 / pymssql returns datetime literals as strings."""
        return exclusions.closed()

    @property
    def insert_returning(self):
        """SQL Server 2000 does not support the OUTPUT clause."""
        return exclusions.closed()

    @property
    def insert_executemany_returning(self):
        """SQL Server 2000 does not support the OUTPUT clause."""
        return exclusions.closed()

    @property
    def views(self):
        """SQL Server 2000 supports VIEWs."""
        return exclusions.open()

    @property
    def reflects_pk_names(self):
        """SQL Server 2000 reflects primary key constraint names."""
        return exclusions.open()

    @property
    def temp_table_reflection(self):
        """SQL Server 2000: tempdb.INFORMATION_SCHEMA.COLUMNS does not
        support ## global temp tables."""
        return exclusions.closed()

    @property
    def parens_in_union_contained_select_w_limit_offset(self):
        """SQL Server 2000 cannot do (SELECT TOP n ... ORDER BY ...) UNION."""
        return exclusions.closed()

    @property
    def text_type(self):
        """SQL Server 2000 TEXT/NTEXT columns cannot use = comparisons."""
        return exclusions.closed()

    @property
    def unbounded_varchar(self):
        """SQL Server 2000 does not support VARCHAR(max)."""
        return exclusions.closed()

    @property
    def time_microseconds(self):
        """SQL Server 2000 stores time as DATETIME with ~3.33ms precision."""
        return exclusions.closed()

    @property
    def unicode_data_no_special_types(self):
        """SQL Server 2000 VARCHAR requires proper collation for Unicode;
        use NVARCHAR for non-ASCII. Emoji/extended Unicode in VARCHAR fails."""
        return exclusions.closed()

    @property
    def delete_returning(self):
        """SQL Server 2000 does not support OUTPUT (DELETE ... RETURNING)."""
        return exclusions.closed()

    @property
    def update_returning(self):
        """SQL Server 2000 does not support OUTPUT (UPDATE ... RETURNING)."""
        return exclusions.closed()
