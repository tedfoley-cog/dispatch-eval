from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_no_incidents(session):
    from dispatch.incident.service import get_open_count_per_project

    results = get_open_count_per_project(db_session=session)
    # With no incidents created in this transaction, projects with no open
    # incidents should not appear (the query uses an INNER JOIN).
    for entry in results:
        assert entry["count"] > 0


def test_get_open_count_per_project_with_open_incidents(session):
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_result = next((r for r in results if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["project_name"] == project.name
    assert project_result["count"] == 2


def test_get_open_count_per_project_excludes_closed(session):
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_result = next((r for r in results if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["count"] == 1


def test_get_open_count_per_project_multiple_projects(session):
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_b, status="Stable")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    result_a = next((r for r in results if r["project_id"] == project_a.id), None)
    result_b = next((r for r in results if r["project_id"] == project_b.id), None)
    assert result_a is not None
    assert result_a["count"] == 3
    assert result_b is not None
    assert result_b["count"] == 1


def test_get_open_count_per_project_all_closed(session):
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_per_project(db_session=session)
    project_result = next((r for r in results if r["project_id"] == project.id), None)
    assert project_result is None
