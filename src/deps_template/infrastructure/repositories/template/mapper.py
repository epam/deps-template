from sqlalchemy.engine.result import RowProxy

from deps_template.domain.model import EntityId, Template, TenantId


class TemplateMapper:
    @staticmethod
    def to_dict(template: Template) -> dict[str, str]:
        return {
            "id": template.id(),
            "tenant_id": template.tenant_id(),
            "name": template.name,
            "language": template.language,
            "engine": template.engine,
            "group_id": template.group_id() if template.group_id else None,
            "description": template.description,
            "created_at": template.created_at,
        }

    @staticmethod
    def from_dict(raw_template: RowProxy) -> Template:
        group_id = raw_template["group_id"]
        return Template(
            id_=EntityId(raw_template["id"]),
            tenant_id=TenantId(raw_template["tenant_id"]),
            name=raw_template["name"],
            language=raw_template["language"],
            engine=raw_template["engine"],
            group_id=EntityId(group_id) if group_id else group_id,
            description=raw_template["description"],
            created_at=raw_template["created_at"],
        )
