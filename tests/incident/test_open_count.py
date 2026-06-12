from dispatch.incident.enums import IncidentStatus


class TestGetOpenCountPerProject:
    """Tests for the get_open_count_per_project service function."""

    def test_returns_empty_when_no_incidents(self, session):
        """Returns an empty list when there are no open incidents."""
        from dispatch.incident.service import get_open_count_per_project

        results = get_open_count_per_project(db_session=session)
        assert isinstance(results, list)

    def test_counts_active_incidents(self, session, incident):
        """Counts active incidents for a project."""
        from dispatch.incident.service import get_open_count_per_project

        incident.status = IncidentStatus.active
        session.flush()

        results = get_open_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}
        assert by_project.get(incident.project_id, 0) >= 1

    def test_counts_stable_incidents(self, session, incident):
        """Counts stable incidents as open."""
        from dispatch.incident.service import get_open_count_per_project

        incident.status = IncidentStatus.stable
        session.flush()

        results = get_open_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}
        assert by_project.get(incident.project_id, 0) >= 1

    def test_excludes_closed_incidents(self, session):
        """Closed incidents are not counted."""
        from dispatch.incident.service import get_open_count_per_project
        from tests.factories import IncidentFactory, ProjectFactory

        project = ProjectFactory()
        session.flush()

        IncidentFactory(status=IncidentStatus.closed, project=project)
        session.flush()

        results = get_open_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}
        assert by_project.get(project.id, 0) == 0

    def test_groups_by_project(self, session):
        """Returns counts grouped by project."""
        from dispatch.incident.service import get_open_count_per_project
        from tests.factories import IncidentFactory, ProjectFactory

        project_a = ProjectFactory()
        project_b = ProjectFactory()
        session.flush()

        for _ in range(3):
            IncidentFactory(status=IncidentStatus.active, project=project_a)
        for _ in range(2):
            IncidentFactory(status=IncidentStatus.stable, project=project_b)
        session.flush()

        results = get_open_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}

        assert by_project[project_a.id] == 3
        assert by_project[project_b.id] == 2

    def test_returns_project_name(self, session):
        """Includes the project name in results."""
        from dispatch.incident.service import get_open_count_per_project
        from tests.factories import IncidentFactory, ProjectFactory

        project = ProjectFactory()
        session.flush()

        IncidentFactory(status=IncidentStatus.active, project=project)
        session.flush()

        results = get_open_count_per_project(db_session=session)
        by_project = {r[0]: (r[1], r[2]) for r in results}

        assert by_project[project.id][0] == project.name
        assert by_project[project.id][1] == 1
