import json

import pytest

from deps_template.domain.model import DataTypeCode, Template, TemplateFactory, Version
from deps_template.messaging.handlers import perform_template_extraction_handler

EXPECTED_EXTRACTED_DATA = [
    {
        "fieldPk": "field_code2",
        "data": {
            "sourceId": None,
            "value": True,
            "confidence": 1.0,
            "coordinates": {
                "y": 0.2992299199104309,
                "x": 0.29972752928733826,
                "w": 0.49931880831718445,
                "h": 0.4994499385356903,
                "page": 1,
            },
            "sourceBboxCoordinates": [
                {
                    "sourceId": "c4a5af52310c45e28df2d5ed6bcef781",
                    "bboxes": [
                        {
                            "y": 0.2992299199104309,
                            "x": 0.29972752928733826,
                            "w": 0.49931880831718445,
                            "h": 0.4994499385356903,
                        }
                    ],
                }
            ],
            "sourceTableCoordinates": None,
            "sourceTextCoordinates": None,
            "tableCoordinates": [],
            "setIndex": None,
        },
        "isInGoldenData": False,
    },
    {
        "fieldPk": "field_code1",
        "data": {
            "sourceId": None,
            "value": "i\ni",
            "confidence": 0.17023712158203125,
            "coordinates": {
                "y": 0.1991199105978012,
                "x": 0.1995912790298462,
                "w": 0.3991825580596924,
                "h": 0.3993399441242218,
                "page": 1,
            },
            "sourceBboxCoordinates": [
                {
                    "sourceId": "c4a5af52310c45e28df2d5ed6bcef781",
                    "bboxes": [
                        {
                            "y": 0.1991199105978012,
                            "x": 0.1995912790298462,
                            "w": 0.3991825580596924,
                            "h": 0.3993399441242218,
                        }
                    ],
                }
            ],
            "sourceTableCoordinates": None,
            "sourceTextCoordinates": None,
            "tableCoordinates": [],
            "setIndex": None,
        },
        "isInGoldenData": False,
    },
]


@pytest.fixture
def test_template(this_user):
    return TemplateFactory.make(
        tenant_id=this_user["organisation"],
        name="template_name",
        language="eng",
        engine="TESSERACT",
    )


@pytest.fixture
def full_version(stored_template: Template) -> Version:
    version = stored_template.create_version("version_name")
    version.add_reference_pages(["blob_name"])
    reference_pages_id = list(version.reference_pages.values())[0].id()
    version.save_markup(
        reference_pages_id,
        "field_code1",
        DataTypeCode.STRING,
        [[0.2, 0.2, 0.4, 0.4]],
    )
    version.save_markup(
        reference_pages_id,
        "field_code2",
        DataTypeCode.CHECKMARK,
        [[0.3, 0.3, 0.5, 0.5]],
    )

    return version


@pytest.fixture
def unified_data():
    with open("tests/files/storage/unified_data/3.json") as f:
        return f.read()


@pytest.fixture
def document_image():
    with open("tests/files/passport_image.jpg", "rb") as f:
        return f.read()


@pytest.fixture
def ocred_image_data():
    with open("tests/files/ocred_image.json") as f:
        return json.load(f)


@pytest.fixture
def requests_mock(requests_mock, unified_data, document_image, ocred_image_data):
    requests_mock.register_uri("GET", "http://deps-unifier:8000/api/unifier/v1/unified_data/3", text=unified_data)
    requests_mock.register_uri(
        "GET",
        "http://deps-file-storage:8004/api/storage/v1/file/babb88939bd6457c940fd57b664098ef.png",
        content=document_image,
    )
    requests_mock.register_uri(
        "GET",
        "http://deps-file-storage:8004/api/storage/v1/file/blob_name",
        content=document_image,
    )
    requests_mock.register_uri(
        "POST",
        "http://deps-ocr:8000/api/ocr/v2/extract-text",
        json=ocred_image_data,
    )
    requests_mock.register_uri(
        "PUT",
        "http://deps-extraction:8000/api/extraction/v1/extracted-data/3",
    )
    requests_mock.register_uri(
        "POST",
        "http://deps-omr-api:8000/api/omr/v1/classify",
        json={"label": "circle_checked", "value": True, "probability": 1.0, "x": 50.0, "y": 1.0, "w": 50.0, "h": 1.0},
    )

    yield requests_mock


def test_perform_extraction__success(perform_template_extraction_command_message, requests_mock):
    message_list = perform_template_extraction_handler(perform_template_extraction_command_message)

    message_info = message_list[0]
    response_json = requests_mock.last_request.json()

    assert json.loads(message_info.payload) == {"error_type": None, "error_message": None}
    assert message_info.headers["reply_outcome_type"] == "SUCCESS"
    assert message_info.headers["reply_type"] == "PerformExtractionStepReply"

    for el in response_json:
        el["data"].pop("id")

    assert response_json == EXPECTED_EXTRACTED_DATA
