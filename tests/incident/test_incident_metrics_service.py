from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_no_incidents(session):
    """Test that open count returns empty when there are no open incidents."""
    from dispatch.incident.service import get_open_count_per_project

    results = get_open_count_per_project(db_session=session)
    assert results == []


def test_get_open_count_per_project_with_active_incidents(session):
    """Test that active incidents are counted."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[1]: r[2] for r in results}
    assert project.name in project_results
    assert project_results[project.name] == 2


def test_get_open_count_per_project_with_stable_incidents(session):
    """Test that stable incidents are counted as open."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Stable")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[1]: r[2] for r in results}
    assert project.name in project_results
    assert project_results[project.name] == 1


def test_get_open_count_per_project_excludes_closed(session):
    """Test that closed incidents are not counted."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[1]: r[2] for r in results}
    assert project.name in project_results
    assert project_results[project.name] == 1


def test_get_open_count_per_project_multiple_projects(session):
    """Test that counts are grouped correctly across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_a, status="Closed")
    IncidentFactory(project=project_b, status="Active")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[1]: r[2] for r in results}
    assert project_results[project_a.name] == 2
    assert project_results[project_b.name] == 1
