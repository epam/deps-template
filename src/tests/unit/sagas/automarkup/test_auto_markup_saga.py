from unittest import mock
from uuid import uuid4

import pytest
from deps_message_flow.sagas.testing_support import *

from deps_template.messaging.sagas import AutoMarkupSaga
from deps_template.messaging.sagas_data import AutoMarkupSagaData, AutoMarkupSteps


@pytest.mark.auto_markup_saga
def test_auto_markup_saga():
    template_id = str(uuid4())
    version_id = str(uuid4())

    sd = AutoMarkupSagaData(
        version_id=version_id,
        template_id=template_id,
    )
    steps_mock = mock.Mock(AutoMarkupSteps)

    SagaUnitTestSupport.given().saga(
        AutoMarkupSaga(steps_mock),
        sd,
    ).expect_completed_successfully()

    steps_mock.implement_markup.assert_called_once()
    steps_mock.add_fields.assert_called_once()
    steps_mock.save_markups.assert_called_once()
    steps_mock.delete_fields.assert_not_called()


@pytest.mark.auto_markup_saga
def test_auto_markup_saga_failed_before_adding_fields():
    template_id = str(uuid4())
    version_id = str(uuid4())

    sd = AutoMarkupSagaData(
        version_id=version_id,
        template_id=template_id,
    )
    steps_mock = mock.Mock(AutoMarkupSteps)
    steps_mock.add_fields = mock.Mock(side_effect=Exception)

    SagaUnitTestSupport.given().saga(
        AutoMarkupSaga(steps_mock),
        sd,
    )

    steps_mock.implement_markup.assert_called_once()
    steps_mock.add_fields.assert_called_once()
    steps_mock.save_markups.assert_not_called()
