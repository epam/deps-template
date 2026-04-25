from typing import Any
from uuid import uuid4

import pytest

from deps_template.constants import API_PREFIX
from deps_template.domain.interfaces.repositories import (
    ITemplateRepository,
    IVersionRepository,
)
from deps_template.domain.model import DataTypeCode, Template, Version


@pytest.fixture
def set_data_for_markup(
    fake_template_repository: ITemplateRepository,
    fake_version_repository: IVersionRepository,
    test_version_with_page: Version,
    test_template: Template,
):
    fake_template_repository.save(test_template)
    fake_version_repository.save(test_version_with_page)

    return {
        "template_id": test_template.id(),
        "version_id": test_version_with_page.id(),
        "reference_page": [k for k in test_version_with_page.reference_pages.keys()][0],
    }


class TestMakrup:
    url = API_PREFIX + "/templates" + "/%s" + "/versions" + "/%s" + "/markups"

    def test_save_markup_successful(self, client, set_data_for_markup: dict[str, Any]):
        field_id = uuid4().hex
        response = client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {field_id: [[0.1, 0.2, 0.3, 0.4]]},
                "markupTypes": {field_id: DataTypeCode.STRING},
            },
        )

        assert response.status_code == 200

    def test_save_markup__already_exists__no_errors(self, client, set_data_for_markup: dict[str, Any]):
        field_id = uuid4().hex
        client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {field_id: [[0.1, 0.2, 0.3, 0.4]]},
                "markupTypes": {field_id: DataTypeCode.STRING},
            },
        )
        response = client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {field_id: [[0.01, 0.02, 0.03, 0.04]]},
                "markupTypes": {field_id: DataTypeCode.STRING},
            },
        )
        assert response.status_code == 200

    def test_save_markup__non_existing_template__error(self, client, set_data_for_markup: dict[str, Any]):
        field_id = uuid4().hex
        resp = client.put(
            self.url % ("abc", set_data_for_markup["version_id"]),
            json={
                "referencePage": "fake_reference_page",
                "markups": {field_id: [[0.1, 0.2, 0.3, 0.4]]},
                "markupTypes": {field_id: DataTypeCode.STRING},
            },
        )
        assert resp.status_code == 404

    def test_save_markup__wrong_data__no_error(self, client, set_data_for_markup: dict[str, Any]):
        field_id = "fake_field"
        response = client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {field_id: []},
                "markupTypes": {field_id: DataTypeCode.STRING},
            },
        )

        assert response.status_code == 200

    def test_save_markup__with_other_order__is_saving(
        self,
        client,
        set_data_for_markup: dict[str, Any],
    ):
        first_field_id = uuid4().hex
        second_field_id = uuid4().hex
        third_field_id = uuid4().hex

        first_coord = [[0.1, 0.2, 0.3, 0.4]]
        second_coord = [[0.243561, 0.2634, 0.333, 0.454]]
        third_coord = [[0.34, 0.222, 0.53, 0.64]]

        client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {
                    first_field_id: first_coord,
                    second_field_id: second_coord,
                    third_field_id: third_coord,
                },
                "markupTypes": {
                    first_field_id: DataTypeCode.STRING,
                    second_field_id: DataTypeCode.STRING,
                    third_field_id: DataTypeCode.STRING,
                },
            },
        )

        response = client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {
                    first_field_id: third_coord,
                    second_field_id: first_coord,
                    third_field_id: second_coord,
                },
                "markupTypes": {
                    first_field_id: DataTypeCode.STRING,
                    second_field_id: DataTypeCode.STRING,
                    third_field_id: DataTypeCode.STRING,
                },
            },
        )
        assert response.status_code == 200
        updated_markup = client.get(
            f"{API_PREFIX}/templates/{set_data_for_markup['template_id']}/versions/{set_data_for_markup['version_id']}"
        ).json()
        for markup, coordinates in zip(
            updated_markup["referencePages"][0]["markups"], [third_coord, first_coord, second_coord]
        ):
            assert list(markup["coordinates"][0].values()) == coordinates[0]

    def test_save_markup__less_fields__then_was__is_saving_correct(
        self,
        client,
        set_data_for_markup: dict[str, Any],
    ):
        first_field_id = uuid4().hex
        second_field_id = uuid4().hex
        third_field_id = uuid4().hex

        first_coord = [[0.1, 0.2, 0.3, 0.4]]
        second_coord = [[0.243561, 0.2634, 0.333, 0.454]]
        third_coord = [[0.34, 0.222, 0.53, 0.64]]

        client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {
                    first_field_id: first_coord,
                    second_field_id: second_coord,
                    third_field_id: third_coord,
                },
                "markupTypes": {
                    first_field_id: DataTypeCode.STRING,
                    second_field_id: DataTypeCode.STRING,
                    third_field_id: DataTypeCode.STRING,
                },
            },
        )

        client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {
                    first_field_id: third_coord,
                },
                "markupTypes": {
                    first_field_id: DataTypeCode.STRING,
                },
            },
        )

        updated_markup = client.get(
            f"{API_PREFIX}/templates/{set_data_for_markup['template_id']}/versions/{set_data_for_markup['version_id']}"
        ).json()

        assert len(updated_markup["referencePages"][0]["markups"]) == 1
        assert list(updated_markup["referencePages"][0]["markups"][0]["coordinates"][0].values()) == third_coord[0]

    def test_save_markup__more_fields__then_was__is_saving_correct(
        self,
        client,
        set_data_for_markup: dict[str, Any],
    ):
        first_field_id = uuid4().hex
        second_field_id = uuid4().hex
        third_field_id = uuid4().hex

        first_coord = [[0.1, 0.1, 0.1, 0.1]]
        second_coord = [[0.2, 0.2, 0.2, 0.2]]
        third_coord = [[0.3, 0.3, 0.3, 0.3]]

        client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {
                    first_field_id: first_coord,
                    second_field_id: second_coord,
                },
                "markupTypes": {
                    first_field_id: DataTypeCode.STRING,
                    second_field_id: DataTypeCode.STRING,
                },
            },
        )

        client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {
                    first_field_id: third_coord,
                    second_field_id: first_coord,
                    third_field_id: second_coord,
                },
                "markupTypes": {
                    first_field_id: DataTypeCode.STRING,
                    second_field_id: DataTypeCode.STRING,
                    third_field_id: DataTypeCode.STRING,
                },
            },
        )

        updated_markup = client.get(
            f"{API_PREFIX}/templates/{set_data_for_markup['template_id']}/versions/{set_data_for_markup['version_id']}"
        ).json()

        assert len(updated_markup["referencePages"][0]["markups"]) == 3
        for markup, coordinates in zip(
            updated_markup["referencePages"][0]["markups"], [third_coord, first_coord, second_coord]
        ):
            assert list(markup["coordinates"][0].values()) == coordinates[0]

    def test_save_markup__no_markups__is_saving_correct(self, client, set_data_for_markup: dict[str, Any]):
        first_field_id = uuid4().hex
        client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {
                    first_field_id: [[0.1, 0.1, 0.1, 0.1]],
                },
                "markupTypes": {
                    first_field_id: DataTypeCode.STRING,
                },
            },
        )

        response = client.put(
            self.url % (set_data_for_markup["template_id"], set_data_for_markup["version_id"]),
            json={
                "referencePage": set_data_for_markup["reference_page"],
                "markups": {},
                "markupTypes": {},
            },
        )
        assert response.status_code == 200

        updated_markup = client.get(
            f"{API_PREFIX}/templates/{set_data_for_markup['template_id']}/versions/{set_data_for_markup['version_id']}"
        ).json()

        assert len(updated_markup["referencePages"][0]["markups"]) == 0
