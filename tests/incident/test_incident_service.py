from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project__no_incidents(session):
    """Returns an empty list when there are no incidents."""
    from dispatch.incident.service import get_open_count_by_project

    results = get_open_count_by_project(db_session=session)
    assert results == []


def test_get_open_count_by_project__only_closed(session):
    """Closed incidents are excluded from the count."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")

    results = get_open_count_by_project(db_session=session)
    assert results == []


def test_get_open_count_by_project__mixed_statuses(session):
    """Counts only non-closed incidents, grouped by project."""
    from dispatch.incident.service import get_open_count_by_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    # project_a: 2 active, 1 stable, 1 closed → count = 3
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_a, status="Closed")

    # project_b: 1 active, 1 closed → count = 1
    IncidentFactory(project=project_b, status="Active")
    IncidentFactory(project=project_b, status="Closed")

    results = get_open_count_by_project(db_session=session)
    counts_by_project = {r["project_id"]: r["count"] for r in results}

    assert counts_by_project[project_a.id] == 3
    assert counts_by_project[project_b.id] == 1


def test_get_open_count_by_project__all_open(session):
    """All non-closed statuses are counted."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")

    results = get_open_count_by_project(db_session=session)
    counts_by_project = {r["project_id"]: r["count"] for r in results}

    assert counts_by_project[project.id] == 2
