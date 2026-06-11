from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_by_project
from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_no_incidents(session):
    """Returns an empty list when there are no incidents."""
    result = get_open_count_by_project(db_session=session)
    assert result == []


def test_get_open_count_by_project_only_open(session):
    """Counts active and stable incidents, excludes closed."""
    project = ProjectFactory()

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_count_by_project(db_session=session)

    project_result = next(r for r in result if r["project_id"] == project.id)
    assert project_result["count"] == 3
    assert project_result["project_name"] == project.name


def test_get_open_count_by_project_multiple_projects(session):
    """Returns counts grouped by project."""
    project_a = ProjectFactory(name="project-alpha")
    project_b = ProjectFactory(name="project-beta")

    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.stable)

    result = get_open_count_by_project(db_session=session)

    counts = {r["project_name"]: r["count"] for r in result}
    assert counts["project-alpha"] == 1
    assert counts["project-beta"] == 2


def test_get_open_count_by_project_all_closed(session):
    """Projects with only closed incidents are not included."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_count_by_project(db_session=session)

    project_ids = [r["project_id"] for r in result]
    assert project.id not in project_ids
