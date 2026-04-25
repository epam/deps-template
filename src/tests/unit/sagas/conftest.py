from uuid import uuid4

import pytest

from deps_template.domain.model import DataTypeCode


@pytest.fixture
def auto_markup_saga_steps(containers):
    yield containers.saga_steps.auto_markup()


@pytest.fixture
def extracted_markup():
    return {
        str(uuid4()): {
            DataTypeCode.STRING: [
                ("AGENCY", [0.3, 0.4, 0.2, 0.5]),
                ("HELLO", [0.6, 0.2, 0.4, 0.3]),
                ("COOL", [0.4, 0.7, 0.2, 0.2]),
            ],
            DataTypeCode.CHECKMARK: [
                ("key", [0.3, 0.4, 0.2, 0.5]),
            ],
        },
        str(uuid4()): {
            DataTypeCode.STRING: [
                ("key-part-1 key-part-2 key-part-3", [0.3, 0.4, 0.2, 0.5]),
            ],
            DataTypeCode.CHECKMARK: [
                ("CHECKMARK_KEY", [0.6, 0.5, 0.3, 0.2]),
                ("CHECKMARK_KEY_2", [0.3, 0.4, 0.5, 0.4]),
                ("CHECKMARK_KEY_3", [0.1, 0.2, 0.6, 0.7]),
            ],
        },
    }
