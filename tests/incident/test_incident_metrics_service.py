from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_returns_list(session):
    """Returns a list of tuples (results may include data from other tests)."""
    from dispatch.incident.service import get_open_count_by_project

    results = get_open_count_by_project(db_session=session)
    assert isinstance(results, list)


def test_get_open_count_by_project_with_open_incidents(session):
    """Returns counts of open (Active/Stable) incidents grouped by project."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    session.flush()

    results = get_open_count_by_project(db_session=session)
    project_result = next((r for r in results if r[0] == project.id), None)
    assert project_result is not None
    assert project_result[1] == project.name
    assert project_result[2] == 3


def test_get_open_count_by_project_excludes_closed(session):
    """Closed incidents are not counted."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_by_project(db_session=session)
    project_result = next((r for r in results if r[0] == project.id), None)
    assert project_result is not None
    assert project_result[2] == 1


def test_get_open_count_by_project_multiple_projects(session):
    """Returns separate counts for each project with open incidents."""
    from dispatch.incident.service import get_open_count_by_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_b, status="Stable")
    session.flush()

    results = get_open_count_by_project(db_session=session)
    result_a = next((r for r in results if r[0] == project_a.id), None)
    result_b = next((r for r in results if r[0] == project_b.id), None)

    assert result_a is not None
    assert result_a[2] == 2
    assert result_b is not None
    assert result_b[2] == 1


def test_get_open_count_by_project_only_closed_project(session):
    """A project with only closed incidents does not appear in results."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_by_project(db_session=session)
    project_result = next((r for r in results if r[0] == project.id), None)
    assert project_result is None
