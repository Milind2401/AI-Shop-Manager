import pytest
from fastapi.testclient import TestClient
from app.main import app


@pytest.fixture
def client():
    """FastAPI test client"""
    return TestClient(app)


class TestAPIEndpoints:
    """Tests for API endpoints"""
    
    def test_root_endpoint(self, client):
        """Test root endpoint returns service info"""
        response = client.get("/")
        assert response.status_code == 200
        data = response.json()
        assert "name" in data
        assert "version" in data
        assert "endpoints" in data
    
    def test_health_check(self, client):
        """Test health check endpoint"""
        response = client.get("/api/health")
        assert response.status_code == 200
        data = response.json()
        assert "status" in data
        assert "version" in data
        assert "ollama_connected" in data
        assert "available_intents" in data
    
    def test_list_intents(self, client):
        """Test list intents endpoint"""
        response = client.get("/api/intents")
        assert response.status_code == 200
        data = response.json()
        assert "count" in data
        assert "intents" in data
        assert data["count"] == 2
        assert "record_purchase" in data["intents"]
        assert "complete_sale" in data["intents"]
    
    def test_process_command_empty(self, client):
        """Test process command fails with empty command"""
        response = client.post("/api/process-command", json={"command": ""})
        assert response.status_code == 400
    
    def test_process_command_missing_field(self, client):
        """Test process command fails when required field is missing"""
        response = client.post("/api/process-command", json={})
        assert response.status_code == 422
    
    def test_process_command_structure(self, client):
        """Test process command response structure"""
        response = client.post(
            "/api/process-command",
            json={"command": "test command"}
        )
        assert response.status_code == 200
        data = response.json()
        assert "success" in data
        assert "intent" in data
        assert "confidence" in data
        assert "entities" in data
        assert "error" in data
        assert "validation_errors" in data


class TestProcessCommand:
    """Tests for command processing (requires Ollama running)"""
    
    @pytest.mark.skip(reason="Requires Ollama service running")
    def test_process_record_purchase_command(self, client):
        """Test processing a record purchase command (requires Ollama)"""
        response = client.post(
            "/api/process-command",
            json={"command": "Add 20 units of Maggi at 12 rupees each from ABC Traders"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["intent"] == "record_purchase"
        assert data["confidence"] > 0.6
        assert data["entities"]["product_name"] == "Maggi"
        assert data["entities"]["quantity"] == 20
    
    @pytest.mark.skip(reason="Requires Ollama service running")
    def test_process_complete_sale_command(self, client):
        """Test processing a complete sale command (requires Ollama)"""
        response = client.post(
            "/api/process-command",
            json={"command": "Sell 5 Maggi packets to John Retail Store at 15 rupees each"}
        )
        assert response.status_code == 200
        data = response.json()
        assert data["success"] is True
        assert data["intent"] == "complete_sale"
        assert data["confidence"] > 0.6
