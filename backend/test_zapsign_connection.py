#!/usr/bin/env python
"""
Script para testar a conexão com a API ZapSign
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.conf import settings
from signatures.services.zapsign_client import ZapSignClient
import httpx


def test_connection():
    """Testa a conexão com a API ZapSign"""
    
    print("=" * 70)
    print("TESTE DE CONEXÃO COM API ZAPSIGN")
    print("=" * 70)
    
    # Verificar configuração
    base_url = settings.ZAPSIGN_BASE_URL
    api_token = settings.ZAPSIGN_API_TOKEN
    
    print(f"\n✓ URL Base: {base_url}")
    
    if not api_token:
        print("\n✗ ERRO: Token ZapSign não configurado!")
        print("Configure a variável de ambiente ZAPSIGN_API_TOKEN")
        return False
    
    print(f"✓ Token: {api_token[:20]}...{api_token[-10:]}")
    
    # Testar conexão básica
    print("\n" + "-" * 70)
    print("Testando conexão com a API ZapSign...")
    print("-" * 70)
    
    try:
        # Testar endpoint de listagem de documentos
        headers = {
            "Authorization": f"Bearer {api_token}",
            "Content-Type": "application/json"
        }
        
        url = f"{base_url}/docs/"
        print(f"\nEndpoint: GET {url}")
        
        response = httpx.get(url, headers=headers, timeout=10)
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            print("\n✓ SUCESSO! Conexão com API ZapSign estabelecida.")
            data = response.json()
            
            if isinstance(data, dict):
                results = data.get('results', [])
                count = data.get('count', 0)
                print(f"  - Total de documentos: {count}")
                print(f"  - Documentos na página: {len(results)}")
            elif isinstance(data, list):
                print(f"  - Total de documentos: {len(data)}")
            
            return True
            
        elif response.status_code == 401:
            print("\n✗ ERRO: Token inválido ou expirado")
            print("Verifique seu token em: https://sandbox.app.zapsign.com.br/")
            return False
            
        else:
            print(f"\n✗ ERRO: Resposta inesperada da API")
            print(f"Resposta: {response.text[:200]}")
            return False
            
    except httpx.TimeoutException:
        print("\n✗ ERRO: Timeout ao conectar com a API")
        print("Verifique sua conexão com a internet")
        return False
        
    except httpx.RequestError as e:
        print(f"\n✗ ERRO: Não foi possível conectar à API")
        print(f"Detalhes: {e}")
        return False
        
    except Exception as e:
        print(f"\n✗ ERRO inesperado: {e}")
        return False


def test_create_document():
    """Testa a criação de um documento de exemplo"""
    
    print("\n" + "=" * 70)
    print("TESTE DE CRIAÇÃO DE DOCUMENTO (MOCK)")
    print("=" * 70)
    
    api_token = settings.ZAPSIGN_API_TOKEN
    
    if not api_token:
        print("\n✗ Token não configurado. Pulando teste de criação.")
        return
    
    try:
        client = ZapSignClient(
            base_url=settings.ZAPSIGN_BASE_URL,
            api_token=api_token
        )
        
        print("\n✓ Cliente ZapSign criado com sucesso")
        print(f"  - Base URL: {client.base_url}")
        print(f"  - Token configurado: {client.api_token[:20]}...")
        
        print("\n→ Para criar um documento real, use a API REST:")
        print("  POST /api/documents/")
        print("  {")
        print('    "name": "Meu Documento",')
        print('    "company": 1,')
        print('    "pdf_url": "https://exemplo.com/doc.pdf",')
        print('    "signers": [')
        print('      {"name": "João", "email": "joao@exemplo.com"}')
        print('    ]')
        print("  }")
        
    except Exception as e:
        print(f"\n✗ ERRO ao criar cliente: {e}")


def main():
    """Executa todos os testes"""
    
    success = test_connection()
    test_create_document()
    
    print("\n" + "=" * 70)
    if success:
        print("✓ TESTES CONCLUÍDOS COM SUCESSO!")
    else:
        print("✗ TESTES FALHARAM - Verifique a configuração")
    print("=" * 70 + "\n")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


