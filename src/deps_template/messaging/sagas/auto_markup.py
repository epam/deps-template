import logging

from deps_message_flow.sagas.orchestration_simple_dsl import *

from ..sagas_data import AutoMarkupSagaData, AutoMarkupSteps

__all__ = ["AutoMarkupSaga"]


class AutoMarkupSaga(SimpleSaga[AutoMarkupSagaData]):
    def __init__(self, steps: AutoMarkupSteps) -> None:
        self._saga_definition = (
            self.step()
            .invoke_local(steps.implement_markup)
            .step()
            .invoke_local(steps.add_fields)
            .with_compensation(steps.delete_fields)
            .step()
            .invoke_local(steps.save_markups)
            .build()
        )
        self._logger = logging.getLogger(self.__class__.__name__)

    def on_saga_completed_successfully(self, saga_id: str, data: AutoMarkupSagaData) -> None:
        self._logger.info("AutoMarkupSaga: %s for template: %s is completed successfully", saga_id, data.template_id)

    def on_saga_failed(self, saga_id: str, data: AutoMarkupSagaData) -> None:
        self._logger.error("AutoMarkupSaga: %s for template: %s is failed", saga_id, data.template_id)

    def on_saga_rolled_back(self, saga_id: str, data: AutoMarkupSagaData) -> None:
        self._logger.error("AutoMarkupSaga: %s for template: %s is rolled back", saga_id, data.template_id)
