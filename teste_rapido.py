import requests
import json

def test_document_creation():
    print("🧪 Testando criação de documento após correção...")
    
    try:
        # Login
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post("http://localhost:8000/api/auth/token/", json=login_data)
        
        if response.status_code != 200:
            print("❌ Erro no login")
            return False
        
        token = response.json()["access"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # Listar empresas
        response = requests.get("http://localhost:8000/api/companies/", headers=headers)
        if response.status_code != 200:
            print("❌ Erro ao listar empresas")
            return False
        
        companies = response.json()
        if not companies:
            print("❌ Nenhuma empresa encontrada")
            return False
        
        company_id = companies[0]["id"]
        print(f"✅ Usando empresa ID: {company_id}")
        
        # Testar criação de documento
        doc_data = {
            "name": "Teste Correção",
            "company": company_id,
            "pdf_url": "https://example.com/test.pdf",
            "signers": [
                {
                    "name": "João Teste",
                    "email": "joao@teste.com"
                }
            ]
        }
        
        print("📤 Enviando dados do documento...")
        print(json.dumps(doc_data, indent=2))
        
        response = requests.post("http://localhost:8000/api/documents/", json=doc_data, headers=headers)
        
        print(f"📥 Status Code: {response.status_code}")
        
        if response.status_code == 201:
            document = response.json()
            print("✅ Documento criado com sucesso!")
            print(f"ID: {document.get('id')}")
            print(f"Nome: {document.get('name')}")
            print(f"Status: {document.get('status')}")
            return True
        else:
            print(f"❌ Erro na criação: {response.status_code}")
            print(f"Resposta: {response.text}")
            return False
            
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == "__main__":
    if test_document_creation():
        print("\n🎉 Correção funcionou!")
    else:
        print("\n❌ Ainda há problemas")


