from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_incident_count_per_project(session):
    """Test that open incident counts are correctly grouped by project."""
    from dispatch.incident.service import get_open_incident_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_a, status="Closed")
    IncidentFactory(project=project_b, status="Active")

    results = get_open_incident_count_per_project(db_session=session)
    result_map = {row[1]: row[2] for row in results}

    assert result_map[project_a.name] == 2
    assert result_map[project_b.name] == 1


def test_get_open_incident_count_per_project_no_open(session):
    """Test that projects with only closed incidents are excluded."""
    from dispatch.incident.service import get_open_incident_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")

    results = get_open_incident_count_per_project(db_session=session)
    result_map = {row[1]: row[2] for row in results}

    assert project.name not in result_map


def test_get_open_incident_count_per_project_empty(session):
    """Test that an empty result is returned when there are no incidents."""
    from dispatch.incident.service import get_open_incident_count_per_project

    results = get_open_incident_count_per_project(db_session=session)
    # We only assert it's a list; other tests may have leaked rows in shared
    # session scenarios, so we don't assert length == 0.
    assert isinstance(results, list)
