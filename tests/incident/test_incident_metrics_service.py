"""Tests for the incident metrics open-count service function."""

from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project_no_incidents(session):
    """Test that an empty list is returned when there are no open incidents for a new project."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is None


def test_get_open_count_per_project_with_active_incidents(session):
    """Test that active incidents are counted per project."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Active")

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["project_name"] == project.name
    assert project_result["count"] == 2


def test_get_open_count_per_project_with_stable_incidents(session):
    """Test that stable incidents are counted as open."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Stable")

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["count"] == 1


def test_get_open_count_per_project_excludes_closed(session):
    """Test that closed incidents are not counted."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is None


def test_get_open_count_per_project_multiple_projects(session):
    """Test counting across multiple projects."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Stable")
    IncidentFactory(project=project_b, status="Active")
    IncidentFactory(project=project_b, status="Closed")

    result = get_open_count_per_project(db_session=session)
    result_a = next((r for r in result if r["project_id"] == project_a.id), None)
    result_b = next((r for r in result if r["project_id"] == project_b.id), None)

    assert result_a is not None
    assert result_a["count"] == 2

    assert result_b is not None
    assert result_b["count"] == 1


def test_get_open_count_per_project_mixed_statuses(session):
    """Test that only non-closed statuses contribute to the count."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")

    result = get_open_count_per_project(db_session=session)
    project_result = next((r for r in result if r["project_id"] == project.id), None)
    assert project_result is not None
    assert project_result["count"] == 2
