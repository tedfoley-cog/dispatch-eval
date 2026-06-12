from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_returns_open_incidents(session):
    """Tests that open (non-closed) incidents are counted per project."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    # Create active and stable incidents (both are "open")
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    # Create a closed incident (should not be counted)
    IncidentFactory(project=project, status="Closed")

    session.flush()

    results = get_open_count_by_project(db_session=session)
    project_result = next((r for r in results if r["project_id"] == project.id), None)

    assert project_result is not None
    assert project_result["project_name"] == project.name
    assert project_result["count"] == 2


def test_get_open_count_by_project_multiple_projects(session):
    """Tests counts across multiple projects."""
    from dispatch.incident.service import get_open_count_by_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")

    IncidentFactory(project=project_b, status="Stable")

    session.flush()

    results = get_open_count_by_project(db_session=session)
    result_a = next((r for r in results if r["project_id"] == project_a.id), None)
    result_b = next((r for r in results if r["project_id"] == project_b.id), None)

    assert result_a is not None
    assert result_a["count"] == 3

    assert result_b is not None
    assert result_b["count"] == 1


def test_get_open_count_by_project_excludes_only_closed(session):
    """Tests that only closed incidents are excluded."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    # Only closed incidents
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")

    session.flush()

    results = get_open_count_by_project(db_session=session)
    project_result = next((r for r in results if r["project_id"] == project.id), None)

    # Project with only closed incidents should not appear in results
    assert project_result is None


def test_get_open_count_by_project_empty(session):
    """Tests that an empty database returns an empty list."""
    from dispatch.incident.service import get_open_count_by_project

    # Don't create any incidents; just ensure the function doesn't error.
    # Note: other tests/fixtures may have created incidents, so we just verify
    # the return type is a list of dicts.
    results = get_open_count_by_project(db_session=session)
    assert isinstance(results, list)
    for item in results:
        assert "project_id" in item
        assert "project_name" in item
        assert "count" in item
        assert item["count"] > 0
