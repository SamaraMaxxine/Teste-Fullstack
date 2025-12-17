#!/usr/bin/env python3
"""
Script para testar criação de documento via API
"""

import requests
import json

# Configuração
BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

def test_document_creation():
    print("🧪 Testando criação de documento via API...")
    
    # 1. Primeiro, vamos fazer login para obter o token
    print("\n1. Fazendo login...")
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        login_response = requests.post(f"{API_URL}/auth/token/", json=login_data)
        if login_response.status_code == 200:
            token_data = login_response.json()
            access_token = token_data.get("access")
            print(f"✅ Login realizado com sucesso")
        else:
            print(f"❌ Erro no login: {login_response.status_code}")
            print(f"Resposta: {login_response.text}")
            return
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")
        return
    
    # 2. Verificar se existe uma empresa
    print("\n2. Verificando empresas disponíveis...")
    headers = {"Authorization": f"Bearer {access_token}"}
    
    try:
        companies_response = requests.get(f"{API_URL}/companies/", headers=headers)
        if companies_response.status_code == 200:
            companies = companies_response.json()
            print(f"✅ Empresas encontradas: {len(companies.get('results', companies))}")
            
            if not companies.get('results', companies):
                print("❌ Nenhuma empresa encontrada. Criando empresa padrão...")
                # Criar empresa padrão
                company_data = {
                    "name": "Empresa Teste",
                    "api_token": "82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9"
                }
                company_response = requests.post(f"{API_URL}/companies/", json=company_data, headers=headers)
                if company_response.status_code == 201:
                    company = company_response.json()
                    company_id = company['id']
                    print(f"✅ Empresa criada com ID: {company_id}")
                else:
                    print(f"❌ Erro ao criar empresa: {company_response.status_code}")
                    print(f"Resposta: {company_response.text}")
                    return
            else:
                company_id = companies.get('results', companies)[0]['id']
                print(f"✅ Usando empresa ID: {company_id}")
        else:
            print(f"❌ Erro ao listar empresas: {companies_response.status_code}")
            print(f"Resposta: {companies_response.text}")
            return
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")
        return
    
    # 3. Testar criação de documento
    print("\n3. Testando criação de documento...")
    document_data = {
        "name": "Documento Teste",
        "company": company_id,
        "pdf_url": "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
        "signers": [
            {
                "name": "João Silva",
                "email": "joao@teste.com"
            },
            {
                "name": "Maria Santos", 
                "email": "maria@teste.com"
            }
        ]
    }
    
    try:
        print(f"📤 Enviando dados: {json.dumps(document_data, indent=2)}")
        doc_response = requests.post(f"{API_URL}/documents/", json=document_data, headers=headers)
        
        print(f"📥 Status Code: {doc_response.status_code}")
        print(f"📥 Headers: {dict(doc_response.headers)}")
        
        if doc_response.status_code == 201:
            document = doc_response.json()
            print(f"✅ Documento criado com sucesso!")
            print(f"ID: {document.get('id')}")
            print(f"Nome: {document.get('name')}")
            print(f"Status: {document.get('status')}")
            print(f"Open ID: {document.get('open_id')}")
        else:
            print(f"❌ Erro ao criar documento: {doc_response.status_code}")
            print(f"Resposta: {doc_response.text}")
            
            # Tentar parsear erro detalhado
            try:
                error_data = doc_response.json()
                print(f"Erro detalhado: {json.dumps(error_data, indent=2)}")
            except:
                pass
                
    except Exception as e:
        print(f"❌ Erro de conexão: {e}")

if __name__ == "__main__":
    test_document_creation()


