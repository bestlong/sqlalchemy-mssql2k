from sqlalchemy.dialects import registry
import pytest

registry.register(
    "mssql2k.pymssql", "sqlalchemy_mssql2k.pymssql", "MSDialect_pymssql"
)

pytest.register_assert_rewrite("sqlalchemy.testing.assertions")

from sqlalchemy.testing.plugin.pytestplugin import *
