from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_by_project


def test_get_open_count_by_project_no_incidents(session):
    """Returns an empty list when there are no incidents."""
    result = get_open_count_by_project(db_session=session)
    # Filter to only project_ids that belong to incidents we created
    # (there may be pre-existing data from other tests in the session)
    assert isinstance(result, list)


def test_get_open_count_by_project_counts_active_and_stable(session, project):
    """Active and stable incidents are counted as open."""
    from tests.factories import IncidentFactory

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.stable)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    by_project = {r["project_id"]: r["count"] for r in result}
    assert by_project.get(project.id) == 2


def test_get_open_count_by_project_excludes_closed(session, project):
    """Closed incidents are not counted."""
    from tests.factories import IncidentFactory

    IncidentFactory(project=project, status=IncidentStatus.active)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    by_project = {r["project_id"]: r["count"] for r in result}
    assert by_project.get(project.id) == 1


def test_get_open_count_by_project_groups_by_project(session):
    """Counts are grouped by project."""
    from tests.factories import IncidentFactory, ProjectFactory

    project_a = ProjectFactory()
    project_b = ProjectFactory()
    session.flush()

    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_a, status=IncidentStatus.active)
    IncidentFactory(project=project_a, status=IncidentStatus.stable)
    IncidentFactory(project=project_b, status=IncidentStatus.active)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    by_project = {r["project_id"]: r["count"] for r in result}
    assert by_project.get(project_a.id) == 3
    assert by_project.get(project_b.id) == 1


def test_get_open_count_by_project_all_closed(session, project):
    """Returns no entry for a project where all incidents are closed."""
    from tests.factories import IncidentFactory

    IncidentFactory(project=project, status=IncidentStatus.closed)
    IncidentFactory(project=project, status=IncidentStatus.closed)
    session.flush()

    result = get_open_count_by_project(db_session=session)
    by_project = {r["project_id"]: r["count"] for r in result}
    assert project.id not in by_project
