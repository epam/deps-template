import logging

from deps_message_flow.sagas.orchestration import SagaInstanceFactory

from deps_template.domain.exceptions import TemplateNotFoundError
from deps_template.domain.interfaces.repositories import (
    ITemplateRepository,
    IVersionRepository,
)
from deps_template.domain.model import Version
from deps_template.messaging.sagas import AutoMarkupSaga
from deps_template.messaging.sagas_data import AutoMarkupSagaData

__all__ = ["AutoMarkupService"]


class AutoMarkupService:
    def __init__(
        self,
        version_repository: IVersionRepository,
        template_repository: ITemplateRepository,
        saga_instance_factory: SagaInstanceFactory,
        auto_markup_saga: AutoMarkupSaga,
        auto_markup_enabled: bool = False,
    ) -> None:
        self._version_repository = version_repository
        self._template_repository = template_repository
        self._saga_instance_factory = saga_instance_factory
        self._auto_markup_saga = auto_markup_saga
        self._auto_markup_enabled = auto_markup_enabled

        self._logger = logging.getLogger(self.__class__.__name__)

    def implement_auto_markup(self, template_id: str, version_id: str, tenant_id: str) -> None:
        if not self._auto_markup_enabled:
            self._logger.warning("AutoMarkup feature is disabled")
            return

        self._check_template_existence(template_id, tenant_id)
        version = self._version_repository.version_of_id(version_id, template_id)

        self.create_auto_markup_saga(version, tenant_id)

    def create_auto_markup_saga(self, version: Version, tenant_id: str) -> None:
        self._saga_instance_factory.create(
            self._auto_markup_saga,
            AutoMarkupSagaData(
                version_id=version.id(),
                template_id=version.template_id(),
                tenant_id=tenant_id,
            ),
        )
        self._logger.info(
            "AutoMarkupSaga for version %s of template %s has been created",
            version.id(),
            version.template_id(),
        )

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
