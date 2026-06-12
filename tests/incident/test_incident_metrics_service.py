from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_per_project
from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_returns_list(session):
    """Returns a list of tuples with project_id, project_name, and count."""
    results = get_open_count_per_project(db_session=session)
    assert isinstance(results, list)


def test_get_open_count_per_project_counts_active_and_stable(session):
    """Counts both Active and Stable incidents as open."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.commit()

    results = get_open_count_per_project(db_session=session)
    project_result = [r for r in results if r[0] == project.id]
    assert len(project_result) == 1
    assert project_result[0][1] == project.name
    assert project_result[0][2] == 2  # only active + stable


def test_get_open_count_per_project_multiple_projects(session):
    """Groups counts correctly across multiple projects."""
    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.stable)
    session.commit()

    results = get_open_count_per_project(db_session=session)
    result_map = {r[0]: r[2] for r in results}
    assert result_map[project_a.id] == 2
    assert result_map[project_b.id] == 1


def test_get_open_count_per_project_excludes_closed(session):
    """Projects with only closed incidents do not appear in results."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.commit()

    results = get_open_count_per_project(db_session=session)
    project_ids = [r[0] for r in results]
    assert project.id not in project_ids
