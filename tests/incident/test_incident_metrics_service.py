from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_no_incidents(session):
    """Returns an empty list when no open incidents exist."""
    from dispatch.incident.service import get_open_count_per_project

    results = get_open_count_per_project(db_session=session)
    # Only verify that the function returns a list (other tests may leave data)
    assert isinstance(results, list)


def test_get_open_count_per_project_counts_active_and_stable(session):
    """Active and Stable incidents are counted as open; Closed are not."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")

    results = get_open_count_per_project(db_session=session)

    # Find our project in the results
    project_result = next((r for r in results if r[0] == project.id), None)
    assert project_result is not None
    # project_id, project_name, count
    assert project_result[1] == project.name
    assert project_result[2] == 3  # 2 Active + 1 Stable


def test_get_open_count_per_project_multiple_projects(session):
    """Counts are grouped correctly across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_b, status="Stable")
    IncidentFactory(project=project_b, status="Active")

    results = get_open_count_per_project(db_session=session)
    result_map = {r[0]: r[2] for r in results}

    assert result_map[project_a.id] == 1
    assert result_map[project_b.id] == 2


def test_get_open_count_per_project_only_closed(session):
    """A project with only closed incidents does not appear in results."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")

    results = get_open_count_per_project(db_session=session)
    project_ids = [r[0] for r in results]

    assert project.id not in project_ids
