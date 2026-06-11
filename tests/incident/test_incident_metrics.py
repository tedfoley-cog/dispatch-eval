from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_empty(session):
    """Tests that open count returns empty when no open incidents exist."""
    from dispatch.incident.service import get_open_count_per_project

    results = get_open_count_per_project(db_session=session)
    assert results == []


def test_get_open_count_per_project_with_active_incidents(session):
    """Tests that active incidents are counted as open."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    results_dict = {pid: cnt for pid, _, cnt in results}
    assert results_dict[project.id] == 2


def test_get_open_count_per_project_with_stable_incidents(session):
    """Tests that stable incidents are counted as open."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Stable")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    results_dict = {pid: cnt for pid, _, cnt in results}
    assert results_dict[project.id] == 1


def test_get_open_count_per_project_excludes_closed(session):
    """Tests that closed incidents are not counted."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    results_dict = {pid: cnt for pid, _, cnt in results}
    assert results_dict[project.id] == 1


def test_get_open_count_per_project_multiple_projects(session):
    """Tests counts across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_a, status="Closed")
    IncidentFactory(project=project_b, status="Active")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    results_dict = {pid: cnt for pid, _, cnt in results}
    assert results_dict[project_a.id] == 2
    assert results_dict[project_b.id] == 1


def test_get_open_count_per_project_only_closed(session):
    """Tests that a project with only closed incidents is not in results."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_ids = [pid for pid, _, _ in results]
    assert project.id not in project_ids
