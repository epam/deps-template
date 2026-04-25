from typing import Any

from sqlalchemy import desc, select

from deps_template.domain.interfaces.repositories import IVersionViewRepository
from deps_template.extras.datasource import Database
from deps_template.infrastructure.tables import version_table

__all__ = ["VersionViewRepository"]


class VersionViewRepository(IVersionViewRepository):
    def __init__(self, database: Database) -> None:
        self.db = database

    def get_version_views_of_template(self, template_id: str) -> list[dict[str, Any]]:
        with self.db.connection() as conn:
            rows = conn.execute(
                select(
                    [
                        version_table.c.id,
                        version_table.c.name,
                        version_table.c.created_at,
                        version_table.c.description,
                    ]
                )
                .where(version_table.c.template_id == template_id)
                .order_by(desc(version_table.c.created_at))
            ).fetchall()
        return [
            {
                "id": row["id"],
                "name": row["name"],
                "createdAt": row["created_at"],
                "description": row["description"],
            }
            for row in rows
        ]
