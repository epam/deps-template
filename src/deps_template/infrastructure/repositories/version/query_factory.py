from sqlalchemy import Column, Text, and_, delete, select, text
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.sql import Delete, Insert, Select

from deps_template.infrastructure.tables import (
    markup_table,
    reference_page_table,
    version_table,
)


class VersionQueryFactory:
    def __init__(self) -> None:
        self._version_table_schema = version_table
        self._reference_page_table_schema = reference_page_table
        self._markup_table_schema = markup_table

    @property
    def version_id_column(self) -> list[Column]:
        return [self._version_table_schema.c.id]

    @property
    def raw_select_version_query(self) -> str:
        return (
            "with rp as ("
            "select rp.id, rp.blob_name, rp.version_id, rp.order, jsonb_agg(to_jsonb(m) - 'id') as markups "
            "from reference_page rp "
            "left join markup m "
            "on m.reference_page_id = rp.id "
            "group by rp.id, rp.blob_name, rp.version_id "
            "), result as ("
            "select v.id, v.name, v.template_id, v.created_at, v.description, "
            "jsonb_agg(to_jsonb(rp) - 'version_id') as reference_pages, "
            "v.original_files "
            "from version v "
            "left join rp "
            "on rp.version_id = v.id "
            "where {0} "
            "group by v.id, v.name, v.template_id "
            ") "
            "select to_jsonb(result) from result;"
        )

    def insert_version(self) -> Insert:
        return insert(self._version_table_schema)

    def insert_reference_pages(self) -> Insert:
        return insert(self._reference_page_table_schema)

    def insert_markups(self) -> Insert:
        return insert(self._markup_table_schema)

    def delete_version(self, version_id: str, template_id: str) -> Delete:
        return delete(self._version_table_schema).where(
            and_(
                self._version_table_schema.c.id == version_id,
                self._version_table_schema.c.template_id == template_id,
            )
        )

    def select_version(self) -> Text:
        return text(self.raw_select_version_query.format("v.id = :version_id and v.template_id = :template_id"))

    def select_newest_version(self):
        return text(
            self.raw_select_version_query.format(
                "v.template_id = :template_id and "
                "v.created_at = (select max(vr.created_at) from version vr where vr.template_id = :template_id)"
            )
        )

    def select_all_versions(self) -> Text:
        return text(self.raw_select_version_query.format("v.template_id = :template_id"))

    def select_versions_by_ids(self) -> Text:
        return text(self.raw_select_version_query.format("v.id in :version_ids and v.template_id = :template_id"))

    def select_version_id_by(self, version_id: str, template_id: str) -> Select:
        return select(self.version_id_column).where(
            and_(
                self._version_table_schema.c.id == version_id,
                self._version_table_schema.c.template_id == template_id,
            )
        )

    def select_version_id_batch_by(self, version_ids: set[str], template_id: str) -> Select:
        return select(self.version_id_column).where(
            and_(
                self._version_table_schema.c.template_id == template_id,
                self._version_table_schema.c.id.in_(version_ids),
            )
        )

    def delete_version_batch(self, stored_version_ids: set[str], template_id: str) -> Delete:
        return delete(self._version_table_schema).where(
            and_(
                self._version_table_schema.c.id.in_(stored_version_ids),
                self._version_table_schema.c.template_id == template_id,
            )
        )
