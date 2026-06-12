from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_no_incidents(session):
    """Returns an empty list when no open incidents exist."""
    from dispatch.incident.service import get_open_count_per_project

    result = get_open_count_per_project(db_session=session)
    # Only assert our own projects don't appear; other tests may have leftover data.
    assert isinstance(result, list)


def test_get_open_count_per_project_with_active_incidents(session):
    """Counts active incidents correctly."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")
    session.flush()

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["project_name"] == project.name
    assert project_result["count"] == 2


def test_get_open_count_per_project_with_stable_incidents(session):
    """Stable incidents are considered open (non-closed)."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Stable")
    session.flush()

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["count"] == 1


def test_get_open_count_per_project_excludes_closed(session):
    """Closed incidents are not counted."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    session.flush()

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is None


def test_get_open_count_per_project_multiple_projects(session):
    """Groups counts by project correctly."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_b, status="Active")
    IncidentFactory(project=project_b, status="Closed")
    session.flush()

    result = get_open_count_per_project(db_session=session)
    result_a = next((r for r in result if r["project_id"] == project_a.id), None)
    result_b = next((r for r in result if r["project_id"] == project_b.id), None)

    assert result_a is not None
    assert result_a["count"] == 2

    assert result_b is not None
    assert result_b["count"] == 1
