from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_empty(session):
    """Tests that get_open_count_by_project returns a list (possibly empty for a fresh project)."""
    from dispatch.incident.service import get_open_count_by_project

    results = get_open_count_by_project(db_session=session)
    assert isinstance(results, list)


def test_get_open_count_by_project_counts_active_and_stable(session):
    """Tests that both active and stable incidents are counted as open."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()

    IncidentFactory(status="Active", project=project)
    IncidentFactory(status="Stable", project=project)
    IncidentFactory(status="Closed", project=project)

    results = get_open_count_by_project(db_session=session)
    project_result = next((r for r in results if r[0] == project.id), None)
    assert project_result is not None
    # Only active + stable should be counted (2), not closed
    assert project_result[1] == project.name
    assert project_result[2] == 2


def test_get_open_count_by_project_excludes_closed(session):
    """Tests that closed incidents are not counted."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()

    IncidentFactory(status="Closed", project=project)

    results = get_open_count_by_project(db_session=session)
    project_result = next((r for r in results if r[0] == project.id), None)
    # Project with only closed incidents should not appear
    assert project_result is None


def test_get_open_count_by_project_multiple_projects(session):
    """Tests counting across multiple projects."""
    from dispatch.incident.service import get_open_count_by_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    # Project A: 3 active incidents
    for _ in range(3):
        IncidentFactory(status="Active", project=project_a)

    # Project B: 1 stable incident
    IncidentFactory(status="Stable", project=project_b)

    results = get_open_count_by_project(db_session=session)

    result_a = next((r for r in results if r[0] == project_a.id), None)
    result_b = next((r for r in results if r[0] == project_b.id), None)

    assert result_a is not None
    assert result_a[2] == 3

    assert result_b is not None
    assert result_b[2] == 1
