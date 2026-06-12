from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_per_project

from tests.factories import IncidentFactory, ProjectFactory

# ---------------------------------------------------------------------------
# Service-layer tests
# ---------------------------------------------------------------------------


def test_get_open_count_per_project_counts_only_open(session):
    """Only non-closed incidents are counted."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    results = get_open_count_per_project(db_session=session)
    result_map = {row[1]: row[2] for row in results}
    assert result_map[project.name] == 2


def test_get_open_count_per_project_multiple_projects(session):
    """Counts across multiple projects."""
    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.stable)
    IncidentFactory(project=project_b, status=IncidentStatus.closed)
    session.flush()

    results = get_open_count_per_project(db_session=session)
    result_map = {row[1]: row[2] for row in results}
    assert result_map[project_a.name] == 2
    assert result_map[project_b.name] == 1


def test_get_open_count_per_project_all_closed(session):
    """Projects with only closed incidents do not appear in results."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    results = get_open_count_per_project(db_session=session)
    result_map = {row[1]: row[2] for row in results}
    assert project.name not in result_map


# ---------------------------------------------------------------------------
# Endpoint (view function) tests — call the view directly, like existing tests
# ---------------------------------------------------------------------------


def test_get_open_incident_count_view(session, user, organization):
    """Calling the view function returns the expected shape and counts."""
    from dispatch.incident.views import get_open_incident_count

    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    data = get_open_incident_count(db_session=session, current_user=user)

    assert isinstance(data, list)
    result_map = {item["project_name"]: item for item in data}
    assert project.name in result_map
    assert result_map[project.name]["count"] == 2
    assert result_map[project.name]["project_id"] == project.id


def test_get_open_incident_count_view_response_shape(session, user, organization):
    """Each item has project_id, project_name, and count keys."""
    from dispatch.incident.views import get_open_incident_count

    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.active)
    session.flush()

    data = get_open_incident_count(db_session=session, current_user=user)

    item = next(i for i in data if i["project_name"] == project.name)
    assert set(item.keys()) == {"project_id", "project_name", "count"}
    assert item["count"] == 1


def test_get_open_incident_count_view_empty_project(session, user, organization):
    """Projects with only closed incidents are not in the response."""
    from dispatch.incident.views import get_open_incident_count

    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    data = get_open_incident_count(db_session=session, current_user=user)

    project_names = [item["project_name"] for item in data]
    assert project.name not in project_names
