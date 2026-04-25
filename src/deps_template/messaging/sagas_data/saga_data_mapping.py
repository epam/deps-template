from deps_message_flow.sagas.orchestration import SagaDataMapping

from .auto_markup import AutoMarkupSagaData

__all__ = ["make_saga_data_mapping"]


def make_saga_data_mapping() -> SagaDataMapping:
    return SagaDataMapping(
        {
            AutoMarkupSagaData.__name__: AutoMarkupSagaData,
        }
    )
