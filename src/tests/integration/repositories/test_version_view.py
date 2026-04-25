class TestVersionViewTest:
    def test_get_version_views__all_views_returned(
        self,
        version_view_repository,
        version_repository,
        template_repository,
        template_factory,
        version_factory,
    ):
        template = template_factory()
        template_repository.save(template)
        versions = version_factory.build_batch(5, template_id=template.id)
        version_repository.save_all(versions)

        views = version_view_repository.get_version_views_of_template(template.id())

        assert len(views) == len(versions)

        versions.sort(key=lambda v: v.id())
        views.sort(key=lambda v: v["id"])

        for view, version in zip(views, versions):
            assert view["id"] == version.id()
            assert view["name"] == version.name
            assert view["createdAt"] == version.created_at
            assert view["description"] == version.description
