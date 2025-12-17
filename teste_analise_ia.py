#!/usr/bin/env python3
"""
Script para testar se as análises de IA estão sendo únicas para cada documento
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"
API_URL = f"{BASE_URL}/api"

def test_unique_analysis():
    print("🧪 Testando análises únicas de IA...")
    
    try:
        # 1. Fazer login
        login_data = {"username": "admin", "password": "admin123"}
        response = requests.post(f"{API_URL}/auth/token/", json=login_data)
        
        if response.status_code != 200:
            print("❌ Erro no login")
            return False
        
        token = response.json()["access"]
        headers = {"Authorization": f"Bearer {token}"}
        
        # 2. Listar empresas
        response = requests.get(f"{API_URL}/companies/", headers=headers)
        if response.status_code != 200:
            print("❌ Erro ao listar empresas")
            return False
        
        companies = response.json()
        if not companies:
            print("❌ Nenhuma empresa encontrada")
            return False
        
        company_id = companies[0]["id"]
        print(f"✅ Usando empresa ID: {company_id}")
        
        # 3. Criar múltiplos documentos com nomes diferentes
        documents_data = [
            {
                "name": "Contrato de Serviços ABC",
                "company": company_id,
                "pdf_url": "https://example.com/contrato1.pdf",
                "signers": [{"name": "João Silva", "email": "joao@teste.com"}]
            },
            {
                "name": "Termo de Confidencialidade XYZ",
                "company": company_id,
                "pdf_url": "https://example.com/termo1.pdf",
                "signers": [{"name": "Maria Santos", "email": "maria@teste.com"}]
            },
            {
                "name": "Proposta Comercial 123",
                "company": company_id,
                "pdf_url": "https://example.com/proposta1.pdf",
                "signers": [{"name": "Pedro Costa", "email": "pedro@teste.com"}]
            },
            {
                "name": "Manual de Procedimentos DEF",
                "company": company_id,
                "pdf_url": "https://example.com/manual1.pdf",
                "signers": [{"name": "Ana Lima", "email": "ana@teste.com"}]
            },
            {
                "name": "Relatório Técnico 456",
                "company": company_id,
                "pdf_url": "https://example.com/relatorio1.pdf",
                "signers": [{"name": "Carlos Oliveira", "email": "carlos@teste.com"}]
            }
        ]
        
        created_documents = []
        
        print("\n📄 Criando documentos...")
        for i, doc_data in enumerate(documents_data):
            print(f"  {i+1}. Criando: {doc_data['name']}")
            
            response = requests.post(f"{API_URL}/documents/", json=doc_data, headers=headers)
            if response.status_code == 201:
                document = response.json()
                created_documents.append(document)
                print(f"     ✅ Criado - ID: {document['id']}")
            else:
                print(f"     ❌ Erro: {response.status_code}")
                print(f"     Resposta: {response.text}")
                return False
        
        # 4. Aguardar análises serem processadas
        print("\n⏳ Aguardando análises de IA...")
        time.sleep(10)  # Aguardar 10 segundos para processamento
        
        # 5. Verificar análises
        print("\n🔍 Verificando análises...")
        analyses = []
        
        for doc in created_documents:
            response = requests.get(f"{API_URL}/documents/{doc['id']}/analysis/", headers=headers)
            if response.status_code == 200:
                analysis = response.json()
                analyses.append({
                    "document_id": doc["id"],
                    "document_name": doc["name"],
                    "analysis": analysis
                })
                print(f"  ✅ Análise obtida para: {doc['name']}")
            else:
                print(f"  ❌ Erro ao obter análise para {doc['name']}: {response.status_code}")
        
        # 6. Comparar análises
        print("\n📊 Comparando análises...")
        
        if len(analyses) < 2:
            print("❌ Não há análises suficientes para comparar")
            return False
        
        # Verificar se os resumos são diferentes
        summaries = [analysis["analysis"].get("summary", "") for analysis in analyses]
        unique_summaries = set(summaries)
        
        print(f"📈 Total de documentos: {len(analyses)}")
        print(f"📈 Resumos únicos: {len(unique_summaries)}")
        
        if len(unique_summaries) == len(analyses):
            print("✅ SUCESSO! Todas as análises são únicas!")
        else:
            print("❌ PROBLEMA! Algumas análises são idênticas!")
            
            # Mostrar análises duplicadas
            for i, summary in enumerate(summaries):
                count = summaries.count(summary)
                if count > 1:
                    print(f"  🔄 Resumo duplicado ({count}x): {summary[:100]}...")
        
        # 7. Mostrar resumo de cada análise
        print("\n📋 Resumos das análises:")
        for analysis in analyses:
            summary = analysis["analysis"].get("summary", "Sem resumo")
            print(f"  📄 {analysis['document_name']}: {summary[:100]}...")
        
        return len(unique_summaries) == len(analyses)
        
    except Exception as e:
        print(f"❌ Erro: {e}")
        return False

if __name__ == "__main__":
    if test_unique_analysis():
        print("\n🎉 Teste passou! Análises são únicas para cada documento.")
    else:
        print("\n❌ Teste falhou! Análises não são únicas.")


