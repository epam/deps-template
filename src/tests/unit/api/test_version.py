import json
import random
from uuid import uuid4

import pytest

from deps_template.constants import API_PREFIX
from deps_template.domain.exceptions import VersionNotFoundError
from deps_template.domain.model import EntityId, Version


@pytest.fixture
def test_versions(test_template):
    yield [Version(EntityId(), EntityId(test_template.id()), uuid4().hex) for _ in range(random.randint(1, 5))]


@pytest.fixture
def saved_version(fake_version_repository, test_versions):
    fake_version_repository.save_all(test_versions)


class TestVersions:
    versions_url = API_PREFIX + "/templates" + "/%s" + "/versions"

    @pytest.mark.usefixtures("saved_version", "fake_domain_event_publisher")
    def test_delete_version__successful(
        self, test_template, fake_template_repository, client, test_versions, fake_version_repository
    ):
        fake_template_repository.save(test_template)
        deleted_version_id = test_versions[0].id()
        template_id = test_template.id()
        url = self.versions_url + "/%s"
        response = client.delete(url % (template_id, deleted_version_id))

        assert response.status_code == 204
        assert len(fake_version_repository.all_versions_of_template(template_id)) == len(test_versions) - 1
        with pytest.raises(VersionNotFoundError):
            fake_version_repository.version_of_id(deleted_version_id, template_id)

    @pytest.mark.usefixtures("saved_version")
    def test_delete_version__version_doesnt_exist__error(self, client, test_template, fake_template_repository):
        fake_template_repository.save(test_template)
        url = self.versions_url + "/%s"
        response = client.delete(url % (test_template.id(), "fake"))

        assert response.status_code == 404

    @pytest.mark.usefixtures("saved_version", "fake_domain_event_publisher")
    def test_delete_versions__successful(
        self, test_template, fake_template_repository, client, test_versions, fake_version_repository
    ):
        fake_template_repository.save(test_template)
        deleted_version_id = test_versions[0].id()
        template_id = test_template.id()
        response = client.request(
            "DELETE",
            self.versions_url % template_id,
            content=json.dumps([deleted_version_id]),
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 204
        assert len(fake_version_repository.all_versions_of_template(template_id)) == len(test_versions) - 1
        with pytest.raises(VersionNotFoundError):
            fake_version_repository.version_of_id(deleted_version_id, template_id)

    @pytest.mark.usefixtures("saved_version")
    def test_delete_versions__version_doesnt_exist__error(self, client, test_template, fake_template_repository):
        fake_template_repository.save(test_template)
        response = client.request(
            "DELETE",
            self.versions_url % test_template.id(),
            content=json.dumps(["fake"]),
            headers={"Content-Type": "application/json"},
        )
        assert response.status_code == 404

    def test_get_version__version_returned(
        self, client, test_template, fake_template_repository, fake_version_repository, version_factory
    ):
        fake_template_repository.save(test_template)
        version = version_factory(template_id=test_template.id)
        fake_version_repository.save(version)
        resp = client.get((self.versions_url % test_template.id()) + f"/{version.id()}")
        resp_json = resp.json()

        assert resp.status_code == 200
        assert resp_json["id"] == version.id()
        assert resp_json["templateId"] == version.template_id()
        assert resp_json["name"] == version.name
        assert resp_json["createdAt"] == version.created_at.isoformat()
        assert len(resp_json["referencePages"]) == len(version.reference_pages)

    def test_get_version_views__views_returned(
        self,
        client,
        test_template,
        version_factory,
        fake_version_repository,
        fake_version_view_repository,
        fake_template_repository,
    ):
        fake_template_repository.save(test_template)
        versions = version_factory.build_batch(5, template_id=test_template.id)
        fake_version_repository.save_all(versions)

        resp = client.get(self.versions_url % test_template.id())
        resp_json = resp.json()

        assert resp.status_code == 200
        assert len(resp_json) == len(versions)

        for view, version in zip(resp_json, versions):
            assert view["id"] == version.id()
            assert view["name"] == version.name
            assert view["createdAt"] == version.created_at.isoformat()
            assert view["description"] == version.description

    def test_change_version_name(self, test_template, client, test_versions, fake_version_repository):
        test_versions[0].rename(uuid4().hex)
        fake_version_repository.save(test_versions[0])
        new_name = uuid4().hex
        response = client.patch(
            (self.versions_url % test_template.id()) + f"/{test_versions[0].id()}/name", json={"name": new_name}
        )

        assert response.status_code == 200
        assert response.json()["name"] == new_name
