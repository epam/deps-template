import json
from http import HTTPStatus
from uuid import uuid4

import pytest

from deps_template import constants
from deps_template.domain.model import TenantId


@pytest.mark.usefixtures("add_default_group")
class TestTemplateAPI:
    endpoint = constants.API_PREFIX + "/templates"

    def test_create_template__success(self, fake_template_repository, client, test_template):
        request_data = {
            "name": test_template.name,
            "language": test_template.language,
            "engine": test_template.engine,
            "template_id": test_template.id(),
            "description": "test template",
        }
        response = client.post(self.endpoint, json=request_data)

        assert response.status_code == HTTPStatus.CREATED
        assert response.json().get("templateId") is not None

    def test_create_template__bad_request(self, fake_template_repository, client, test_template):
        request_data = {"name": test_template.name}
        response = client.post(self.endpoint, json=request_data)

        assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

    def test_delete_template__success(self, fake_template_repository, client, test_template, this_user):
        fake_template_repository.save(test_template)

        response = client.delete(f"{self.endpoint}/{test_template.id()}")
        template_exists = fake_template_repository.has_template(test_template.id(), this_user["organisation"])

        assert response.status_code == HTTPStatus.NO_CONTENT
        assert template_exists is False

    def test_delete_template__not_found(self, client, test_template):
        response = client.delete(f"{self.endpoint}/{test_template.id()}")

        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_create_from_success(self, fake_template_repository, client, test_template):
        fake_template_repository.save(test_template)
        request_data = {
            "copyFrom": test_template.id(),
            "name": uuid4().hex,
            "language": uuid4().hex,
            "engine": uuid4().hex,
            "description": "test template",
        }
        response = client.post(self.endpoint + "/from", json=request_data)

        assert response.status_code == HTTPStatus.CREATED
        assert response.json().get("templateId") is not None

    def test_delete_templates__success(self, fake_template_repository, client, test_template, this_user):
        fake_template_repository.save(test_template)
        response = client.request(
            "DELETE",
            f"{self.endpoint}",
            content=json.dumps([test_template.id()]),
            headers={"Content-Type": "application/json"},
        )
        template_exists = fake_template_repository.has_template(test_template.id(), this_user["organisation"])
        assert response.status_code == HTTPStatus.NO_CONTENT
        assert template_exists is False

    def test_delete_templates__not_found(self, fake_template_repository, client, test_template, this_user):
        response = client.request(
            "DELETE",
            f"{self.endpoint}",
            content=json.dumps(["otherId"]),
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == HTTPStatus.NOT_FOUND

    def test_delete_templates__not_all_ids_found__not_found_not_deleted(
        self, fake_template_repository, client, test_template, this_user
    ):
        fake_template_repository.save(test_template)
        response = client.request(
            "DELETE",
            f"{self.endpoint}",
            content=json.dumps([test_template.id(), "otherId"]),
            headers={"Content-Type": "application/json"},
        )
        template_exists = fake_template_repository.has_template(test_template.id(), this_user["organisation"])
        assert response.status_code == HTTPStatus.NOT_FOUND
        assert template_exists

    def test_get_templates__all_templates_returned(
        self, fake_template_repository, client, template_factory, this_user, monkeypatch
    ):
        tenant_id = TenantId(uuid4().hex)
        monkeypatch.setitem(this_user, "organisation", tenant_id())
        templates = template_factory.build_batch(10, tenant_id=tenant_id)
        fake_template_repository.save_all(templates)

        response = client.get(f"{self.endpoint}")
        resp_json = response.json()

        assert response.status_code == HTTPStatus.OK
        assert len(resp_json) == len(templates)
        for left, right in zip(resp_json, templates):
            assert left["id"] == right.id()
            assert left["name"] == right.name
            assert left["language"] == right.language
            assert left["engine"] == right.engine
            assert left["engine"] == right.engine
            # Pydantic v2 serializes UTC datetimes with 'Z' instead of '+00:00'
            expected_created_at = right.created_at.isoformat().replace("+00:00", "Z")
            assert left["createdAt"] == expected_created_at
            assert left["description"] == right.description

    def test_get_template__of_id_returned(self, fake_template_repository, test_template, client):
        fake_template_repository.save(test_template)
        response = client.get(f"{self.endpoint}/{test_template.id()}")
        resp_json = response.json()

        assert response.status_code == HTTPStatus.OK
        assert resp_json["id"] == test_template.id()
        assert resp_json["name"] == test_template.name
        assert resp_json["language"] == test_template.language
        assert resp_json["engine"] == test_template.engine
        # Pydantic v2 serializes UTC datetimes with 'Z' instead of '+00:00'
        expected_created_at = test_template.created_at.isoformat().replace("+00:00", "Z")
        assert resp_json["createdAt"] == expected_created_at
        assert resp_json["description"] == test_template.description

    def test_get_template__nonexistent_id(self, client):
        response = client.get(f"{self.endpoint}/nonexistent_id")
        assert response.status_code == HTTPStatus.NOT_FOUND
