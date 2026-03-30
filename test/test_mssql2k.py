# import datetime
# import pytest
from pprint import pprint

from sqlalchemy import testing, Table, Column, Integer, func, select, String, MetaData
from sqlalchemy.testing import config
from sqlalchemy.testing import engines
from sqlalchemy.testing import fixtures
# from sqlalchemy.testing.suite import test_dialect
from sqlalchemy.testing.assertions import AssertsCompiledSQL
from sqlalchemy.testing.assertions import AssertsExecutionResults
from sqlalchemy.testing.assertions import eq_

# from sqlalchemy_mssql2k.base import MSDialect, MSSQLCompiler, MSIdentifierPreparer, MSExecutionContext

# import sqlalchemy 

class Mssql2kTest(fixtures.TestBase):

    # def test_1(self):
    #     eq_(1, 1)

    @testing.provide_metadata
    def test_query(self, connection):
        metadata = self.metadata

        # print(connection.__dir__())
        # pprint(vars(connection))

        t = Table(
            "sqlalchemy_t3",
            metadata,
            Column("id", Integer, primary_key=True),
            Column("name", String(50)),
        )

        print(">> metadata: ", metadata)
        metadata.create_all(testing.db)

        # connection.execute(t.insert().values(dict(id=1, name="dante")))
        # connection.execute(t.insert().values(dict(id=2, name="alighieri")))
        # connection.execute(t.insert().values(dict(name="dante")))
        # connection.execute(t.insert().values(dict(name="alighieri")))
        eq_(
            connection.execute(
                select(func.count(t.c.id)).where(func.length(t.c.name) == 5)
            ).scalar(),
            0,
        )

        metadata.drop_all(testing.db)
        # eq_(1, 1)

# def test_1():
#     assert 1==1

# class ConnectionTest(fixtures.TestBase, AssertsExecutionResults, AssertsCompiledSQL):
#     __backend__ = True

    # @config.fixture()
    # def connection(self):
    #     eng = engines.testing_engine(options={"use_reaper": False})

    #     conn = eng.connect()
    #     trans = conn.begin()
    #     yield conn
    #     if trans.is_active:
    #         trans.rollback()
    #     conn.close()
    #     eng.dispose()

    # def test_rowcount(self):
    #     conn = testing.db.connect()
    #     print(conn)
    #     cursor = conn.exec_driver_sql(
    #         "SELECT 1"
    #         )
    #     eq_(cursor.rowcount, 1)
