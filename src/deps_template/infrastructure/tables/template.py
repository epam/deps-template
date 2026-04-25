from sqlalchemy import Column, DateTime, ForeignKey, String, Table

from deps_template.extras.datasource import metadata

__all__ = ["template_table"]
template_table = Table(
    "template",
    metadata,
    Column("tenant_id", String(100), primary_key=True),
    Column("id", String(100), primary_key=True),
    Column("name", String(150), nullable=False),
    Column("engine", String(150), nullable=False),
    Column("language", String(150), nullable=False),
    Column("description", String(100)),
    Column("created_at", DateTime, nullable=False),
    Column(
        "group_id",
        String(100),
        ForeignKey("group.id", ondelete="set null", name="template_group_id_fk"),
        nullable=True,
        default=None,
    ),
)
