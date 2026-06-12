from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_incident_count_per_project
from tests.factories import IncidentFactory, ProjectFactory


class TestGetOpenIncidentCountPerProject:
    """Tests for the get_open_incident_count_per_project service function."""

    def test_returns_empty_when_no_incidents(self, session):
        """An empty DB returns an empty list."""
        project = ProjectFactory()
        session.flush()

        results = get_open_incident_count_per_project(db_session=session)
        project_ids = [r[0] for r in results]
        assert project.id not in project_ids

    def test_counts_active_incidents(self, session):
        """Active incidents are counted as open."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.active)
        IncidentFactory(project=project, status=IncidentStatus.active)
        session.flush()

        results = get_open_incident_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}
        assert by_project[project.id] == 2

    def test_counts_stable_incidents(self, session):
        """Stable incidents are counted as open."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.stable)
        session.flush()

        results = get_open_incident_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}
        assert by_project[project.id] == 1

    def test_excludes_closed_incidents(self, session):
        """Closed incidents are not counted."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.closed)
        session.flush()

        results = get_open_incident_count_per_project(db_session=session)
        project_ids = [r[0] for r in results]
        assert project.id not in project_ids

    def test_mixed_statuses(self, session):
        """Only non-closed incidents contribute to the count."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.active)
        IncidentFactory(project=project, status=IncidentStatus.stable)
        IncidentFactory(project=project, status=IncidentStatus.closed)
        session.flush()

        results = get_open_incident_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}
        assert by_project[project.id] == 2

    def test_multiple_projects(self, session):
        """Counts are grouped correctly across multiple projects."""
        project_a = ProjectFactory()
        project_b = ProjectFactory()
        IncidentFactory(project=project_a, status=IncidentStatus.active)
        IncidentFactory(project=project_a, status=IncidentStatus.active)
        IncidentFactory(project=project_a, status=IncidentStatus.active)
        IncidentFactory(project=project_b, status=IncidentStatus.stable)
        session.flush()

        results = get_open_incident_count_per_project(db_session=session)
        by_project = {r[0]: r[2] for r in results}
        assert by_project[project_a.id] == 3
        assert by_project[project_b.id] == 1

    def test_returns_project_name(self, session):
        """The result tuples include the project name."""
        project = ProjectFactory(name="test-metrics-project")
        IncidentFactory(project=project, status=IncidentStatus.active)
        session.flush()

        results = get_open_incident_count_per_project(db_session=session)
        by_project = {r[0]: (r[1], r[2]) for r in results}
        name, count = by_project[project.id]
        assert name == "test-metrics-project"
        assert count == 1
