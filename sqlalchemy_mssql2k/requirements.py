from sqlalchemy.testing.requirements import SuiteRequirements

from sqlalchemy.testing import exclusions

class Requirements(SuiteRequirements):

    # @property
    # def temp_table_reflection(self):
    #     return exclusions.closed()

    # @property
    # def order_by_col_from_union(self):
    #     """target database supports ordering by a column from a SELECT
    #        inside of a UNION
    #        E.g.  (SELECT id, ...) UNION (SELECT id, ...) ORDER BY id """
    #     return exclusions.open()

    # @property
    # def independent_connections(self):
    #     return exclusions.open()

    # @property
    # def implicitly_named_constraints(self):
    #     """target database must apply names to unnamed constraints."""
    #     return exclusions.open()

    # @property
    # def reflects_pk_names(self):
    #     return exclusions.open()

    # @property
    # def index_reflection(self):
    #     return exclusions.closed()

    # @property
    # def unique_constraint_reflection(self):
    #     """target dialect supports reflection of unique constraints"""
    #     return exclusions.closed()

    # @property
    # def self_referential_foreign_keys(self):
    #     """Target database must support self-referential foreign keys."""
    #     return exclusions.open()

    # @property
    # def returning(self):
    #     """target platform supports RETURNING."""
    #     return exclusions.closed()

    # @property
    # def empty_strings_varchar(self):
    #     """target database can persist/return an empty string with a
    #     varchar. """
    #     return exclusions.open()

    # @property
    # def text_type(self):
    #     """Target database must support an unbounded Text()
    #     type such as TEXT or CLOB """
    #     return exclusions.open()

    # @property
    # def datetime_microseconds(self):
    #     """target dialect supports representation of Python
    #     datetime.datetime() with microsecond objects."""
    #     return exclusions.closed()

    # @property
    # def datetime_historic(self):
    #     """target dialect supports representation of Python
    #     datetime.datetime() objects with historic (pre 1970) values."""
    #     return exclusions.open()

    # @property
    # def date_historic(self):
    #     """target dialect supports representation of Python
    #     datetime.date() objects with historic (pre 1970) values."""
    #     return exclusions.open()

    # @property
    # def time(self):
    #     """target dialect supports representation of Python
    #     datetime.time() objects."""
    #     return exclusions.open()

    # @property
    # def time_microseconds(self):
    #     """target dialect supports representation of Python
    #     datetime.time() with microsecond objects."""
    #     return exclusions.open()

    # @property
    # def unbounded_varchar(self):
    #     """Target database must support VARCHAR with no length"""
    #     return exclusions.open()

    # @property
    # def implements_get_lastrowid(self):
    #     """target dialect implements the executioncontext.get_lastrowid()
    #         method without reliance on RETURNING."""
    #     return exclusions.open()

    # @property
    # def emulated_lastrowid(self):
    #     """target dialect retrieves cursor.lastrowid, or fetches
    #     from a database-side function after an insert() construct executes,
    #     within the get_lastrowid() method.

    #     Only dialects that "pre-execute", or need RETURNING to get last
    #     inserted id, would return closed/fail/skip for this.
    #     """
    #     return exclusions.open()

    # @property
    # def dbapi_lastrowid(self):
    #     """target platform includes a 'lastrowid' accessor on the DBAPI
    #     cursor object.

    #     """
    #     return exclusions.open()

    # @property
    # def schemas(self):
    #     """Target database supports named schemas
    #     """
    #     return exclusions.open()

    # @property
    # def views(self):
    #     """Target database must support VIEWs."""

    #     return exclusions.open()

    # @property
    # def view_reflection(self):
    #     """Target database supports view metadata
    #     """
    #     return exclusions.open()

    # @property
    # def precision_numerics_enotation_large(self):
    #     """Dialect converts small/large scale decimals into scientific notation
    #     """
    #     return exclusions.closed()

    # @property
    # def temporary_tables(self):
    #     """target database supports temporary tables"""
    #     return exclusions.open()

    # @property
    # def temp_table_names(self):
    #     """target dialect supports listing of temporary table names"""
    #     return exclusions.closed()

    # @property
    # def offset(self):
    #     """target database can render OFFSET, or an equivalent, in a
    #     SELECT.
    #     """
    #     return exclusions.open()

    # @property
    # def bound_limit_offset(self):
    #     """target database can render LIMIT and/or OFFSET using a bound
    #     parameter
    #     """

    #     return exclusions.open()

    # @property
    # def duplicate_key_raises_integrity_error(self):
    #     return exclusions.open()

    # @property
    # def parens_in_union_contained_select_w_limit_offset(self):
    #     return exclusions.closed()

    # @property
    # def parens_in_union_contained_select_wo_limit_offset(self):
    #     return exclusions.open()

    # @property
    # def broken_cx_oracle6_numerics(self):
    #     return exclusions.closed()

    # @property
    # def floats_to_four_decimals(self):
    #     return exclusions.closed()

    # @property
    # def server_side_cursors(self):
    #     """Target dialect must support server side cursors."""
    #     return exclusions.closed()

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
