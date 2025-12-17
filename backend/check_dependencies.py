#!/usr/bin/env python
"""
Script para verificar se todas as dependências estão instaladas
"""
import sys
import subprocess
import importlib

# Lista de dependências necessárias
REQUIRED_PACKAGES = [
    'django',
    'rest_framework',
    'rest_framework_simplejwt',
    'psycopg2',
    'httpx',
    'pydantic',
    'pytest',
    'factory_boy',
    'dotenv',
    'openai',
    'corsheaders',
    'PIL',  # Pillow
    'PyPDF2'
]

def check_package(package_name):
    """Verifica se um pacote está instalado"""
    try:
        if package_name == 'rest_framework':
            importlib.import_module('rest_framework')
        elif package_name == 'rest_framework_simplejwt':
            importlib.import_module('rest_framework_simplejwt')
        elif package_name == 'psycopg2':
            importlib.import_module('psycopg2')
        elif package_name == 'corsheaders':
            importlib.import_module('corsheaders')
        elif package_name == 'PIL':
            importlib.import_module('PIL')
        else:
            importlib.import_module(package_name)
        return True
    except ImportError:
        return False

def install_package(package_name):
    """Instala um pacote usando pip"""
    try:
        subprocess.check_call([sys.executable, '-m', 'pip', 'install', package_name])
        return True
    except subprocess.CalledProcessError:
        return False

def main():
    print("=" * 70)
    print("VERIFICAÇÃO DE DEPENDÊNCIAS")
    print("=" * 70)
    
    missing_packages = []
    
    for package in REQUIRED_PACKAGES:
        if check_package(package):
            print(f"✅ {package} - OK")
        else:
            print(f"❌ {package} - FALTANDO")
            missing_packages.append(package)
    
    if missing_packages:
        print(f"\n⚠️  {len(missing_packages)} dependências faltando:")
        for package in missing_packages:
            print(f"   - {package}")
        
        print(f"\n💡 Para instalar todas as dependências:")
        print(f"   pip install -r requirements.txt")
        
        print(f"\n💡 Ou instalar individualmente:")
        for package in missing_packages:
            print(f"   pip install {package}")
        
        return False
    else:
        print(f"\n✅ Todas as dependências estão instaladas!")
        return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)


