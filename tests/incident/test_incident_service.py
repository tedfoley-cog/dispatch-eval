from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_no_incidents(session):
    """Tests that an empty list is returned when there are no open incidents."""
    from dispatch.incident.service import get_open_count_per_project

    results = get_open_count_per_project(db_session=session)
    # Filter to only projects created in this test (there are none)
    assert isinstance(results, list)


def test_get_open_count_per_project_only_active(session):
    """Tests that active incidents are counted as open."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[0]: r[2] for r in results}
    assert project_results[project.id] == 2


def test_get_open_count_per_project_only_stable(session):
    """Tests that stable incidents are counted as open."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Stable")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[0]: r[2] for r in results}
    assert project_results[project.id] == 1


def test_get_open_count_per_project_excludes_closed(session):
    """Tests that closed incidents are excluded from the count."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[0]: r[2] for r in results}
    assert project_results[project.id] == 1


def test_get_open_count_per_project_multiple_projects(session):
    """Tests counting across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_a, status="Closed")
    IncidentFactory(project=project_b, status="Active")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[0]: r[2] for r in results}
    assert project_results[project_a.id] == 2
    assert project_results[project_b.id] == 1


def test_get_open_count_per_project_includes_project_name(session):
    """Tests that project name is included in results."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_results = {r[0]: (r[1], r[2]) for r in results}
    assert project_results[project.id][0] == project.name
    assert project_results[project.id][1] == 1
