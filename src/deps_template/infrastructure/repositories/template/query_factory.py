from sqlalchemy import Column, and_, bindparam, delete, insert, select, update
from sqlalchemy.sql import Delete, Insert, Select, Update

from deps_template.infrastructure.tables import template_table


class TemplateQueryFactory:
    def __init__(self) -> None:
        self._template_table_schema = template_table

    @property
    def template_columns(self) -> list[Column]:
        return [
            self._template_table_schema.c.tenant_id,
            self._template_table_schema.c.id,
            self._template_table_schema.c.name,
            self._template_table_schema.c.engine,
            self._template_table_schema.c.language,
            self._template_table_schema.c.group_id,
            self._template_table_schema.c.description,
            self._template_table_schema.c.created_at,
        ]

    @property
    def template_id_column(self) -> list[Column]:
        return [self._template_table_schema.c.id]

    def select_all_templates_by(self, tenant_id: str) -> Select:
        return select(self.template_columns).where(template_table.c.tenant_id == tenant_id)

    def select_template_by(self, template_id: str, tenant_id: str) -> Select:
        return select(self.template_columns).where(
            and_(
                template_table.c.tenant_id == tenant_id,
                template_table.c.id == template_id,
            )
        )

    def select_template_id_by(self, template_id: str, tenant_id: str) -> Select:
        return select(self.template_id_column).where(
            and_(
                template_table.c.tenant_id == tenant_id,
                template_table.c.id == template_id,
            )
        )

    def select_template_id_batch_by(self, template_ids: set[str], tenant_id: str) -> Select:
        return select(self.template_id_column).where(
            and_(
                template_table.c.tenant_id == tenant_id,
                template_table.c.id.in_(template_ids),
            )
        )

    def select_template_batch_by(self, template_ids: set[str], tenant_id: str) -> Select:
        return select(self.template_columns).where(
            and_(
                template_table.c.tenant_id == tenant_id,
                template_table.c.id.in_(template_ids),
            )
        )

    def update_template_with(self, template: dict[str, str]) -> Update:
        return update(self._template_table_schema).where(template_table.c.id == template["id"]).values(**template)

    def update_template_batch(self) -> Update:
        return update(self._template_table_schema).where(template_table.c.id == bindparam("b_id"))

    def insert_template(self) -> Insert:
        return insert(self._template_table_schema)

    def delete_template_with(self, template_id: str, tenant_id: str) -> Delete:
        return delete(self._template_table_schema).where(
            and_(
                template_table.c.id == template_id,
                template_table.c.tenant_id == tenant_id,
            )
        )

    def delete_template_batch_with(self, template_ids: set[str], tenant_id: str) -> Delete:
        return delete(self._template_table_schema).where(
            and_(
                template_table.c.tenant_id == tenant_id,
                template_table.c.id.in_(template_ids),
            )
        )
