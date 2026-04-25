from sqlalchemy import Boolean, Column, Integer, String, Table

from deps_template.extras.datasource import metadata

__all__ = ["group_table"]
group_table = Table(
    "group",
    metadata,
    Column("id", String(100), primary_key=True),
    Column("tenant_id", String(100)),
    Column("name", String(50), nullable=False),
    Column("order", Integer, nullable=False),
    Column("is_default", Boolean, nullable=False, default=False),
)
