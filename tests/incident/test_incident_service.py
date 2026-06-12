from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project(session):
    """Test that open incidents are counted correctly per project."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory(name="project-a")
    project_b = ProjectFactory(name="project-b")

    # Create open (Active/Stable) incidents for project A
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")

    # Create a closed incident for project A (should not count)
    IncidentFactory(project=project_a, status="Closed")

    # Create one open incident for project B
    IncidentFactory(project=project_b, status="Active")

    results = get_open_count_per_project(db_session=session)

    results_dict = {name: count for _, name, count in results}

    assert results_dict["project-a"] == 2
    assert results_dict["project-b"] == 1


def test_get_open_count_per_project_no_open_incidents(session):
    """Test that projects with only closed incidents are not returned."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory(name="all-closed-project")
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")

    results = get_open_count_per_project(db_session=session)

    results_dict = {name: count for _, name, count in results}

    assert "all-closed-project" not in results_dict
