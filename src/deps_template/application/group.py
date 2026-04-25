from typing import Optional

from deps_message_flow.events.publisher import DomainEventPublisher

from deps_template import constants
from deps_template.domain.exceptions import BaseTemplateException
from deps_template.domain.interfaces.repositories import (
    IGroupRepository,
    ITemplateRepository,
)
from deps_template.domain.model import Group, GroupFactory

__all__ = ["GroupService"]


class GroupService:
    AGGREGATE_TYPE: str = constants.GROUP_AGGREGATION

    def __init__(
        self,
        group_repository: IGroupRepository,
        template_repository: ITemplateRepository,
        domain_event_publisher: DomainEventPublisher,
    ) -> None:
        self._group_repository = group_repository
        self._template_repository = template_repository
        self._domain_event_publisher = domain_event_publisher

    def create_group(
        self,
        name: str,
        tenant_id: str,
        order: Optional[int] = None,
        is_default: bool = False,
        group_id: Optional[str] = None,
    ) -> Group:
        group = GroupFactory.make(
            tenant_id=tenant_id,
            name=name,
            order=order,
            is_default=is_default,
            group_id=group_id,
        )
        self._group_repository.save(group)

        self._publish_events(group)
        return group

    def all_groups_of_tenant(self, tenant_id: str) -> list[Group]:
        return self._group_repository.all_groups_of_tenant(tenant_id)

    def find_default_group_of_tenant(self, tenant_id: str) -> Optional[Group]:
        return self._group_repository.find_default_group_of_tenant(tenant_id)

    def create_default_group(self, tenant_id: str) -> Group:
        return self.create_group(
            name=constants.DEFAULT_GROUP_NAME,
            is_default=True,
            tenant_id=tenant_id,
        )

    def add_templates_to_default_group(self, tenant_id: str) -> None:
        group = self._group_repository.find_default_group_of_tenant(tenant_id)
        if group is None:
            raise RuntimeError(f"Tenant '{tenant_id}' does not have a default group")
        templates = self._template_repository.all_templates_of_tenant(tenant_id, group_id=None)

        for template in templates:
            group.add_template(template)

        self._template_repository.save_all(templates)  # type: ignore

    def delete_group(self, group_id: str, tenant_id: str) -> None:
        group = self._group_repository.group_of_id(group_id, tenant_id)
        if group.is_default:
            raise BaseTemplateException(f"Group {group_id} is a default group and can't be deleted")
        self._group_repository.delete(group)
        self._publish_events(group)

    def change_group_order(self, group_id: str, new_order: int, tenant_id: str) -> Group:
        group = self._group_repository.group_of_id(group_id, tenant_id)
        group.change_order(new_order)
        self._group_repository.update(group)
        return group

    def change_group_name(self, group_id: str, tenant_id: str, name: str) -> Group:
        group = self._group_repository.group_of_id(group_id, tenant_id)
        group.change_name(name)
        self._group_repository.update(group)
        return group

    def _publish_events(self, group: Group) -> None:
        self._domain_event_publisher.publish(
            self.AGGREGATE_TYPE,
            group.id(),
            group.events,
        )
