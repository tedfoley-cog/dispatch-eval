from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project__empty_project(session):
    """Tests that a project with no incidents does not appear in results."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    results = get_open_count_per_project(db_session=session)

    project_results = [r for r in results if r[0] == project.id]
    assert project_results == []


def test_get_open_count_per_project__only_open(session):
    """Tests that only non-closed incidents are counted."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")

    results = get_open_count_per_project(db_session=session)

    project_results = [r for r in results if r[0] == project.id]
    assert len(project_results) == 1
    assert project_results[0][1] == project.name
    assert project_results[0][2] == 2


def test_get_open_count_per_project__multiple_projects(session):
    """Tests that counts are correct across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_b, status="Active")
    IncidentFactory(project=project_b, status="Closed")

    results = get_open_count_per_project(db_session=session)

    results_a = [r for r in results if r[0] == project_a.id]
    results_b = [r for r in results if r[0] == project_b.id]

    assert len(results_a) == 1
    assert results_a[0][2] == 3

    assert len(results_b) == 1
    assert results_b[0][2] == 1


def test_get_open_count_per_project__all_closed(session):
    """Tests that a project with all closed incidents does not appear in results."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")

    results = get_open_count_per_project(db_session=session)

    project_results = [r for r in results if r[0] == project.id]
    assert project_results == []
