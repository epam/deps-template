from uuid import uuid4

import factory
from faker import Faker

from deps_template.domain.model import EntityId, Group, TemplateGroupCreated, TenantId

__all__ = ["GroupFactory"]

fake = Faker()


class GroupFactory(factory.Factory):
    class Meta:
        model = Group

    id_ = factory.LazyAttribute(lambda obj: EntityId(uuid4().hex))
    tenant_id = factory.LazyAttribute(lambda obj: TenantId(uuid4().hex))
    name = factory.Faker("word")
    order = None
    is_default = False

    @classmethod
    def _adjust_kwargs(cls, **kwargs):
        kwargs["events"] = [
            TemplateGroupCreated(
                group_id=kwargs["id_"],
                tenant_id=kwargs["tenant_id"],
            )
        ]
        return kwargs
