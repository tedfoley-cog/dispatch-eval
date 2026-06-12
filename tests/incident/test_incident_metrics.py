from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_count_by_project

from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_by_project_no_incidents(session):
    """Returns an empty list when no open incidents exist for fresh projects."""
    results = get_open_count_by_project(db_session=session)
    assert isinstance(results, list)


def test_get_open_count_by_project_counts_correctly(session):
    """Counts only non-closed incidents, grouped by project."""
    project_a = ProjectFactory(name="metrics_proj_a")
    project_b = ProjectFactory(name="metrics_proj_b")

    # project_a: 2 active, 1 stable, 1 closed  -> open count = 3
    for s in [IncidentStatus.active, IncidentStatus.active, IncidentStatus.stable]:
        IncidentFactory(status=s, project=project_a)
    IncidentFactory(status=IncidentStatus.closed, project=project_a)

    # project_b: 1 active -> open count = 1
    IncidentFactory(status=IncidentStatus.active, project=project_b)

    results = get_open_count_by_project(db_session=session)
    by_name = {name: count for _, name, count in results}

    assert by_name["metrics_proj_a"] == 3
    assert by_name["metrics_proj_b"] == 1


def test_get_open_count_by_project_excludes_all_closed(session):
    """Projects with only closed incidents are not included."""
    project = ProjectFactory(name="metrics_proj_closed_only")
    IncidentFactory(status=IncidentStatus.closed, project=project)

    results = get_open_count_by_project(db_session=session)
    project_names = {name for _, name, _ in results}
    assert "metrics_proj_closed_only" not in project_names


def test_get_open_count_by_project_stable_counted_as_open(session):
    """Stable incidents are counted as open (non-closed)."""
    project = ProjectFactory(name="metrics_proj_stable")
    IncidentFactory(status=IncidentStatus.stable, project=project)

    results = get_open_count_by_project(db_session=session)
    by_name = {name: count for _, name, count in results}
    assert by_name["metrics_proj_stable"] == 1


def test_get_open_count_by_project_result_shape(session):
    """Each result tuple contains (project_id, project_name, count)."""
    project = ProjectFactory(name="metrics_proj_shape")
    IncidentFactory(status=IncidentStatus.active, project=project)

    results = get_open_count_by_project(db_session=session)
    entry = next((r for r in results if r[1] == "metrics_proj_shape"), None)
    assert entry is not None
    project_id, project_name, count = entry
    assert project_id == project.id
    assert project_name == "metrics_proj_shape"
    assert count == 1
