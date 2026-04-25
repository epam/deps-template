import pytest

from deps_template.domain.exceptions import VersionNotFoundError
from deps_template.domain.model import Version, VersionDeleted


class TestVersionRepository:
    def test_version_of_id__version_not_exists__not_found_error(self, version_repository, full_version):
        with pytest.raises(VersionNotFoundError):
            version_repository.version_of_id(full_version.id(), full_version.template_id())

    def test_newest_version_of_template__version_not_exists__not_found_error(self, version_repository, full_version):
        with pytest.raises(VersionNotFoundError):
            version_repository.newest_version_of_template(full_version.template_id())

    def test_newest_version_of_template__version_exists__newest_found(
        self, version_repository, full_version, version_factory
    ):
        version_repository.save(full_version)
        version_repository.save(version_factory(template_id=full_version.template_id))
        newest_version = version_factory(template_id=full_version.template_id)
        version_repository.save(newest_version)

        res = version_repository.newest_version_of_template(full_version.template_id())

        self._check_versions_for_equality(res, newest_version)

    def test_versions_of_ids__versions_exists__versions(self, version_repository, full_version):
        version_repository.save(full_version)
        fetched_versions = version_repository.versions_of_ids(
            version_ids=[full_version.id()], template_id=full_version.template_id()
        )
        assert len(fetched_versions) == 1
        self._check_version_batches_for_equality(fetched_versions, [full_version])

    def test_versions_of_ids__several_versions__all_fetched(self, version_repository, full_version, full_version2):
        assert full_version.template_id() == full_version2.template_id()
        version_repository.save(full_version)
        version_repository.save(full_version2)
        fetched_versions = version_repository.versions_of_ids(
            version_ids=[full_version.id(), full_version2.id()], template_id=full_version.template_id()
        )
        assert len(fetched_versions) == 2
        self._check_version_batches_for_equality([full_version, full_version2], fetched_versions)

    def test_versions_of_ids__versions_doesnt_exist__not_found(self, version_repository, full_version):
        with pytest.raises(VersionNotFoundError):
            version_repository.versions_of_ids(version_ids=[full_version.id()], template_id=full_version.template_id())

    def test_versions_of_ids__some_versions_not_found__not_found(self, version_repository, full_version):
        version_repository.save(full_version)
        with pytest.raises(VersionNotFoundError):
            version_repository.versions_of_ids(
                version_ids=[full_version.id(), "otherId"], template_id=full_version.template_id()
            )

    def test_save__version_not_exists__stored(self, version_repository, full_version):
        version_repository.save(full_version)

        res = version_repository.version_of_id(full_version.id(), full_version.template_id())

        self._check_versions_for_equality(res, full_version)

    def test_save__version_without_markup_not_exists__stored(self, version_repository, version_without_markups):
        version_repository.save(version_without_markups)

        res = version_repository.version_of_id(version_without_markups.id(), version_without_markups.template_id())

        self._check_versions_for_equality(res, version_without_markups)

    def test_save__version_exists__updated(self, version_repository, full_version, version_factory):
        version_repository.save(full_version)
        updated_version = version_factory(id_=full_version.id, template_id=full_version.template_id)
        version_repository.save(updated_version)

        res = version_repository.version_of_id(full_version.id(), full_version.template_id())

        self._check_versions_for_equality(res, updated_version)

    def test_all_versions_of_template__versions_not_exist__empty_list(self, version_repository, full_version):
        res = version_repository.all_versions_of_template(full_version.template_id())

        assert res == []

    def test_save_all__versions_not_exist__stored(self, version_repository, version_factory, version_without_markups):
        version1 = version_factory(template_id=version_without_markups.template_id)
        version2 = version_factory(template_id=version_without_markups.template_id)
        version_list = [version_without_markups, version1, version2]
        version_repository.save_all(version_list)

        res = version_repository.all_versions_of_template(version_without_markups.template_id())

        self._check_version_batches_for_equality(res, version_list)

    def test_save_all__versions_exist__updated(
        self, version_repository, full_version, version_factory, version_without_markups
    ):
        version1 = version_factory(template_id=full_version.template_id)
        version2 = version_factory(template_id=full_version.template_id)
        version_list = [full_version, version1, version2]
        version_repository.save_all(version_list)

        assert version_repository.all_versions_of_template(full_version.template_id())

        changed_version1 = version_factory(id_=full_version.id, template_id=full_version.template_id)
        changed_version2 = version_factory(id_=version1.id, template_id=full_version.template_id)
        changed_version3 = version_factory(id_=version2.id, template_id=full_version.template_id)
        changed_version_list = [changed_version1, changed_version2, changed_version3]
        version_repository.save_all(changed_version_list)

        res = version_repository.all_versions_of_template(full_version.template_id())

        self._check_version_batches_for_equality(res, changed_version_list)

    def test_save_all__versions_without_markups_exist__updated(
        self, version_repository, version_factory, version_without_markups
    ):
        version1 = version_factory(template_id=version_without_markups.template_id)
        version2 = version_factory(template_id=version_without_markups.template_id)
        version_list = [version_without_markups, version1, version2]
        version_repository.save_all(version_list)

        assert version_repository.all_versions_of_template(version_without_markups.template_id())

        changed_version1 = version_factory(
            id_=version_without_markups.id, template_id=version_without_markups.template_id
        )
        changed_version2 = version_factory(id_=version1.id, template_id=version_without_markups.template_id)
        changed_version3 = version_factory(id_=version2.id, template_id=version_without_markups.template_id)
        changed_version_list = [changed_version1, changed_version2, changed_version3]
        version_repository.save_all(changed_version_list)

        res = version_repository.all_versions_of_template(version_without_markups.template_id())

        self._check_version_batches_for_equality(res, changed_version_list)

    def test_save_all__empty_list__no_error(self, version_repository):
        assert version_repository.save_all([]) is None

    def test_delete__version_exists__deleted(self, version_repository, full_version):
        version_repository.save(full_version)
        assert version_repository.version_of_id(full_version.id(), full_version.template_id())

        version_repository.delete(full_version)

        with pytest.raises(VersionNotFoundError):
            version_repository.version_of_id(full_version.id(), full_version.template_id())
        assert isinstance(full_version.events[1], VersionDeleted)

    def test_delete_all__versions_exist__deleted(self, version_repository, full_version, version_factory):
        version1 = version_factory(template_id=full_version.template_id)
        version2 = version_factory(template_id=full_version.template_id)
        version_list = [full_version, version1, version2]
        version_repository.save_all(version_list)
        assert len(version_repository.all_versions_of_template(full_version.template_id())) == 3

        version_repository.delete_all(version_list)

        assert version_repository.all_versions_of_template(full_version.template_id()) == []
        for version in version_list:
            assert isinstance(version.events[1], VersionDeleted)

    def test_delete_all__empty_list__no_error(self, version_repository):
        assert version_repository.delete_all([]) is None

    def test_has_template__template_exists__true(self, template_repository, test_template):
        template_repository.save(test_template)

        res = template_repository.has_template(test_template.id(), test_template.tenant_id())

        assert res is True

    def _check_version_batches_for_equality(self, version_batch1, versions_batch2):
        for version1, version2 in zip(
            sorted(version_batch1, key=lambda x: x.id()),
            sorted(versions_batch2, key=lambda x: x.id()),
        ):
            self._check_versions_for_equality(version1, version2)

    @staticmethod
    def _check_versions_for_equality(version1: Version, version2: Version):
        assert version1.id == version2.id
        assert version1.template_id == version2.template_id
        assert version1.name == version2.name
        assert version1.description == version2.description

        for page1, page2 in zip(version1.reference_pages.values(), version2.reference_pages.values()):
            assert page1.id == page2.id
            assert page1.blob_name == page2.blob_name
            assert page1.order == page2.order
            for markup1, markup2 in zip(
                sorted(page1.markups.values(), key=lambda x: x.code),
                sorted(page2.markups.values(), key=lambda x: x.code),
            ):
                assert markup1 == markup2
