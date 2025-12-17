#!/usr/bin/env python
"""
Script para testar a conexão com PostgreSQL
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.db import connection
from django.conf import settings
from signatures.models import Company, Document, Signer


def test_connection():
    """Testa a conexão básica com PostgreSQL"""
    print("=" * 70)
    print("TESTE DE CONEXÃO POSTGRESQL")
    print("=" * 70)

    # Mostrar configuração
    db_config = settings.DATABASES['default']
    print(f"\n📋 Configuração:")
    print(f"  ✓ Host: {db_config['HOST']}")
    print(f"  ✓ Port: {db_config['PORT']}")
    print(f"  ✓ Database: {db_config['NAME']}")
    print(f"  ✓ User: {db_config['USER']}")
    
    # Testar conexão
    print(f"\n🔌 Testando conexão...")
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]
            print(f"\n  ✓ CONEXÃO ESTABELECIDA!")
            
            # Extrair versão curta
            version_short = version.split(',')[0]
            print(f"  ✓ {version_short}")
            
        return True
        
    except Exception as e:
        print(f"\n  ✗ ERRO: Não foi possível conectar ao PostgreSQL")
        print(f"  ✗ Detalhes: {e}")
        return False


def test_tables():
    """Lista as tabelas no banco de dados"""
    print(f"\n📊 Verificando tabelas...")
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema='public' 
                AND table_type='BASE TABLE'
                ORDER BY table_name
            """)
            tables = cursor.fetchall()
            
            if tables:
                print(f"  ✓ Total de tabelas: {len(tables)}")
                print(f"\n  Tabelas encontradas:")
                for table in tables:
                    print(f"    - {table[0]}")
            else:
                print(f"  ⚠ Nenhuma tabela encontrada")
                print(f"  → Execute: python manage.py migrate")
                
        return True
        
    except Exception as e:
        print(f"  ✗ ERRO ao listar tabelas: {e}")
        return False


def test_models():
    """Testa os modelos Django"""
    print(f"\n🗃️ Testando modelos Django...")
    
    try:
        # Testar Company
        company_count = Company.objects.count()
        print(f"  ✓ Companies: {company_count}")
        
        if company_count > 0:
            company = Company.objects.first()
            print(f"    → Primeira empresa: {company.name}")
            if company.api_token:
                print(f"    → Token ZapSign: {company.api_token[:20]}...")
        
        # Testar Document
        document_count = Document.objects.count()
        print(f"  ✓ Documents: {document_count}")
        
        if document_count > 0:
            document = Document.objects.first()
            print(f"    → Primeiro documento: {document.name}")
            print(f"    → Status: {document.status}")
        
        # Testar Signer
        signer_count = Signer.objects.count()
        print(f"  ✓ Signers: {signer_count}")
        
        return True
        
    except Exception as e:
        print(f"  ✗ ERRO ao acessar modelos: {e}")
        print(f"  → Verifique se as migrações foram executadas")
        return False


def test_write():
    """Testa escrita no banco de dados"""
    print(f"\n✍️ Testando escrita no banco...")
    
    try:
        # Criar empresa de teste
        test_company, created = Company.objects.get_or_create(
            name="Empresa de Teste - Conexão",
            defaults={'api_token': 'test-token-12345'}
        )
        
        if created:
            print(f"  ✓ Empresa de teste criada: {test_company.name}")
            # Deletar após criar
            test_company.delete()
            print(f"  ✓ Empresa de teste removida com sucesso")
        else:
            print(f"  ✓ Empresa de teste já existe")
            # Atualizar e deletar
            test_company.delete()
            print(f"  ✓ Empresa de teste removida com sucesso")
        
        return True
        
    except Exception as e:
        print(f"  ✗ ERRO ao testar escrita: {e}")
        return False


def show_database_info():
    """Mostra informações gerais do banco"""
    print(f"\n📈 Informações do Banco de Dados:")
    
    try:
        with connection.cursor() as cursor:
            # Tamanho do banco
            cursor.execute("""
                SELECT pg_size_pretty(pg_database_size(%s)) as size
            """, [settings.DATABASES['default']['NAME']])
            size = cursor.fetchone()[0]
            print(f"  ✓ Tamanho do banco: {size}")
            
            # Número de conexões
            cursor.execute("""
                SELECT count(*) 
                FROM pg_stat_activity 
                WHERE datname = %s
            """, [settings.DATABASES['default']['NAME']])
            connections = cursor.fetchone()[0]
            print(f"  ✓ Conexões ativas: {connections}")
            
            # Encoding
            cursor.execute("SHOW server_encoding")
            encoding = cursor.fetchone()[0]
            print(f"  ✓ Encoding: {encoding}")
            
    except Exception as e:
        print(f"  ⚠ Não foi possível obter informações: {e}")


def main():
    """Executa todos os testes"""
    
    success = True
    
    # Teste 1: Conexão
    if not test_connection():
        success = False
        print("\n" + "=" * 70)
        print("✗ FALHA: Não foi possível conectar ao PostgreSQL")
        print("=" * 70)
        return False
    
    # Teste 2: Tabelas
    if not test_tables():
        success = False
    
    # Teste 3: Modelos
    if not test_models():
        success = False
    
    # Teste 4: Escrita
    if not test_write():
        success = False
    
    # Informações adicionais
    show_database_info()
    
    # Resultado final
    print("\n" + "=" * 70)
    if success:
        print("✅ SUCESSO! PostgreSQL está conectado e funcionando corretamente.")
        print("\n💡 Próximos passos:")
        print("  1. Criar um usuário: python manage.py createsuperuser")
        print("  2. Iniciar servidor: python manage.py runserver")
        print("  3. Acessar admin: http://localhost:8000/admin")
    else:
        print("⚠️ ATENÇÃO: Alguns testes falharam.")
        print("\n💡 Possíveis soluções:")
        print("  1. Executar migrações: python manage.py migrate")
        print("  2. Verificar configuração em settings.py")
        print("  3. Verificar se PostgreSQL está rodando")
    print("=" * 70 + "\n")
    
    return success


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)




