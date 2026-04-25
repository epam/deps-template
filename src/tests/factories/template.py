import factory
from faker import Faker

from deps_template.domain.model import EntityId, Template, TemplateCreated, TenantId

__all__ = ["TemplateFactory"]

fake = Faker()


class TemplateFactory(factory.Factory):
    class Meta:
        model = Template

    id_ = factory.LazyAttribute(lambda obj: EntityId(fake.pystr()))
    tenant_id = factory.LazyAttribute(lambda obj: TenantId(fake.pystr()))
    name = factory.Faker("pystr")
    language = factory.Faker("pystr")
    engine = factory.Faker("pystr")
    description = factory.Faker("pystr")
    created_at = None
    group_id = None

    @classmethod
    def _adjust_kwargs(cls, **kwargs):
        kwargs["events"] = [
            TemplateCreated(
                template_id=kwargs["id_"],
                tenant_id=kwargs["tenant_id"],
                name=kwargs["name"],
                language=kwargs["language"],
                engine=kwargs["engine"],
            )
        ]
        return kwargs
