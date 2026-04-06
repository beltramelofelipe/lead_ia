import json

from src.agent.tools.web_search import search_company
from src.agent.tools.company_lookup import lookup_crm_history
from src.agent.tools.crm_webhook import send_webhook


class TestAgentTools:
    def test_search_company_returns_json(self):
        result = search_company.invoke("TestCorp")
        data = json.loads(result)
        assert "name" in data
        assert data["name"] == "TestCorp"
        assert "industry" in data
        assert "size" in data

    def test_lookup_crm_history_returns_json(self):
        result = lookup_crm_history.invoke("test@test.com")
        data = json.loads(result)
        assert "exists" in data
        assert "previous_interactions" in data

    def test_send_webhook_returns_confirmation(self):
        result = send_webhook.invoke({"channel": "test-channel", "message": "Test message"})
        assert "Notification sent" in result
        assert "test-channel" in result
