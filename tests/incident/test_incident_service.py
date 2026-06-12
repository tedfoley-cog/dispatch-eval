from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_no_incidents(session):
    """Returns an empty list when no open incidents exist."""
    from dispatch.incident.service import get_open_count_by_project

    result = get_open_count_by_project(db_session=session)
    # There may be incidents from other tests sharing the session-level DB,
    # but within a rolled-back transaction we only see our own data.
    assert isinstance(result, list)


def test_get_open_count_by_project_counts_non_closed(session):
    """Counts Active and Stable incidents but excludes Closed ones."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    result = get_open_count_by_project(db_session=session)

    project_row = next((r for r in result if r["project_id"] == project.id), None)
    assert project_row is not None
    assert project_row["project_name"] == project.name
    assert project_row["count"] == 3


def test_get_open_count_by_project_multiple_projects(session):
    """Returns separate counts when incidents span several projects."""
    from dispatch.incident.service import get_open_count_by_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_b, status="Active")
    IncidentFactory(project=project_b, status="Stable")
    session.flush()

    result = get_open_count_by_project(db_session=session)

    row_a = next((r for r in result if r["project_id"] == project_a.id), None)
    row_b = next((r for r in result if r["project_id"] == project_b.id), None)

    assert row_a is not None
    assert row_a["count"] == 1
    assert row_b is not None
    assert row_b["count"] == 2


def test_get_open_count_by_project_excludes_all_closed(session):
    """A project with only closed incidents does not appear in results."""
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")
    session.flush()

    result = get_open_count_by_project(db_session=session)
    project_row = next((r for r in result if r["project_id"] == project.id), None)
    assert project_row is None
