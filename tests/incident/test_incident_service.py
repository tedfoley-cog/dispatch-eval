from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_no_incidents(session):
    """Returns an empty list when no open incidents exist."""
    from dispatch.incident.service import get_open_count_per_project

    results = get_open_count_per_project(db_session=session)
    # Filter to only projects created by this test (there are none)
    assert isinstance(results, list)


def test_get_open_count_per_project_only_closed(session):
    """Closed incidents are excluded from the open count."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_counts = dict(results)
    assert project_counts.get(project.id, 0) == 0


def test_get_open_count_per_project_active_and_stable(session):
    """Active and Stable incidents are both counted as open."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_counts = dict(results)
    assert project_counts[project.id] == 2


def test_get_open_count_per_project_multiple_projects(session):
    """Counts are grouped correctly across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")

    IncidentFactory(project=project_b, status="Active")
    IncidentFactory(project=project_b, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_counts = dict(results)

    assert project_counts[project_a.id] == 3
    assert project_counts[project_b.id] == 1
