import pytest
from django.urls import reverse
from rest_framework.test import APIClient
from rest_framework import status
from django.contrib.auth import get_user_model
from signatures.models import Company, Document, Signer

User = get_user_model()

@pytest.fixture
def user():
    return User.objects.create_user(username='testuser', password='testpass123')

@pytest.fixture
def company():
    # O modelo usa camelCase (apiToken)
    return Company.objects.create(name="Test Company", apiToken="test-token")

@pytest.fixture
def client():
    return APIClient()

@pytest.mark.django_db
def test_create_document_calls_zapsign(monkeypatch, client, user, company):
    # Autenticar usuário
    client.force_authenticate(user=user)

    called = {}
    def fake_create_document(self, name, pdf_url=None, signers=None):
        called["ok"] = True
        called["name"] = name
        called["pdf_url"] = pdf_url
        called["signers"] = signers
        return {"open_id": "abc123", "token": "t-123", "status": "created", "id": "doc-123"}

    from signatures.services.zapsign_client import ZapSignClient
    monkeypatch.setattr(ZapSignClient, "create_document", fake_create_document)

    data = {
        "name": "Test Document",
        "company": company.id,
        "pdf_url": "https://example.com/test.pdf",
        "signers": [
            {"name": "John Doe", "email": "john@example.com"},
            {"name": "Jane Smith", "email": "jane@example.com"}
        ]
    }

    resp = client.post("/api/documents/", data, format="json")
    assert resp.status_code == status.HTTP_201_CREATED
    
    doc = Document.objects.get(id=resp.data["id"])
    # Campo no modelo é openID
    assert str(doc.openID) == "abc123"
    assert doc.token == "t-123"
    assert doc.status == "created"
    assert called.get("ok")
    assert called.get("name") == "Test Document"
    assert called.get("pdf_url") == "https://example.com/test.pdf"
    assert len(called.get("signers", [])) == 2

@pytest.mark.django_db
def test_document_list_requires_auth(client):
    resp = client.get("/api/documents/")
    assert resp.status_code == status.HTTP_401_UNAUTHORIZED

@pytest.mark.django_db
def test_document_list_with_auth(client, user):
    client.force_authenticate(user=user)
    resp = client.get("/api/documents/")
    assert resp.status_code == status.HTTP_200_OK

@pytest.mark.django_db
def test_company_crud(client, user):
    client.force_authenticate(user=user)
    
    # Create
    data = {"name": "New Company", "api_token": "new-token"}
    resp = client.post("/api/companies/", data, format="json")
    assert resp.status_code == status.HTTP_201_CREATED
    
    company_id = resp.data["id"]
    
    # Read
    resp = client.get(f"/api/companies/{company_id}/")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["name"] == "New Company"
    
    # Update
    data = {"name": "Updated Company"}
    resp = client.put(f"/api/companies/{company_id}/", data, format="json")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["name"] == "Updated Company"
    
    # Delete
    resp = client.delete(f"/api/companies/{company_id}/")
    assert resp.status_code == status.HTTP_204_NO_CONTENT

@pytest.mark.django_db
def test_ai_analysis_endpoint(client, user, company):
    client.force_authenticate(user=user)
    
    # Criar documento
    document = Document.objects.create(
        name="Test Document",
        company=company,
        pdf_url="https://example.com/test.pdf"
    )
    
    # Mock da análise de IA
    def fake_analysis(self, document):
        return {
            "summary": "Test summary",
            "missing_topics": ["Topic 1", "Topic 2"],
            "insights": ["Insight 1", "Insight 2"]
        }
    
    from signatures.services.ai_service import Analyser
    import signatures.tests.test_api
    monkeypatch = pytest.MonkeyPatch()
    monkeypatch.setattr(Analyser, "run", fake_analysis)
    
    # Testar endpoint de análise
    resp = client.post(f"/api/documents/{document.id}/reanalisar/")
    assert resp.status_code == status.HTTP_200_OK
    assert "summary" in resp.data
    
    # Testar endpoint de obter análise
    resp = client.get(f"/api/documents/{document.id}/analysis/")
    assert resp.status_code == status.HTTP_200_OK

@pytest.mark.django_db
def test_signer_crud(client, user, company):
    client.force_authenticate(user=user)
    
    # Criar documento primeiro
    document = Document.objects.create(
        name="Test Document",
        company=company
    )
    
    # Create signer
    data = {
        "name": "Test Signer",
        "email": "test@example.com",
        "document": document.id
    }
    resp = client.post("/api/signers/", data, format="json")
    assert resp.status_code == status.HTTP_201_CREATED
    
    signer_id = resp.data["id"]
    
    # Read
    resp = client.get(f"/api/signers/{signer_id}/")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["name"] == "Test Signer"
    
    # Update
    data = {"name": "Updated Signer"}
    resp = client.put(f"/api/signers/{signer_id}/", data, format="json")
    assert resp.status_code == status.HTTP_200_OK
    assert resp.data["name"] == "Updated Signer"
    
    # Delete
    resp = client.delete(f"/api/signers/{signer_id}/")
    assert resp.status_code == status.HTTP_204_NO_CONTENT
