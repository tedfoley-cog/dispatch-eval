from dispatch.incident.enums import IncidentStatus


def test_get_open_count_per_project_no_incidents(session):
    """Returns an empty list when there are no open incidents."""
    from dispatch.incident.service import get_open_count_per_project

    result = get_open_count_per_project(db_session=session)
    assert result == []


def test_get_open_count_per_project_counts_active_and_stable(session, project):
    """Active and Stable incidents are counted as open; Closed are excluded."""
    from dispatch.incident.service import get_open_count_per_project
    from tests.factories import IncidentFactory

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_count_per_project(db_session=session)
    by_project = {r["project_id"]: r for r in result}

    assert project.id in by_project
    assert by_project[project.id]["count"] == 3
    assert by_project[project.id]["project_name"] == project.name


def test_get_open_count_per_project_multiple_projects(session):
    """Counts are grouped correctly across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project
    from tests.factories import IncidentFactory, ProjectFactory

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.stable)

    result = get_open_count_per_project(db_session=session)
    by_project = {r["project_id"]: r for r in result}

    assert by_project[project_a.id]["count"] == 1
    assert by_project[project_b.id]["count"] == 2


def test_get_open_count_per_project_excludes_closed_only(session, project):
    """A project with only closed incidents does not appear in the result."""
    from dispatch.incident.service import get_open_count_per_project
    from tests.factories import IncidentFactory

    IncidentFactory(project=project, status=IncidentStatus.closed)
    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_count_per_project(db_session=session)
    project_ids = [r["project_id"] for r in result]
    assert project.id not in project_ids
