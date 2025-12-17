#!/usr/bin/env python
"""
Script para testar a conexão PostgreSQL com Django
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
import psycopg2


def test_django_connection():
    """Testa conexão via Django"""
    print("🔌 Testando conexão via Django...")
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]
            print(f"✅ Conexão Django estabelecida!")
            print(f"   - {version.split(',')[0]}")
            return True
    except Exception as e:
        print(f"❌ Erro na conexão Django: {e}")
        return False


def test_direct_psycopg2():
    """Testa conexão direta via psycopg2"""
    print("\n🔌 Testando conexão direta via psycopg2...")
    
    db_config = settings.DATABASES['default']
    
    try:
        conn = psycopg2.connect(
            host=db_config['HOST'],
            port=db_config['PORT'],
            database=db_config['NAME'],
            user=db_config['USER'],
            password=db_config['PASSWORD']
        )
        
        cursor = conn.cursor()
        cursor.execute("SELECT version();")
        version = cursor.fetchone()[0]
        
        print(f"✅ Conexão direta estabelecida!")
        print(f"   - {version.split(',')[0]}")
        
        cursor.close()
        conn.close()
        return True
        
    except Exception as e:
        print(f"❌ Erro na conexão direta: {e}")
        return False


def test_database_operations():
    """Testa operações básicas no banco"""
    print("\n📊 Testando operações no banco...")
    
    try:
        with connection.cursor() as cursor:
            # Testar SELECT
            cursor.execute("SELECT 1 as test;")
            result = cursor.fetchone()
            print(f"✅ SELECT funcionando: {result[0]}")
            
            # Testar CREATE TABLE temporária
            cursor.execute("""
                CREATE TEMP TABLE test_connection (
                    id SERIAL PRIMARY KEY,
                    message TEXT
                );
            """)
            print("✅ CREATE TABLE funcionando")
            
            # Testar INSERT
            cursor.execute("INSERT INTO test_connection (message) VALUES (%s);", ["Teste de conexão"])
            print("✅ INSERT funcionando")
            
            # Testar SELECT com dados
            cursor.execute("SELECT message FROM test_connection;")
            result = cursor.fetchone()
            print(f"✅ SELECT com dados funcionando: {result[0]}")
            
            # Testar DROP TABLE (automático para TEMP TABLE)
            print("✅ Operações básicas funcionando")
            
        return True
        
    except Exception as e:
        print(f"❌ Erro nas operações: {e}")
        return False


def show_database_info():
    """Mostra informações do banco"""
    print("\n📋 Informações da configuração:")
    
    db_config = settings.DATABASES['default']
    print(f"   - Host: {db_config['HOST']}")
    print(f"   - Port: {db_config['PORT']}")
    print(f"   - Database: {db_config['NAME']}")
    print(f"   - User: {db_config['USER']}")
    print(f"   - Engine: {db_config['ENGINE']}")


def test_django_models():
    """Testa se os modelos Django funcionam"""
    print("\n🏗️ Testando modelos Django...")
    
    try:
        from signatures.models import Company, Document, Signer
        
        # Testar contagem
        company_count = Company.objects.count()
        document_count = Document.objects.count()
        signer_count = Signer.objects.count()
        
        print(f"✅ Modelos Django funcionando:")
        print(f"   - Companies: {company_count}")
        print(f"   - Documents: {document_count}")
        print(f"   - Signers: {signer_count}")
        
        return True
        
    except Exception as e:
        print(f"❌ Erro nos modelos Django: {e}")
        return False


def main():
    """Executa todos os testes"""
    print("=" * 70)
    print("🐘 TESTE DE CONEXÃO POSTGRESQL COM DJANGO")
    print("=" * 70)
    
    show_database_info()
    
    tests = [
        ("Conexão Django", test_django_connection),
        ("Conexão Direta", test_direct_psycopg2),
        ("Operações Básicas", test_database_operations),
        ("Modelos Django", test_django_models)
    ]
    
    results = []
    
    for name, test_func in tests:
        try:
            result = test_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Erro ao executar {name}: {e}")
            results.append((name, False))
    
    # Resumo
    print("\n" + "=" * 70)
    print("📊 RESUMO DOS TESTES")
    print("=" * 70)
    
    passed = 0
    total = len(results)
    
    for name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{name:20} {status}")
        if result:
            passed += 1
    
    print(f"\nResultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print("\n🎉 PostgreSQL está conectado e funcionando perfeitamente!")
        print("💡 Você pode usar o Django normalmente")
    else:
        print(f"\n⚠️  {total - passed} problemas encontrados")
        print("\n💡 Soluções:")
        print("1. Verificar se PostgreSQL está rodando")
        print("2. Verificar credenciais no docker-compose.yml")
        print("3. Executar: docker compose up --build")
    
    print("=" * 70)
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


