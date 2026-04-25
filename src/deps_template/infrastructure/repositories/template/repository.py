import copy
from typing import Iterable, Optional

from sqlalchemy.engine.base import Connection

from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.interfaces.repositories import __NOTSET__, ITemplateRepository
from deps_template.domain.model import Template
from deps_template.extras.datasource import Database
from deps_template.infrastructure.tables import template_table

from .mapper import TemplateMapper
from .query_factory import TemplateQueryFactory

__all__ = ["TemplateRepository"]


class TemplateRepository(ITemplateRepository):
    def __init__(self, database: Database) -> None:
        self.db = database
        self._query_factory = TemplateQueryFactory()

    def all_templates_of_tenant(
        self,
        tenant_id: str,
        group_id: Optional[str] = __NOTSET__,  # type: ignore
    ) -> Iterable[Template]:
        query = self._query_factory.select_all_templates_by(tenant_id)
        if group_id is not __NOTSET__:
            query = query.where(template_table.c.group_id == group_id)

        with self.db.connection() as conn:
            rows = conn.execute(query).fetchall()

        return [TemplateMapper.from_dict(row) for row in rows]

    def template_of_id(self, template_id: str, tenant_id: str) -> Template:
        with self.db.connection() as conn:
            if row := conn.execute(self._query_factory.select_template_by(template_id, tenant_id)).fetchone():
                return TemplateMapper.from_dict(row)

            raise TemplateNotFoundError(template_id)

    def templates_of_ids(self, template_ids: set[str], tenant_id: str) -> list[Template]:
        with self.db.connection() as conn:
            raw_templates = conn.execute(
                self._query_factory.select_template_batch_by(template_ids, tenant_id)
            ).fetchall()
            db_template_ids = {raw_tenant["id"] for raw_tenant in raw_templates}
        if not_found := template_ids.difference(db_template_ids):
            raise TemplateNotFoundError(next(iter(not_found)))
        return [TemplateMapper.from_dict(row) for row in raw_templates]

    def save(self, template: Template) -> None:
        raw_template = TemplateMapper.to_dict(template)
        with self.db.connection() as conn:
            if self._find_template(conn, raw_template["id"], raw_template["tenant_id"]):
                self._update(conn, raw_template)
            else:
                self._store(conn, raw_template)

    def save_all(self, templates: list[Template]) -> None:
        if templates:
            tenant_id = templates[0].tenant_id()
            raw_template_batch = [TemplateMapper.to_dict(template) for template in templates]
            new_template_ids = {template.id() for template in templates}
            with self.db.connection() as conn:
                stored_template_ids = self._find_templates(conn, new_template_ids, tenant_id)
                template_ids_for_storing = new_template_ids - stored_template_ids
                self._store_batch(
                    conn, [templ for templ in raw_template_batch if templ["id"] in template_ids_for_storing]
                )
                self._update_batch(conn, [templ for templ in raw_template_batch if templ["id"] in stored_template_ids])

    def delete(self, template: Template) -> None:
        template_id = template.id()
        with self.db.connection() as conn:
            conn.execute(self._query_factory.delete_template_with(template_id, template.tenant_id()))
            template.delete()

    def delete_all(self, templates: list[Template]) -> None:
        if templates:
            tenant_id = templates[0].tenant_id()
            template_ids_to_be_removed = {template.id() for template in templates}
            with self.db.connection() as conn:
                conn.execute(self._query_factory.delete_template_batch_with(template_ids_to_be_removed, tenant_id))

            for template in templates:
                template.delete()

    def has_template(self, template_id: str, tenant_id: str) -> bool:
        with self.db.connection() as conn:
            return bool(self._find_template(conn, template_id, tenant_id))

    def _find_template(self, conn: Connection, template_id: str, tenant_id: str) -> Optional[str]:
        return conn.execute(self._query_factory.select_template_id_by(template_id, tenant_id)).fetchone()

    def _find_templates(self, conn: Connection, template_ids: set[str], tenant_id: str) -> set[str]:
        rows = conn.execute(self._query_factory.select_template_id_batch_by(template_ids, tenant_id)).fetchall()

        return {row["id"] for row in rows}

    def _store(self, conn: Connection, raw_template: dict[str, str]) -> None:
        conn.execute(self._query_factory.insert_template(), raw_template)

    def _update(self, conn: Connection, raw_template: dict[str, str]) -> None:
        conn.execute(self._query_factory.update_template_with(raw_template))

    def _store_batch(self, conn: Connection, raw_templates: list[dict[str, str]]) -> None:
        if raw_templates:
            conn.execute(self._query_factory.insert_template(), raw_templates)

    def _update_batch(self, conn: Connection, raw_templates: list[dict[str, str]]) -> None:
        if raw_templates:
            templates = copy.deepcopy(raw_templates)
            for template in templates:
                template["b_id"] = template.pop("id")

            conn.execute(self._query_factory.update_template_batch(), *templates)
