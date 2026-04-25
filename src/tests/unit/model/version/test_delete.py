import pytest

from deps_template.domain.model import DeleteFiles, Version, VersionDeleted


@pytest.mark.version
def test_delete_version(test_version_with_page: Version):
    test_version = test_version_with_page
    test_version.events.clear()

    blob_names = [rp.blob_name for rp in test_version.reference_pages.values()]

    test_version.delete()

    assert 1 == len(test_version.events)
    assert 1 == len(test_version.commands)

    event = test_version.events[0]

    assert isinstance(event, VersionDeleted)
    assert test_version.id() == event.version_id
    assert test_version.template_id() == event.template_id

    command = test_version.commands[0]

    assert isinstance(command, DeleteFiles)
    assert blob_names == command.file_paths
