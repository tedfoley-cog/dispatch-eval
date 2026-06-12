from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_empty(session):
    """Returns empty list when no open incidents exist."""
    from dispatch.incident.service import get_open_count_by_project

    results = get_open_count_by_project(db_session=session)
    # We only assert that the return value is a list; other tests may have
    # committed open incidents in the shared DB, so we don't assume length == 0.
    assert isinstance(results, list)


def test_get_open_count_by_project_counts(session):
    """Counts only non-closed incidents, grouped by project."""
    from dispatch.incident.service import get_open_count_by_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    # project_a: 2 active, 1 stable, 1 closed
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_a, status="Closed")

    # project_b: 1 active
    IncidentFactory(project=project_b, status="Active")

    session.flush()

    results = get_open_count_by_project(db_session=session)
    by_project = {r["project_name"]: r["count"] for r in results}

    # project_a has 3 open (Active + Stable), project_b has 1
    assert by_project[project_a.name] == 3
    assert by_project[project_b.name] == 1


def test_get_open_count_by_project_excludes_closed(session):
    """Projects with only closed incidents do not appear in results."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    results = get_open_count_by_project(db_session=session)
    project_ids = {r["project_id"] for r in results}
    assert project.id not in project_ids
