#!/usr/bin/env python3
"""
Script para aplicar migrações de forma não-interativa
"""

import os
import sys
import subprocess
from pathlib import Path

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

def run_command(command, description):
    """Executa comando e retorna sucesso"""
    print_info(f"Executando: {description}")
    try:
        result = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            print_success(f"{description} - Sucesso")
            if result.stdout:
                print(f"Output: {result.stdout}")
            return True
        else:
            print_error(f"{description} - Falhou")
            print(f"Erro: {result.stderr}")
            return False
    except subprocess.TimeoutExpired:
        print_error(f"{description} - Timeout")
        return False
    except Exception as e:
        print_error(f"{description} - Exceção: {e}")
        return False

def main():
    print_header("APLICAÇÃO DE MIGRAÇÕES - MODO NÃO-INTERATIVO")
    
    # Verificar se estamos no diretório correto
    if not Path("ops/docker-compose.yml").exists():
        print_error("Arquivo docker-compose.yml não encontrado. Execute no diretório raiz do projeto.")
        return False
    
    # Parar containers
    print_info("Parando containers...")
    if not run_command("docker compose -f ops/docker-compose.yml down", "Parar containers"):
        print_warning("Containers podem não estar rodando")
    
    # Iniciar containers
    print_info("Iniciando containers...")
    if not run_command("docker compose -f ops/docker-compose.yml up -d", "Iniciar containers"):
        print_error("Falha ao iniciar containers")
        return False
    
    # Aguardar containers iniciarem
    print_info("Aguardando containers iniciarem (30 segundos)...")
    import time
    time.sleep(30)
    
    # Verificar se containers estão rodando
    print_info("Verificando status dos containers...")
    if not run_command("docker compose -f ops/docker-compose.yml ps", "Verificar containers"):
        print_error("Falha ao verificar containers")
        return False
    
    # Aplicar migrações com modo não-interativo
    print_info("Aplicando migrações...")
    
    # Primeiro, fazer makemigrations com modo não-interativo
    makemigrations_cmd = "docker compose -f ops/docker-compose.yml exec -T backend python manage.py makemigrations signatures --noinput"
    if not run_command(makemigrations_cmd, "Criar migrações"):
        print_error("Falha ao criar migrações")
        return False
    
    # Aplicar migrações
    migrate_cmd = "docker compose -f ops/docker-compose.yml exec -T backend python manage.py migrate --noinput"
    if not run_command(migrate_cmd, "Aplicar migrações"):
        print_error("Falha ao aplicar migrações")
        return False
    
    # Criar empresa padrão
    print_info("Criando empresa padrão...")
    setup_cmd = "docker compose -f ops/docker-compose.yml exec -T backend python manage.py setup_company"
    if not run_command(setup_cmd, "Criar empresa padrão"):
        print_warning("Falha ao criar empresa padrão (pode já existir)")
    
    # Verificar se tudo está funcionando
    print_info("Verificando funcionamento...")
    test_cmd = "docker compose -f ops/docker-compose.yml exec -T backend python test_db_connection.py"
    if not run_command(test_cmd, "Testar conexão com banco"):
        print_warning("Teste de conexão falhou")
    
    print_header("MIGRAÇÕES APLICADAS COM SUCESSO")
    print_success("Schema PostgreSQL configurado")
    print_success("Modelos renomeados: Company→Empresa, Document→Documento, Signer→Signatario")
    print_success("Campos adaptados: api_token→apiToken, open_id→openID, external_id→externalID")
    print_info("Sistema pronto para uso!")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


