#!/usr/bin/env python
"""
Script para diagnosticar problemas do frontend Angular
"""
import subprocess
import sys
import json
import os
from pathlib import Path

def run_command(command, shell=True):
    """Executa comando e retorna resultado"""
    try:
        result = subprocess.run(command, shell=shell, capture_output=True, text=True)
        return result.returncode == 0, result.stdout, result.stderr
    except Exception as e:
        return False, "", str(e)

def check_docker():
    """Verifica se Docker está rodando"""
    print("🐳 Verificando Docker...")
    
    success, stdout, stderr = run_command("docker --version")
    if not success:
        print("❌ Docker não está instalado ou não está no PATH")
        return False
    
    print(f"✅ Docker: {stdout.strip()}")
    
    success, stdout, stderr = run_command("docker compose version")
    if not success:
        print("❌ Docker Compose não está disponível")
        return False
    
    print(f"✅ Docker Compose: {stdout.strip()}")
    return True

def check_containers():
    """Verifica status dos containers"""
    print("\n📦 Verificando containers...")
    
    success, stdout, stderr = run_command("docker compose ps")
    if not success:
        print("❌ Erro ao verificar containers")
        print(f"Erro: {stderr}")
        return False
    
    print("Status dos containers:")
    print(stdout)
    
    # Verificar se frontend está rodando
    if "frontend" in stdout and "Up" in stdout:
        print("✅ Container frontend está rodando")
        return True
    else:
        print("❌ Container frontend não está rodando")
        return False

def check_frontend_logs():
    """Verifica logs do frontend"""
    print("\n📋 Verificando logs do frontend...")
    
    success, stdout, stderr = run_command("docker compose logs --tail=20 frontend")
    if not success:
        print("❌ Erro ao obter logs do frontend")
        print(f"Erro: {stderr}")
        return False
    
    print("Últimos logs do frontend:")
    print(stdout)
    
    # Verificar se Angular está rodando
    if "Angular Live Development Server" in stdout:
        print("✅ Angular está rodando")
        return True
    else:
        print("❌ Angular não está rodando corretamente")
        return False

def check_port():
    """Verifica se porta 4200 está em uso"""
    print("\n🔌 Verificando porta 4200...")
    
    # Windows
    success, stdout, stderr = run_command("netstat -ano | findstr :4200")
    if success and stdout.strip():
        print("⚠️  Porta 4200 está em uso:")
        print(stdout)
        return False
    else:
        print("✅ Porta 4200 está livre")
        return True

def check_package_json():
    """Verifica se package.json existe e é válido"""
    print("\n📄 Verificando package.json...")
    
    package_path = Path("package.json")
    if not package_path.exists():
        print("❌ package.json não encontrado")
        return False
    
    try:
        with open(package_path, 'r', encoding='utf-8') as f:
            package_data = json.load(f)
        
        print(f"✅ package.json válido - Projeto: {package_data.get('name', 'N/A')}")
        
        # Verificar scripts
        scripts = package_data.get('scripts', {})
        if 'start' in scripts:
            print(f"✅ Script 'start' encontrado: {scripts['start']}")
        else:
            print("❌ Script 'start' não encontrado")
            return False
        
        return True
        
    except json.JSONDecodeError as e:
        print(f"❌ package.json inválido: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro ao ler package.json: {e}")
        return False

def check_angular_config():
    """Verifica configuração do Angular"""
    print("\n⚙️  Verificando configuração Angular...")
    
    angular_path = Path("angular.json")
    if not angular_path.exists():
        print("❌ angular.json não encontrado")
        return False
    
    try:
        with open(angular_path, 'r', encoding='utf-8') as f:
            angular_data = json.load(f)
        
        print("✅ angular.json válido")
        
        # Verificar configuração do servidor
        projects = angular_data.get('projects', {})
        for project_name, project_config in projects.items():
            if project_config.get('projectType') == 'application':
                serve_config = project_config.get('architect', {}).get('serve', {})
                if serve_config:
                    print(f"✅ Configuração de servidor encontrada para projeto: {project_name}")
                    return True
        
        print("❌ Configuração de servidor não encontrada")
        return False
        
    except json.JSONDecodeError as e:
        print(f"❌ angular.json inválido: {e}")
        return False
    except Exception as e:
        print(f"❌ Erro ao ler angular.json: {e}")
        return False

def check_node_modules():
    """Verifica se node_modules existe"""
    print("\n📦 Verificando node_modules...")
    
    node_modules_path = Path("node_modules")
    if node_modules_path.exists():
        print("✅ node_modules encontrado")
        return True
    else:
        print("❌ node_modules não encontrado")
        print("💡 Execute: npm install --legacy-peer-deps")
        return False

def test_frontend_access():
    """Testa acesso ao frontend"""
    print("\n🌐 Testando acesso ao frontend...")
    
    # Tentar fazer requisição HTTP
    try:
        import urllib.request
        import urllib.error
        
        try:
            response = urllib.request.urlopen('http://localhost:4200', timeout=5)
            if response.getcode() == 200:
                print("✅ Frontend acessível em http://localhost:4200")
                return True
            else:
                print(f"❌ Frontend retornou código: {response.getcode()}")
                return False
        except urllib.error.URLError as e:
            print(f"❌ Não foi possível acessar frontend: {e}")
            return False
            
    except ImportError:
        print("⚠️  urllib não disponível para teste de conectividade")
        return False

def main():
    """Executa diagnóstico completo"""
    print("=" * 70)
    print("🔍 DIAGNÓSTICO DO FRONTEND ANGULAR")
    print("=" * 70)
    
    # Verificar se estamos na pasta correta
    if not Path("package.json").exists():
        print("❌ Execute este script na pasta frontend/")
        print("💡 cd frontend && python diagnose_frontend.py")
        return False
    
    checks = [
        ("Docker", check_docker),
        ("Containers", check_containers),
        ("Package.json", check_package_json),
        ("Angular Config", check_angular_config),
        ("Node Modules", check_node_modules),
        ("Porta 4200", check_port),
        ("Logs Frontend", check_frontend_logs),
        ("Acesso Frontend", test_frontend_access)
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
        print(f"{name:20} {status}")
        if result:
            passed += 1
    
    print(f"\nResultado: {passed}/{total} verificações passaram")
    
    if passed == total:
        print("\n🎉 Frontend está funcionando corretamente!")
        print("💡 Acesse: http://localhost:4200")
    else:
        print(f"\n⚠️  {total - passed} problemas encontrados")
        print("\n💡 Soluções recomendadas:")
        print("1. docker compose up --build frontend")
        print("2. docker compose logs frontend")
        print("3. Verifique SOLUCAO_ERRO_FRONTEND.md")
    
    print("=" * 70)
    return passed == total

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


