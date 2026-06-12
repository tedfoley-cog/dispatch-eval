from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_per_project
from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_only_closed(session):
    """Test that a project with only closed incidents does not appear in results."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is None


def test_get_open_count_per_project_counts_active_and_stable(session):
    """Test that active and stable incidents are counted as open."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["count"] == 2
    assert project_result["project_name"] == project.name


def test_get_open_count_per_project_multiple_projects(session):
    """Test that counts are grouped correctly across multiple projects."""
    project_a = ProjectFactory(name="project-alpha")
    project_b = ProjectFactory(name="project-beta")

    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_a, status=IncidentStatus.stable)

    IncidentFactory(project=project_b, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_per_project(db_session=session)

    result_a = next((r for r in result if r["project_id"] == project_a.id), None)
    result_b = next((r for r in result if r["project_id"] == project_b.id), None)

    assert result_a is not None
    assert result_a["count"] == 3

    assert result_b is not None
    assert result_b["count"] == 1


def test_get_open_count_per_project_excludes_closed(session):
    """Test that closed incidents are excluded from the count."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is None
