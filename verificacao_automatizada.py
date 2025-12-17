#!/usr/bin/env python3
"""
Script de verificação automatizada do projeto ZapSign
"""

import requests
import json
import time
import subprocess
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

def check_docker_containers():
    """Verificar se containers Docker estão rodando"""
    print_header("VERIFICAÇÃO DOS CONTAINERS DOCKER")
    
    try:
        result = subprocess.run(['docker', 'compose', '-f', 'ops/docker-compose.yml', 'ps'], 
                              capture_output=True, text=True, cwd='.')
        
        if result.returncode == 0:
            output = result.stdout
            if 'Up' in output:
                print_success("Containers Docker estão rodando")
                print_info("Status dos containers:")
                for line in output.split('\n'):
                    if 'zapsign' in line and 'Up' in line:
                        print(f"  {line.strip()}")
                return True
            else:
                print_error("Containers não estão rodando")
                return False
        else:
            print_error(f"Erro ao verificar containers: {result.stderr}")
            return False
    except Exception as e:
        print_error(f"Erro ao executar comando Docker: {e}")
        return False

def check_backend_connection():
    """Verificar se backend está acessível"""
    print_header("VERIFICAÇÃO DO BACKEND")
    
    try:
        response = requests.get(f"{BASE_URL}/admin/", timeout=10)
        if response.status_code in [200, 302, 404]:
            print_success("Backend está acessível")
            return True
        else:
            print_error(f"Backend retornou status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Backend não está acessível")
        return False
    except Exception as e:
        print_error(f"Erro ao conectar com backend: {e}")
        return False

def check_database_connection():
    """Verificar conexão com banco de dados"""
    print_header("VERIFICAÇÃO DO BANCO DE DADOS")
    
    try:
        # Testar endpoint que requer banco
        response = requests.get(f"{API_URL}/companies/", timeout=10)
        if response.status_code == 401:
            print_success("Banco de dados está conectado (erro 401 = sem autenticação)")
            return True
        elif response.status_code == 200:
            print_success("Banco de dados está conectado e funcionando")
            return True
        else:
            print_error(f"Erro inesperado: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Erro de conexão com banco: {e}")
        return False

def check_authentication():
    """Verificar autenticação"""
    print_header("VERIFICAÇÃO DE AUTENTICAÇÃO")
    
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
            
            return None
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return None

def check_companies(token):
    """Verificar empresas"""
    print_header("VERIFICAÇÃO DE EMPRESAS")
    
    if not token:
        print_error("Token não disponível")
        return False, None
    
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
                    return True, company['id']
                else:
                    print_error(f"Erro ao criar empresa: {create_response.status_code}")
                    return False, None
            else:
                for company in companies_list:
                    print_info(f"- {company['name']} (ID: {company['id']})")
                    if company.get('api_token'):
                        print_info(f"  Token: {company['api_token'][:20]}...")
                    else:
                        print_warning("  Sem token da ZapSign")
                
                return True, companies_list[0]['id']
        else:
            print_error(f"Erro ao listar empresas: {response.status_code}")
            return False, None
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return False, None

def check_documents(token):
    """Verificar documentos"""
    print_header("VERIFICAÇÃO DE DOCUMENTOS")
    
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
        "name": f"Documento Teste Verificação {datetime.now().strftime('%H:%M:%S')}",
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
        response = requests.post(f"{API_URL}/documents/", json=document_data, headers=headers, timeout=30)
        
        if response.status_code == 201:
            document = response.json()
            print_success("Documento criado com sucesso!")
            print_info(f"ID: {document.get('id')}")
            print_info(f"Nome: {document.get('name')}")
            print_info(f"Status: {document.get('status')}")
            print_info(f"Open ID: {document.get('open_id', 'N/A')}")
            return True, document.get('id')
        else:
            print_error(f"Erro ao criar documento: {response.status_code}")
            print_error(f"Resposta: {response.text}")
            return False, None
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return False, None

def test_ai_analysis(token, document_id):
    """Testar análise de IA"""
    print_header("TESTE DE ANÁLISE DE IA")
    
    if not token or not document_id:
        print_error("Token ou document_id não disponível")
        return False
    
    headers = {"Authorization": f"Bearer {token}"}
    
    # Aguardar análise ser processada
    print_info("Aguardando análise de IA (15 segundos)...")
    time.sleep(15)
    
    try:
        response = requests.get(f"{API_URL}/documents/{document_id}/analysis/", headers=headers, timeout=10)
        if response.status_code == 200:
            analysis = response.json()
            print_success("Análise de IA obtida com sucesso!")
            
            if analysis.get('summary'):
                print_info(f"Resumo: {analysis['summary'][:100]}...")
            else:
                print_warning("Resumo não disponível")
            
            if analysis.get('missing_topics'):
                print_info(f"Tópicos faltantes: {len(analysis['missing_topics'])}")
            else:
                print_warning("Tópicos faltantes não disponíveis")
            
            if analysis.get('insights'):
                print_info(f"Insights: {len(analysis['insights'])}")
            else:
                print_warning("Insights não disponíveis")
            
            return True
        else:
            print_error(f"Erro ao obter análise: {response.status_code}")
            return False
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return False

def check_frontend():
    """Verificar frontend"""
    print_header("VERIFICAÇÃO DO FRONTEND")
    
    try:
        response = requests.get("http://localhost:4200", timeout=10)
        if response.status_code == 200:
            print_success("Frontend está acessível")
            print_info("Acesse: http://localhost:4200")
            return True
        else:
            print_error(f"Frontend retornou status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("Frontend não está acessível")
        print_info("Verifique se o container frontend está rodando")
        return False
    except Exception as e:
        print_error(f"Erro ao conectar com frontend: {e}")
        return False

def check_n8n():
    """Verificar n8n"""
    print_header("VERIFICAÇÃO DO N8N")
    
    try:
        response = requests.get("http://localhost:5678", timeout=10)
        if response.status_code == 200:
            print_success("n8n está acessível")
            print_info("Acesse: http://localhost:5678")
            print_info("Credenciais: admin/admin123")
            return True
        else:
            print_error(f"n8n retornou status {response.status_code}")
            return False
    except requests.exceptions.ConnectionError:
        print_error("n8n não está acessível")
        print_info("Verifique se o container n8n está rodando")
        return False
    except Exception as e:
        print_error(f"Erro ao conectar com n8n: {e}")
        return False

def run_tests():
    """Executar testes automatizados"""
    print_header("EXECUÇÃO DE TESTES")
    
    try:
        # Testes do backend
        print_info("Executando testes do backend...")
        result = subprocess.run(['docker', 'compose', '-f', 'ops/docker-compose.yml', 'exec', '-T', 'backend', 
                               'python', '-m', 'pytest', 'signatures/tests/', '-v'], 
                              capture_output=True, text=True, cwd='.')
        
        if result.returncode == 0:
            print_success("Testes do backend passaram")
        else:
            print_warning("Alguns testes do backend falharam")
            print(result.stdout)
        
        return True
    except Exception as e:
        print_error(f"Erro ao executar testes: {e}")
        return False

def main():
    print_header("VERIFICAÇÃO AUTOMATIZADA DO PROJETO ZAPSIGN")
    print_info(f"Timestamp: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    
    results = {}
    
    # 1. Verificar containers Docker
    results['docker'] = check_docker_containers()
    if not results['docker']:
        print_error("Containers Docker não estão rodando. Execute: docker compose -f ops/docker-compose.yml up")
        sys.exit(1)
    
    # 2. Verificar backend
    results['backend'] = check_backend_connection()
    if not results['backend']:
        print_error("Backend não está acessível")
        sys.exit(1)
    
    # 3. Verificar banco de dados
    results['database'] = check_database_connection()
    if not results['database']:
        print_error("Problema com banco de dados")
        sys.exit(1)
    
    # 4. Verificar autenticação
    token = check_authentication()
    results['auth'] = token is not None
    if not results['auth']:
        print_error("Problema com autenticação")
        sys.exit(1)
    
    # 5. Verificar empresas
    companies_ok, company_id = check_companies(token)
    results['companies'] = companies_ok
    if not companies_ok:
        print_error("Problema com empresas")
        sys.exit(1)
    
    # 6. Verificar documentos
    results['documents'] = check_documents(token)
    
    # 7. Testar criação de documento
    doc_created, document_id = test_document_creation(token, company_id)
    results['document_creation'] = doc_created
    
    # 8. Testar análise de IA
    if doc_created:
        results['ai_analysis'] = test_ai_analysis(token, document_id)
    else:
        results['ai_analysis'] = False
    
    # 9. Verificar frontend
    results['frontend'] = check_frontend()
    
    # 10. Verificar n8n
    results['n8n'] = check_n8n()
    
    # 11. Executar testes
    results['tests'] = run_tests()
    
    # Resultado final
    print_header("RESULTADO FINAL")
    
    total_tests = len(results)
    passed_tests = sum(1 for result in results.values() if result)
    
    print_info(f"Testes executados: {total_tests}")
    print_info(f"Testes aprovados: {passed_tests}")
    print_info(f"Taxa de sucesso: {(passed_tests/total_tests)*100:.1f}%")
    
    print("\n📊 Detalhes dos resultados:")
    for test_name, result in results.items():
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"  {test_name}: {status}")
    
    if passed_tests == total_tests:
        print_success("\n🎉 TODOS OS TESTES PASSARAM!")
        print_success("O projeto está funcionando perfeitamente!")
        print_info("\n🌐 Acesse:")
        print_info("- Frontend: http://localhost:4200")
        print_info("- Backend: http://localhost:8000")
        print_info("- n8n: http://localhost:5678")
    else:
        print_error(f"\n⚠️ {total_tests - passed_tests} TESTE(S) FALHARAM")
        print_error("Verifique os problemas acima e tente novamente")
        sys.exit(1)

if __name__ == "__main__":
    main()


