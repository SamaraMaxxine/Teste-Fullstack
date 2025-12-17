#!/usr/bin/env python
"""
Script para diagnosticar problemas de migrações Django
"""
import os
import sys
import django

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
sys.path.insert(0, os.path.dirname(__file__))
django.setup()

from django.db import connection
from django.core.management import execute_from_command_line
from django.conf import settings
import subprocess


def check_migrations_status():
    """Verifica status das migrações"""
    print("📋 Verificando status das migrações...")
    
    try:
        # Executar showmigrations
        result = subprocess.run(
            [sys.executable, 'manage.py', 'showmigrations'],
            capture_output=True,
            text=True,
            cwd=os.path.dirname(__file__)
        )
        
        if result.returncode == 0:
            print("✅ Status das migrações:")
            print(result.stdout)
            return True
        else:
            print(f"❌ Erro ao verificar migrações: {result.stderr}")
            return False
            
    except Exception as e:
        print(f"❌ Erro ao executar showmigrations: {e}")
        return False


def check_tables_exist():
    """Verifica se as tabelas do app signatures existem"""
    print("\n🗃️ Verificando tabelas do banco...")
    
    try:
        with connection.cursor() as cursor:
            # Verificar tabelas do signatures
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema='public' 
                AND table_name LIKE 'signatures_%'
                ORDER BY table_name
            """)
            tables = cursor.fetchall()
            
            if tables:
                print(f"✅ Tabelas do signatures encontradas ({len(tables)}):")
                for table in tables:
                    print(f"   - {table[0]}")
                return True
            else:
                print("❌ Nenhuma tabela do signatures encontrada")
                return False
                
    except Exception as e:
        print(f"❌ Erro ao verificar tabelas: {e}")
        return False


def check_migration_files():
    """Verifica se os arquivos de migração existem"""
    print("\n📁 Verificando arquivos de migração...")
    
    migrations_dir = os.path.join(os.path.dirname(__file__), 'signatures', 'migrations')
    
    if not os.path.exists(migrations_dir):
        print("❌ Pasta migrations não encontrada")
        return False
    
    migration_files = [f for f in os.listdir(migrations_dir) if f.endswith('.py') and f != '__init__.py']
    
    if migration_files:
        print(f"✅ Arquivos de migração encontrados ({len(migration_files)}):")
        for file in sorted(migration_files):
            print(f"   - {file}")
        return True
    else:
        print("❌ Nenhum arquivo de migração encontrado")
        return False


def check_models():
    """Verifica se os modelos podem ser importados"""
    print("\n🏗️ Verificando modelos...")
    
    try:
        from signatures.models import Company, Document, Signer
        
        print("✅ Modelos importados com sucesso:")
        print(f"   - Company: {Company}")
        print(f"   - Document: {Document}")
        print(f"   - Signer: {Signer}")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao importar modelos: {e}")
        return False


def test_database_connection():
    """Testa conexão com banco de dados"""
    print("\n🔌 Testando conexão com banco...")
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]
            print(f"✅ Conexão com banco estabelecida")
            print(f"   - {version.split(',')[0]}")
            return True
            
    except Exception as e:
        print(f"❌ Erro de conexão com banco: {e}")
        return False


def check_company_setup():
    """Verifica se a empresa padrão pode ser criada"""
    print("\n🏢 Testando criação de empresa...")
    
    try:
        from signatures.models import Company
        from django.conf import settings
        
        # Verificar se token está configurado
        token = settings.ZAPSIGN_API_TOKEN
        if not token:
            print("⚠️ Token ZapSign não configurado")
            return False
        
        # Tentar criar empresa (sem salvar)
        company = Company(
            name="Teste Diagnóstico",
            api_token=token
        )
        company.full_clean()  # Validar sem salvar
        
        print("✅ Empresa pode ser criada com sucesso")
        print(f"   - Token: {token[:20]}...")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao testar criação de empresa: {e}")
        return False


def suggest_solutions():
    """Sugere soluções baseadas nos problemas encontrados"""
    print("\n💡 Soluções sugeridas:")
    
    print("\n1. Se tabelas não existem:")
    print("   docker compose exec backend python manage.py makemigrations signatures")
    print("   docker compose exec backend python manage.py migrate")
    
    print("\n2. Se arquivos de migração não existem:")
    print("   docker compose exec backend python manage.py makemigrations signatures")
    
    print("\n3. Se problemas de conexão:")
    print("   docker compose restart db")
    print("   docker compose logs db")
    
    print("\n4. Reset completo (CUIDADO: apaga dados):")
    print("   docker compose down -v")
    print("   docker compose up --build")
    
    print("\n5. Verificar logs:")
    print("   docker compose logs backend")


def main():
    """Executa diagnóstico completo"""
    print("=" * 70)
    print("🔍 DIAGNÓSTICO DE MIGRAÇÕES DJANGO")
    print("=" * 70)
    
    checks = [
        ("Conexão com Banco", test_database_connection),
        ("Arquivos de Migração", check_migration_files),
        ("Status das Migrações", check_migrations_status),
        ("Tabelas no Banco", check_tables_exist),
        ("Modelos Django", check_models),
        ("Setup da Empresa", check_company_setup)
    ]
    
    results = []
    
    for name, check_func in checks:
        try:
            result = check_func()
            results.append((name, result))
        except Exception as e:
            print(f"❌ Erro ao executar {name}: {e}")
            results.append((name, False))
    
    # Resumo
    print("\n" + "=" * 70)
    print("📊 RESUMO DO DIAGNÓSTICO")
    print("=" * 70)
    
    passed = 0
    total = len(results)
    
    for name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{name:25} {status}")
        if result:
            passed += 1
    
    print(f"\nResultado: {passed}/{total} verificações passaram")
    
    if passed == total:
        print("\n🎉 Migrações estão funcionando corretamente!")
        print("💡 Execute: python manage.py setup_company")
    else:
        print(f"\n⚠️  {total - passed} problemas encontrados")
        suggest_solutions()
    
    print("=" * 70)
    return passed == total


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


