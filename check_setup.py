#!/usr/bin/env python3
"""
Script para verificar se o setup está correto
"""

import requests
import json

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

def check_setup():
    print("🔍 Verificando setup do sistema...")
    
    # 1. Verificar se backend está rodando
    print("\n1. Verificando se backend está rodando...")
    try:
        response = requests.get(f"{BASE_URL}/admin/", timeout=5)
        if response.status_code in [200, 302, 404]:  # 404 é OK para admin sem login
            print("✅ Backend está rodando")
        else:
            print(f"❌ Backend retornou status {response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Backend não está acessível: {e}")
        return False
    
    # 2. Verificar se podemos fazer login
    print("\n2. Testando login...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{API_URL}/auth/token/", json=login_data)
        if login_response.status_code == 200:
            token_data = login_response.json()
            access_token = token_data.get("access")
            print("✅ Login realizado com sucesso")
        else:
            print(f"❌ Erro no login: {login_response.status_code}")
            print("💡 Dica: Crie um usuário via admin Django ou use o endpoint de registro")
            return False
    except Exception as e:
        print(f"❌ Erro de conexão no login: {e}")
        return False
    
    # 3. Verificar empresas
    print("\n3. Verificando empresas...")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        companies_response = requests.get(f"{API_URL}/companies/", headers=headers)
        if companies_response.status_code == 200:
            companies = companies_response.json()
            companies_list = companies.get('results', companies)
            print(f"✅ Empresas encontradas: {len(companies_list)}")
            
            if not companies_list:
                print("❌ Nenhuma empresa encontrada!")
                print("💡 Solução: Execute 'python manage.py setup_company' no backend")
                return False
            else:
                for company in companies_list:
                    print(f"   - {company['name']} (ID: {company['id']})")
                    if company.get('api_token'):
                        print(f"     Token: {company['api_token'][:20]}...")
                    else:
                        print("     ⚠️ Sem token da ZapSign")
        else:
            print(f"❌ Erro ao listar empresas: {companies_response.status_code}")
            return False
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")
        return False
    
    # 4. Testar criação de documento
    print("\n4. Testando criação de documento...")
    if companies_list:
        company_id = companies_list[0]['id']
        document_data = {
            "name": "Documento Teste Setup",
            "company": company_id,
            "pdf_url": "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
            "signers": [
                {
                    "name": "Teste Setup",
                    "email": "teste@setup.com"
                }
            ]
        }
        
        try:
            doc_response = requests.post(f"{API_URL}/documents/", json=document_data, headers=headers)
            if doc_response.status_code == 201:
                document = doc_response.json()
                print("✅ Documento criado com sucesso!")
                print(f"   ID: {document.get('id')}")
                print(f"   Status: {document.get('status')}")
                print(f"   Open ID: {document.get('open_id', 'N/A')}")
            else:
                print(f"❌ Erro ao criar documento: {doc_response.status_code}")
                print(f"Resposta: {doc_response.text}")
                return False
        except Exception as e:
            print(f"❌ Erro de conexão: {e}")
            return False
    
    print("\n✅ Setup verificado com sucesso!")
    return True

if __name__ == "__main__":
    success = check_setup()
    if not success:
        print("\n❌ Setup não está correto. Verifique os problemas acima.")
        exit(1)
    else:
        print("\n🎉 Sistema está funcionando corretamente!")


