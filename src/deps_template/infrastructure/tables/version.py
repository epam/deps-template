from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, Table
from sqlalchemy.dialects.postgresql import JSONB

from deps_template.extras.datasource import metadata

__all__ = ["version_table", "reference_page_table", "markup_table"]

version_table = Table(
    "version",
    metadata,
    Column(
        "template_id",
        String(100),
        ForeignKey("template.id", ondelete="cascade", name="version_template_id_fk"),
        primary_key=True,
    ),
    Column("id", String(100), primary_key=True),
    Column("name", String(150), nullable=False),
    Column("created_at", DateTime, nullable=False),
    Column("original_files", JSONB, nullable=False),
    Column("description", String(100)),
)

reference_page_table = Table(
    "reference_page",
    metadata,
    Column(
        "version_id",
        String(100),
        ForeignKey("version.id", ondelete="cascade", name="reference_page_version_id_fk"),
        primary_key=True,
    ),
    Column("id", String(100), primary_key=True),
    Column("blob_name", String, nullable=False),
    Column("order", Integer, nullable=False),
)

markup_table = Table(
    "markup",
    metadata,
    Column("id", Integer, primary_key=True, autoincrement=True),
    Column(
        "reference_page_id",
        String(100),
        ForeignKey("reference_page.id", ondelete="cascade", name="markup_reference_page_id_fk"),
        primary_key=True,
    ),
    Column("code", String(150), nullable=False),
    Column("type", String(150), nullable=False),
    Column("coordinates", JSONB, nullable=False),
)
