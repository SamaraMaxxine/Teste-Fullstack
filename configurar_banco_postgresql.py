#!/usr/bin/env python3
"""
Script para configurar o banco PostgreSQL com o schema adaptado
"""

import os
import sys
import django
from pathlib import Path

# Adicionar o diretório do projeto ao path
project_root = Path(__file__).parent / "backend"
sys.path.insert(0, str(project_root))

# Configurar Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.core.management import execute_from_command_line
from django.db import connection
from signatures.models import Empresa, Documento, Signatario

def print_header(title):
    print(f"\n{'='*60}")
    print(f"🔧 {title}")
    print(f"{'='*60}")

def print_success(message):
    print(f"✅ {message}")

def print_error(message):
    print(f"❌ {message}")

def print_info(message):
    print(f"ℹ️ {message}")

def check_database_connection():
    """Verificar conexão com banco de dados"""
    print_header("VERIFICAÇÃO DE CONEXÃO COM BANCO")
    
    try:
        with connection.cursor() as cursor:
            cursor.execute("SELECT version();")
            version = cursor.fetchone()[0]
            print_success("Conexão com PostgreSQL estabelecida")
            print_info(f"Versão: {version}")
            return True
    except Exception as e:
        print_error(f"Erro de conexão: {e}")
        return False

def apply_migrations():
    """Aplicar migrações do Django"""
    print_header("APLICAÇÃO DE MIGRAÇÕES")
    
    try:
        # Fazer migrações
        print_info("Criando migrações...")
        execute_from_command_line(['manage.py', 'makemigrations', 'signatures'])
        
        # Aplicar migrações
        print_info("Aplicando migrações...")
        execute_from_command_line(['manage.py', 'migrate'])
        
        print_success("Migrações aplicadas com sucesso")
        return True
    except Exception as e:
        print_error(f"Erro ao aplicar migrações: {e}")
        return False

def create_sample_data():
    """Criar dados de exemplo"""
    print_header("CRIAÇÃO DE DADOS DE EXEMPLO")
    
    try:
        # Criar empresa padrão
        empresa, created = Empresa.objects.get_or_create(
            name="Empresa Padrão",
            defaults={
                'apiToken': '82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9'
            }
        )
        
        if created:
            print_success(f"Empresa '{empresa.name}' criada (ID: {empresa.id})")
        else:
            print_info(f"Empresa '{empresa.name}' já existe (ID: {empresa.id})")
        
        # Criar documento de exemplo
        documento, created = Documento.objects.get_or_create(
            name="Documento de Exemplo",
            company_id=empresa,
            defaults={
                'token': 'exemplo_token_123',
                'status': 'created',
                'pdf_url': 'https://example.com/documento.pdf',
                'created_by': 'admin'
            }
        )
        
        if created:
            print_success(f"Documento '{documento.name}' criado (ID: {documento.id})")
            
            # Criar signatários de exemplo
            signatario1, created = Signatario.objects.get_or_create(
                name="João Silva",
                email="joao@exemplo.com",
                documento_id=documento,
                defaults={
                    'token': 'signatario_token_1',
                    'status': 'pending'
                }
            )
            
            if created:
                print_success(f"Signatário '{signatario1.name}' criado (ID: {signatario1.id})")
            
            signatario2, created = Signatario.objects.get_or_create(
                name="Maria Santos",
                email="maria@exemplo.com",
                documento_id=documento,
                defaults={
                    'token': 'signatario_token_2',
                    'status': 'pending'
                }
            )
            
            if created:
                print_success(f"Signatário '{signatario2.name}' criado (ID: {signatario2.id})")
        else:
            print_info(f"Documento '{documento.name}' já existe (ID: {documento.id})")
        
        return True
    except Exception as e:
        print_error(f"Erro ao criar dados de exemplo: {e}")
        return False

def verify_schema():
    """Verificar se o schema está correto"""
    print_header("VERIFICAÇÃO DO SCHEMA")
    
    try:
        with connection.cursor() as cursor:
            # Verificar tabelas
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema='public' 
                AND table_name LIKE 'signatures_%'
                ORDER BY table_name
            """)
            tables = cursor.fetchall()
            
            expected_tables = ['signatures_empresa', 'signatures_documento', 'signatures_signatario']
            found_tables = [table[0] for table in tables]
            
            print_info("Tabelas encontradas:")
            for table in found_tables:
                print(f"  - {table}")
            
            # Verificar se todas as tabelas esperadas existem
            missing_tables = set(expected_tables) - set(found_tables)
            if missing_tables:
                print_error(f"Tabelas faltando: {missing_tables}")
                return False
            
            print_success("Todas as tabelas estão presentes")
            
            # Verificar colunas da tabela empresa
            cursor.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name='signatures_empresa'
                ORDER BY ordinal_position
            """)
            empresa_columns = cursor.fetchall()
            
            print_info("Colunas da tabela signatures_empresa:")
            for col_name, col_type in empresa_columns:
                print(f"  - {col_name}: {col_type}")
            
            # Verificar colunas da tabela documento
            cursor.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name='signatures_documento'
                ORDER BY ordinal_position
            """)
            documento_columns = cursor.fetchall()
            
            print_info("Colunas da tabela signatures_documento:")
            for col_name, col_type in documento_columns:
                print(f"  - {col_name}: {col_type}")
            
            # Verificar colunas da tabela signatario
            cursor.execute("""
                SELECT column_name, data_type 
                FROM information_schema.columns 
                WHERE table_name='signatures_signatario'
                ORDER BY ordinal_position
            """)
            signatario_columns = cursor.fetchall()
            
            print_info("Colunas da tabela signatures_signatario:")
            for col_name, col_type in signatario_columns:
                print(f"  - {col_name}: {col_type}")
            
            return True
    except Exception as e:
        print_error(f"Erro ao verificar schema: {e}")
        return False

def show_data_summary():
    """Mostrar resumo dos dados"""
    print_header("RESUMO DOS DADOS")
    
    try:
        empresas_count = Empresa.objects.count()
        documentos_count = Documento.objects.count()
        signatarios_count = Signatario.objects.count()
        
        print_info(f"Empresas: {empresas_count}")
        print_info(f"Documentos: {documentos_count}")
        print_info(f"Signatários: {signatarios_count}")
        
        if empresas_count > 0:
            print_info("\nEmpresas:")
            for empresa in Empresa.objects.all():
                print(f"  - {empresa.name} (ID: {empresa.id})")
                if empresa.apiToken:
                    print(f"    Token: {empresa.apiToken[:20]}...")
        
        if documentos_count > 0:
            print_info("\nDocumentos:")
            for documento in Documento.objects.all():
                print(f"  - {documento.name} (ID: {documento.id})")
                print(f"    Empresa: {documento.company_id.name}")
                print(f"    Status: {documento.status}")
                print(f"    OpenID: {documento.openID}")
                print(f"    Token: {documento.token}")
        
        return True
    except Exception as e:
        print_error(f"Erro ao mostrar resumo: {e}")
        return False

def main():
    print_header("CONFIGURAÇÃO DO BANCO POSTGRESQL")
    print_info("Adaptando schema MySQL para PostgreSQL...")
    
    # Verificar conexão
    if not check_database_connection():
        return False
    
    # Aplicar migrações
    if not apply_migrations():
        return False
    
    # Verificar schema
    if not verify_schema():
        return False
    
    # Criar dados de exemplo
    if not create_sample_data():
        return False
    
    # Mostrar resumo
    if not show_data_summary():
        return False
    
    print_header("CONFIGURAÇÃO CONCLUÍDA")
    print_success("Banco PostgreSQL configurado com sucesso!")
    print_info("Schema adaptado do MySQL para PostgreSQL")
    print_info("Dados de exemplo criados")
    print_info("Sistema pronto para uso")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


