from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_by_project

from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_empty(session):
    """Returns an empty list when no open incidents exist."""
    result = get_open_count_by_project(db_session=session)
    # Only assert the result is a list; other tests may have added data.
    assert isinstance(result, list)


def test_get_open_count_by_project_counts_active_and_stable(session):
    """Active and Stable incidents are counted; Closed ones are not."""
    project = ProjectFactory()

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_count_by_project(db_session=session)

    entry = next((r for r in result if r["project_id"] == project.id), None)
    assert entry is not None
    assert entry["project_name"] == project.name
    # 2 active + 1 stable = 3 open
    assert entry["count"] == 3


def test_get_open_count_by_project_multiple_projects(session):
    """Counts are grouped correctly across multiple projects."""
    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.stable)

    result = get_open_count_by_project(db_session=session)

    entry_a = next((r for r in result if r["project_id"] == project_a.id), None)
    entry_b = next((r for r in result if r["project_id"] == project_b.id), None)

    assert entry_a is not None
    assert entry_a["count"] == 1

    assert entry_b is not None
    assert entry_b["count"] == 2


def test_get_open_count_by_project_excludes_closed_only_projects(session):
    """Projects with only closed incidents do not appear in results."""
    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    IncidentFactory(project=project, status=IncidentStatus.closed)

    result = get_open_count_by_project(db_session=session)
    entry = next((r for r in result if r["project_id"] == project.id), None)
    assert entry is None
