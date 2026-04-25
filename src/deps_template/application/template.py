from typing import Iterable, Optional, TypeVar

from deps_message_flow.events.common import DomainEvent
from deps_message_flow.events.publisher import DomainEventPublisher

from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.interfaces.repositories import (
    IGroupRepository,
    ITemplateRepository,
)
from deps_template.domain.model import Template, TemplateFactory

__all__ = ["TemplateService"]

DE = TypeVar("DE", bound=DomainEvent)


class TemplateService:
    AGGREGATE_TYPE: str = "Template"

    def __init__(
        self,
        template_repository: ITemplateRepository,
        group_repository: IGroupRepository,
        domain_event_publisher: DomainEventPublisher,
    ) -> None:
        self._template_repository = template_repository
        self._group_repository = group_repository
        self._domain_event_publisher = domain_event_publisher

    def all_templates_of_tenant(self, tenant_id: str) -> Iterable[Template]:
        return self._template_repository.all_templates_of_tenant(tenant_id)

    def get_template_of_id(self, template_id: str, tenant_id: str) -> Template:
        return self._template_repository.template_of_id(template_id, tenant_id)

    def create_template(
        self,
        name: str,
        language: str,
        engine: str,
        tenant_id: str,
        description: Optional[str] = None,
        template_id: Optional[str] = None,
        group_id: Optional[str] = None,
    ) -> Template:
        template = TemplateFactory.make(
            name=name,
            language=language,
            engine=engine,
            tenant_id=tenant_id,
            template_id=template_id,
            description=description,
        )
        self._add_template_to_group(template, group_id)
        self._template_repository.save(template=template)
        self._publish_events(template)

        return template

    def create_from(
        self,
        src_template_id: str,
        name: str,
        language: str,
        engine: str,
        tenant_id: str,
        description: Optional[str] = None,
        template_id: Optional[str] = None,
        group_id: Optional[str] = None,
    ) -> Template:
        self._check_template_existence(src_template_id, tenant_id)
        template = TemplateFactory.make_from(
            src_template_id=src_template_id,
            name=name,
            language=language,
            engine=engine,
            tenant_id=tenant_id,
            template_id=template_id,
            description=description,
        )
        self._add_template_to_group(template, group_id)
        self._template_repository.save(template=template)
        self._publish_events(template)

        return template

    def delete_template(self, template_id: str, tenant_id: str) -> None:
        template = self._template_repository.template_of_id(template_id, tenant_id)
        self._template_repository.delete(template)

        self._publish_events(template)

    def delete_templates(self, template_ids: list[str], tenant_id: str) -> None:
        templates = self._template_repository.templates_of_ids(set(template_ids), tenant_id)
        self._template_repository.delete_all(templates)
        for template in templates:
            self._publish_events(template)

    def _add_template_to_group(self, template: Template, group_id: Optional[str] = None) -> None:
        tenant_id = template.tenant_id()
        if group_id:
            group = self._group_repository.group_of_id(group_id, tenant_id)
        else:
            group = self._group_repository.find_default_group_of_tenant(tenant_id)

        if group is None:
            raise RuntimeError(f"Failed to create template: tenant {tenant_id} doesn't have a default group")

        group.add_template(template)

    def _check_template_existence(
        self,
        template_id: str,
        tenant_id: str,
    ) -> None:
        if not self._template_repository.has_template(
            template_id=template_id,
            tenant_id=tenant_id,
        ):
            raise TemplateNotFoundError(template_id)

    def _publish_events(self, template: Template) -> None:
        self._domain_event_publisher.publish(
            self.AGGREGATE_TYPE,
            template.id(),
            template.events,
        )
