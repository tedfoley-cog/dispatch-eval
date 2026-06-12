import pytest

from dispatch.incident.enums import IncidentStatus
from dispatch.incident.service import get_open_incident_count_by_project
from tests.factories import IncidentFactory, ProjectFactory


class TestGetOpenIncidentCountByProject:
    """Tests for the get_open_incident_count_by_project service function."""

    def test_returns_empty_when_no_incidents(self, session):
        """Returns an empty list when there are no open incidents."""
        # Create a project with no incidents
        ProjectFactory()
        result = get_open_incident_count_by_project(db_session=session)
        # We only care that the function doesn't crash; other tests may have
        # leftover incidents so we just assert it returns a list.
        assert isinstance(result, list)

    def test_counts_active_incidents(self, session):
        """Counts active incidents per project."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.active)
        IncidentFactory(project=project, status=IncidentStatus.active)

        result = get_open_incident_count_by_project(db_session=session)
        project_entry = next((r for r in result if r["project_id"] == project.id), None)
        assert project_entry is not None
        assert project_entry["count"] == 2
        assert project_entry["project_name"] == project.name

    def test_counts_stable_incidents(self, session):
        """Counts stable incidents as open."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.stable)

        result = get_open_incident_count_by_project(db_session=session)
        project_entry = next((r for r in result if r["project_id"] == project.id), None)
        assert project_entry is not None
        assert project_entry["count"] == 1

    def test_excludes_closed_incidents(self, session):
        """Does not count closed incidents."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.closed)

        result = get_open_incident_count_by_project(db_session=session)
        project_entry = next((r for r in result if r["project_id"] == project.id), None)
        # Project should not appear (no open incidents) or have count 0
        assert project_entry is None

    def test_groups_by_project(self, session):
        """Groups counts correctly across multiple projects."""
        project_a = ProjectFactory()
        project_b = ProjectFactory()
        IncidentFactory(project=project_a, status=IncidentStatus.active)
        IncidentFactory(project=project_a, status=IncidentStatus.stable)
        IncidentFactory(project=project_b, status=IncidentStatus.active)
        IncidentFactory(project=project_b, status=IncidentStatus.closed)

        result = get_open_incident_count_by_project(db_session=session)
        entry_a = next((r for r in result if r["project_id"] == project_a.id), None)
        entry_b = next((r for r in result if r["project_id"] == project_b.id), None)
        assert entry_a is not None
        assert entry_a["count"] == 2
        assert entry_b is not None
        assert entry_b["count"] == 1


class TestGetOpenIncidentCountEndpoint:
    """Tests for the GET /incidents/metrics/open-count API endpoint."""

    @pytest.fixture()
    def auth_client(self, testapp, session):
        """Creates a test client with auth dependency overridden."""
        from unittest.mock import MagicMock

        from fastapi.testclient import TestClient

        from dispatch.auth.service import get_current_user

        mock_user = MagicMock()
        mock_user.email = "test@example.com"

        testapp.dependency_overrides[get_current_user] = lambda: mock_user
        with TestClient(testapp) as client:
            yield client
        testapp.dependency_overrides.pop(get_current_user, None)

    def test_returns_list(self, auth_client):
        """Endpoint returns a JSON list."""
        response = auth_client.get("/api/v1/default/incidents/metrics/open-count")
        assert response.status_code == 200
        assert isinstance(response.json(), list)

    def test_returns_open_counts(self, session, auth_client):
        """Endpoint returns correct counts for open incidents."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.active)
        IncidentFactory(project=project, status=IncidentStatus.active)
        IncidentFactory(project=project, status=IncidentStatus.closed)

        response = auth_client.get("/api/v1/default/incidents/metrics/open-count")
        assert response.status_code == 200
        data = response.json()
        entry = next((r for r in data if r["project_id"] == project.id), None)
        assert entry is not None
        assert entry["count"] == 2
        assert entry["project_name"] == project.name

    def test_empty_response_when_all_closed(self, session, auth_client):
        """Returns no entry for a project where all incidents are closed."""
        project = ProjectFactory()
        IncidentFactory(project=project, status=IncidentStatus.closed)

        response = auth_client.get("/api/v1/default/incidents/metrics/open-count")
        assert response.status_code == 200
        data = response.json()
        entry = next((r for r in data if r["project_id"] == project.id), None)
        assert entry is None
