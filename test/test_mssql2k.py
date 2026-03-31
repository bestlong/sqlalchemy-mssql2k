from sqlalchemy import testing, Table, Column, Integer, func, select, String
from sqlalchemy.testing import fixtures
from sqlalchemy.testing.assertions import eq_


class Mssql2kTest(fixtures.TestBase):

    @testing.provide_metadata
    def test_query(self, connection):
        metadata = self.metadata

        t = Table(
            "sqlalchemy_t3",
            metadata,
            Column("id", Integer, primary_key=True),
            Column("name", String(50)),
        )

        metadata.create_all(testing.db)

        eq_(
            connection.execute(
                select(func.count(t.c.id)).where(func.length(t.c.name) == 5)
            ).scalar(),
            0,
        )

        metadata.drop_all(testing.db)
