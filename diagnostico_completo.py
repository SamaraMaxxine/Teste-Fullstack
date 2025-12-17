#!/usr/bin/env python3
"""
Script de diagnóstico completo para problemas com documentos
"""

import requests
import json
import sys
from datetime import datetime

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

def print_header(title):
    print(f"\n{'='*60}")
    print(f"🔍 {title}")
    print(f"{'='*60}")

def print_success(message):
    print(f"✅ {message}")

def print_error(message):
    print(f"❌ {message}")

def print_warning(message):
    print(f"⚠️ {message}")

def print_info(message):
    print(f"ℹ️ {message}")

def test_backend_connection():
    """Testar se o backend está rodando"""
    print_header("TESTE DE CONEXÃO COM BACKEND")
    
    try:
        response = requests.get(f"{BASE_URL}/admin/", timeout=10)
        if response.status_code in [200, 302, 404]:
            print_success("Backend está rodando e acessível")
            return True
        else:
            print_error(f"Backend retornou status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Backend não está acessível - verifique se está rodando")
        print_info("Execute: docker compose -f ops/docker-compose.yml up")
        return False
    except Exception as e:
        print_error(f"Erro inesperado: {e}")
        return False

def test_database_connection():
    """Testar conexão com banco de dados"""
    print_header("TESTE DE CONEXÃO COM BANCO DE DADOS")
    
    try:
        # Tentar acessar um endpoint que requer banco
        response = requests.get(f"{API_URL}/companies/", timeout=10)
        if response.status_code == 401:
            print_success("Banco de dados está conectado (erro 401 = sem autenticação)")
            return True
        elif response.status_code == 200:
            print_success("Banco de dados está conectado e funcionando")
            return True
        else:
            print_error(f"Erro inesperado: {response.status_code}")
            print(f"Resposta: {response.text}")
            return False
    except Exception as e:
        print_error(f"Erro de conexão com banco: {e}")
        return False

def test_authentication():
    """Testar autenticação"""
    print_header("TESTE DE AUTENTICAÇÃO")
    
    # Tentar login
    login_data = {
        "username": "admin",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{API_URL}/auth/token/", json=login_data, timeout=10)
        if response.status_code == 200:
            token_data = response.json()
            access_token = token_data.get("access")
            print_success("Login realizado com sucesso")
            return access_token
        else:
            print_error(f"Erro no login: {response.status_code}")
            print(f"Resposta: {response.text}")
            
            # Tentar criar usuário
            print_info("Tentando criar usuário...")
            register_data = {
                "username": "admin",
                "password": "admin123",
                "email": "admin@teste.com"
            }
            
            register_response = requests.post(f"{API_URL}/auth/register/", json=register_data, timeout=10)
            if register_response.status_code == 201:
                print_success("Usuário criado com sucesso")
                # Tentar login novamente
                login_response = requests.post(f"{API_URL}/auth/token/", json=login_data, timeout=10)
                if login_response.status_code == 200:
                    token_data = login_response.json()
                    return token_data.get("access")
            else:
                print_error(f"Erro ao criar usuário: {register_response.status_code}")
                print(f"Resposta: {register_response.text}")
            
            return None
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return None

def test_companies(token):
    """Testar empresas"""
    print_header("TESTE DE EMPRESAS")
    
    if not token:
        print_error("Token não disponível")
        return False
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_URL}/companies/", headers=headers, timeout=10)
        if response.status_code == 200:
            companies = response.json()
            companies_list = companies.get('results', companies)
            print_success(f"Empresas encontradas: {len(companies_list)}")
            
            if not companies_list:
                print_warning("Nenhuma empresa encontrada - criando empresa padrão...")
                
                company_data = {
                    "name": "Empresa Padrão",
                    "api_token": "82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9"
                }
                
                create_response = requests.post(f"{API_URL}/companies/", json=company_data, headers=headers, timeout=10)
                if create_response.status_code == 201:
                    company = create_response.json()
                    print_success(f"Empresa criada: {company['name']} (ID: {company['id']})")
                    return company['id']
                else:
                    print_error(f"Erro ao criar empresa: {create_response.status_code}")
                    print(f"Resposta: {create_response.text}")
                    return None
            else:
                for company in companies_list:
                    print_info(f"- {company['name']} (ID: {company['id']})")
                    if company.get('api_token'):
                        print_info(f"  Token: {company['api_token'][:20]}...")
                    else:
                        print_warning("  Sem token da ZapSign")
                
                return companies_list[0]['id']
        else:
            print_error(f"Erro ao listar empresas: {response.status_code}")
            print(f"Resposta: {response.text}")
            return None
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return None

def test_documents_list(token):
    """Testar listagem de documentos"""
    print_header("TESTE DE LISTAGEM DE DOCUMENTOS")
    
    if not token:
        print_error("Token não disponível")
        return False
    
    headers = {"Authorization": f"Bearer {token}"}
    
    try:
        response = requests.get(f"{API_URL}/documents/", headers=headers, timeout=10)
        if response.status_code == 200:
            documents = response.json()
            documents_list = documents.get('results', documents)
            print_success(f"Documentos encontrados: {len(documents_list)}")
            
            for doc in documents_list:
                print_info(f"- {doc['name']} (ID: {doc['id']}, Status: {doc.get('status', 'N/A')})")
            
            return True
        else:
            print_error(f"Erro ao listar documentos: {response.status_code}")
            print(f"Resposta: {response.text}")
            return False
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return False

def test_document_creation(token, company_id):
    """Testar criação de documento"""
    print_header("TESTE DE CRIAÇÃO DE DOCUMENTO")
    
    if not token or not company_id:
        print_error("Token ou company_id não disponível")
        return False
    
    headers = {"Authorization": f"Bearer {token}"}
    
    document_data = {
        "name": f"Documento Teste {datetime.now().strftime('%H:%M:%S')}",
        "company": company_id,
        "pdf_url": "https://www.w3.org/WAI/ER/tests/xhtml/testfiles/resources/pdf/dummy.pdf",
        "signers": [
            {
                "name": "João Teste",
                "email": "joao@teste.com"
            }
        ]
    }
    
    try:
        print_info("Enviando dados do documento...")
        print(json.dumps(document_data, indent=2))
        
        response = requests.post(f"{API_URL}/documents/", json=document_data, headers=headers, timeout=30)
        
        print_info(f"Status Code: {response.status_code}")
        print_info(f"Headers: {dict(response.headers)}")
        
        if response.status_code == 201:
            document = response.json()
            print_success("Documento criado com sucesso!")
            print_info(f"ID: {document.get('id')}")
            print_info(f"Nome: {document.get('name')}")
            print_info(f"Status: {document.get('status')}")
            print_info(f"Open ID: {document.get('open_id', 'N/A')}")
            return True
        else:
            print_error(f"Erro ao criar documento: {response.status_code}")
            print_error(f"Resposta: {response.text}")
            
            # Tentar parsear erro detalhado
            try:
                error_data = response.json()
                print_error("Erro detalhado:")
                print(json.dumps(error_data, indent=2))
            except:
                pass
            
            return False
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return False

def main():
    print_header("DIAGNÓSTICO COMPLETO DO SISTEMA")
    print_info(f"Testando em: {BASE_URL}")
    print_info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    # 1. Testar conexão com backend
    if not test_backend_connection():
        print_error("Backend não está acessível. Pare aqui e verifique se está rodando.")
        sys.exit(1)
    
    # 2. Testar conexão com banco
    if not test_database_connection():
        print_error("Problema com banco de dados. Verifique a conexão.")
        sys.exit(1)
    
    # 3. Testar autenticação
    token = test_authentication()
    if not token:
        print_error("Problema com autenticação. Verifique usuários.")
        sys.exit(1)
    
    # 4. Testar empresas
    company_id = test_companies(token)
    if not company_id:
        print_error("Problema com empresas. Verifique se existem empresas.")
        sys.exit(1)
    
    # 5. Testar listagem de documentos
    if not test_documents_list(token):
        print_error("Problema na listagem de documentos.")
        sys.exit(1)
    
    # 6. Testar criação de documento
    if not test_document_creation(token, company_id):
        print_error("Problema na criação de documentos.")
        sys.exit(1)
    
    print_header("DIAGNÓSTICO CONCLUÍDO")
    print_success("Todos os testes passaram! Sistema está funcionando corretamente.")
    print_info("Se ainda há problemas no frontend, verifique:")
    print_info("1. Console do navegador (F12)")
    print_info("2. Network tab para ver requisições")
    print_info("3. Se o token JWT está sendo enviado corretamente")

if __name__ == "__main__":
    main()


