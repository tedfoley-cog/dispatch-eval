from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_incident_count_per_project_only_closed(session):
    """A project with only closed incidents should not appear in the results."""
    from dispatch.incident.service import get_open_incident_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")

    result = get_open_incident_count_per_project(db_session=session)
    project_ids = {row[0] for row in result}
    assert project.id not in project_ids


def test_get_open_incident_count_per_project_counts_active_and_stable(session):
    """Active and Stable incidents are counted as open; Closed are excluded."""
    from dispatch.incident.service import get_open_incident_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")

    result = get_open_incident_count_per_project(db_session=session)
    by_project = {row[0]: row[2] for row in result}
    assert by_project[project.id] == 2


def test_get_open_incident_count_per_project_multiple_projects(session):
    """Counts are grouped correctly across multiple projects."""
    from dispatch.incident.service import get_open_incident_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_b, status="Stable")

    result = get_open_incident_count_per_project(db_session=session)
    by_project = {row[0]: row[2] for row in result}
    assert by_project[project_a.id] == 2
    assert by_project[project_b.id] == 1


def test_get_open_incident_count_per_project_excludes_all_closed(session):
    """Projects with only closed incidents should not appear in results."""
    from dispatch.incident.service import get_open_incident_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")

    result = get_open_incident_count_per_project(db_session=session)
    project_ids = {row[0] for row in result}
    assert project.id not in project_ids


def test_get_open_incident_count_per_project_returns_project_name(session):
    """Verifies the project name is included in the result tuples."""
    from dispatch.incident.service import get_open_incident_count_per_project

    project = ProjectFactory(name="my-test-project")
    IncidentFactory(project=project, status="Active")

    result = get_open_incident_count_per_project(db_session=session)
    matching = [row for row in result if row[0] == project.id]
    assert len(matching) == 1
    assert matching[0][1] == "my-test-project"
    assert matching[0][2] == 1


def test_open_count_endpoint(session):
    """Tests the view function directly, mirroring the repo's test style."""
    from dispatch.incident.views import get_open_incident_count

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")

    response = get_open_incident_count(db_session=session)
    by_project = {item.project_id: item for item in response.items}
    assert project.id in by_project
    assert by_project[project.id].count == 2
    assert by_project[project.id].project_name == project.name


def test_open_count_endpoint_excludes_closed_only_projects(session):
    """A project with only closed incidents should not appear in the response."""
    from dispatch.incident.views import get_open_incident_count

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")

    response = get_open_incident_count(db_session=session)
    project_ids = {item.project_id for item in response.items}
    assert project.id not in project_ids
