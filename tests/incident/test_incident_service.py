from tests.factories import IncidentFactory, ProjectFactory


def test_get_open_count_per_project__counts_non_closed(session):
    """Counts active and stable incidents, excludes closed ones."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")
    IncidentFactory(project=project, status="Stable")
    IncidentFactory(project=project, status="Closed")

    result = get_open_count_per_project(db_session=session)
    matching = [r for r in result if r["project_id"] == project.id]
    assert len(matching) == 1
    assert matching[0]["count"] == 2
    assert matching[0]["project_name"] == project.name


def test_get_open_count_per_project__multiple_projects(session):
    """Returns separate counts per project."""
    from dispatch.incident.service import get_open_count_per_project

    project_a = ProjectFactory()
    project_b = ProjectFactory()

    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_a, status="Active")
    IncidentFactory(project=project_b, status="Stable")

    result = get_open_count_per_project(db_session=session)
    counts = {r["project_id"]: r["count"] for r in result}
    assert counts[project_a.id] == 2
    assert counts[project_b.id] == 1


def test_get_open_count_per_project__all_closed(session):
    """Projects with only closed incidents are excluded from results."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Closed")
    IncidentFactory(project=project, status="Closed")

    result = get_open_count_per_project(db_session=session)
    matching = [r for r in result if r["project_id"] == project.id]
    assert len(matching) == 0


def test_get_open_count_per_project__returns_list_of_dicts(session):
    """Each result entry has project_id, project_name, and count keys."""
    from dispatch.incident.service import get_open_count_per_project

    project = ProjectFactory()
    IncidentFactory(project=project, status="Active")

    result = get_open_count_per_project(db_session=session)
    matching = [r for r in result if r["project_id"] == project.id]
    assert len(matching) == 1
    entry = matching[0]
    assert set(entry.keys()) == {"project_id", "project_name", "count"}
    assert entry["count"] == 1
