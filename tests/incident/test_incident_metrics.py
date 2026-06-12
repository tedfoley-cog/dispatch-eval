from dispatch.incident.enums import IncidentStatus
from dispatch.incident.models import Incident


def test_get_open_count_by_project_returns_list(session):
    """Returns a list (possibly empty for the current session)."""
    from dispatch.incident.service import get_open_count_by_project

    result = get_open_count_by_project(db_session=session)
    assert isinstance(result, list)


def test_get_open_count_by_project_counts_active_and_stable(session, project):
    """Both active and stable incidents are counted as open."""
    from tests.factories import IncidentFactory
    from dispatch.incident.service import get_open_count_by_project

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    project_row = next((r for r in result if r[0] == project.id), None)
    assert project_row is not None
    assert project_row[2] >= 2


def test_get_open_count_by_project_excludes_closed(session, project):
    """Closed incidents must not appear in the open count."""
    from tests.factories import IncidentFactory
    from dispatch.incident.service import get_open_count_by_project

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    project_row = next((r for r in result if r[0] == project.id), None)
    assert project_row is not None
    open_count = project_row[2]

    # Cross-check against a direct query.
    expected = (
        session.query(Incident)
        .filter(Incident.project_id == project.id)
        .filter(Incident.status != IncidentStatus.closed)
        .count()
    )
    assert open_count == expected


def test_get_open_count_by_project_multiple_projects(session):
    """Results are grouped per project."""
    from tests.factories import IncidentFactory, ProjectFactory
    from dispatch.incident.service import get_open_count_by_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_b, status=IncidentStatus.stable)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    result_map = {r[0]: r[2] for r in result}

    assert result_map.get(project_a.id, 0) >= 2
    assert result_map.get(project_b.id, 0) >= 1


def test_get_open_count_by_project_result_columns(session, project):
    """Each row contains (project_id, project_name, count)."""
    from tests.factories import IncidentFactory
    from dispatch.incident.service import get_open_count_by_project

    IncidentFactory(project=project, status=IncidentStatus.active)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    project_row = next((r for r in result if r[0] == project.id), None)
    assert project_row is not None
    assert project_row[1] == project.name
    assert isinstance(project_row[2], int)
    assert project_row[2] >= 1


def test_get_open_count_by_project_only_closed_yields_no_row(session):
    """A project with only closed incidents should not appear in results."""
    from tests.factories import IncidentFactory, ProjectFactory
    from dispatch.incident.service import get_open_count_by_project

    project = ProjectFactory()
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    project_ids = [r[0] for r in result]
    assert project.id not in project_ids
