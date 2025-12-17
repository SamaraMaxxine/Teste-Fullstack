import requests
import json

def test_api():
    print("🧪 Testando API...")
    
    try:
        # Testar se backend está rodando
        response = requests.get("http://localhost:8000/admin/", timeout=5)
        print("✅ Backend está rodando")
    except:
        print("❌ Backend não está rodando")
        return
    
    try:
        # Testar login
        login_data = {"username": "Admin", "password": "tH3neWl0g"}
        response = requests.post("http://localhost:8000/api/auth/token/", json=login_data)
        
        if response.status_code == 200:
            token = response.json()["access"]
            print("✅ Login funcionando")
            
            headers = {"Authorization": f"Bearer {token}"}
            
            # Testar empresas
            response = requests.get("http://localhost:8000/api/companies/", headers=headers)
            if response.status_code == 200:
                companies = response.json()
                print(f"✅ Empresas: {len(companies)} encontradas")
                
                if companies:
                    company_id = companies[0]["id"]
                    
                    # Testar documentos
                    response = requests.get("http://localhost:8000/api/documents/", headers=headers)
                    if response.status_code == 200:
                        docs = response.json()
                        print(f"✅ Documentos: {len(docs)} encontrados")
                        
                        # Testar criação
                        doc_data = {
                            "name": "Teste",
                            "company": company_id,
                            "pdf_url": "https://example.com/test.pdf",
                            "signers": [{"name": "Teste", "email": "teste@teste.com"}]
                        }
                        
                        response = requests.post("http://localhost:8000/api/documents/", json=doc_data, headers=headers)
                        if response.status_code == 201:
                            print("✅ Criação de documento funcionando")
                        else:
                            print(f"❌ Erro na criação: {response.status_code}")
                            print(response.text)
                    else:
                        print(f"❌ Erro na listagem: {response.status_code}")
                        print(response.text)
                else:
                    print("❌ Nenhuma empresa encontrada")
            else:
                print(f"❌ Erro nas empresas: {response.status_code}")
                print(response.text)
        else:
            print(f"❌ Erro no login: {response.status_code}")
            print(response.text)
    except Exception as e:
        print(f"❌ Erro: {e}")

if __name__ == "__main__":
    test_api()


