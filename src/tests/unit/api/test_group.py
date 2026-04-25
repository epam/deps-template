from http import HTTPStatus
from uuid import uuid4

import pytest

from deps_template import constants
from deps_template.domain.model import TenantId
from deps_template.infrastructure.access_management import user


@pytest.mark.usefixtures("fake_domain_event_publisher")
class TestGroupApi:
    endpoint = constants.API_PREFIX + "/groups"

    def test_create_group__success(self, client, fake_group_repository, test_group):
        request_data = {"name": test_group.name}
        response = client.post(self.endpoint, json=request_data)

        assert response.status_code == HTTPStatus.CREATED
        assert response.json().get("groupId") is not None

    def test_create_template__name_too_long__bad_request(self, client):
        request_data = {"name": "a" * 51}
        response = client.post(self.endpoint, json=request_data)

        assert response.status_code == HTTPStatus.UNPROCESSABLE_ENTITY

    def test_get_groups__all_groups_returned(
        self, client, fake_group_repository, group_factory, this_user, monkeypatch
    ):
        tenant_id = TenantId(uuid4().hex)
        monkeypatch.setitem(this_user, "organisation", tenant_id())
        groups = group_factory.build_batch(10, tenant_id=tenant_id)
        for group in groups:
            fake_group_repository.save(group)

        response = client.get(self.endpoint)
        resp_json = response.json()

        assert response.status_code == HTTPStatus.OK
        assert len(resp_json) == len(groups)
        for left, right in zip(resp_json, groups):
            assert left["id"] == right.id()
            assert left["name"] == right.name
            assert isinstance(left["order"], int)
            assert left["isDefault"] == right.is_default

    def test_delete_group__no_content_returned(self, client, fake_group_repository, test_group):
        fake_group_repository.save(test_group)
        response = client.delete(f"{self.endpoint}/{test_group.id()}")

        assert response.status_code == HTTPStatus.NO_CONTENT

    def test_delete_default_group__bad_error_returned(self, client, group_service):
        tenant = user.get()["organisation"]
        group = group_service.create_default_group(tenant)
        response = client.delete(f"{self.endpoint}/{group.id()}")

        assert response.status_code == HTTPStatus.BAD_REQUEST

    def test_change_group_order(self, client, fake_group_repository, test_group):
        test_group.change_order(2)
        fake_group_repository.save(test_group)
        response = client.put(f"{self.endpoint}/{test_group.id()}/order", json={"order": 5})

        assert response.status_code == HTTPStatus.OK
        assert response.json()["order"] == 5

    def test_change_group_name(self, client, fake_group_repository, test_group):
        test_group.change_name(uuid4().hex)
        fake_group_repository.save(test_group)
        new_name = uuid4().hex
        response = client.put(f"{self.endpoint}/{test_group.id()}/name", json={"name": new_name})

        assert response.status_code == HTTPStatus.OK
        assert response.json()["name"] == new_name
