# 🚨 Solução: Erro de Dependências Python

## Problema Identificado

Você está enfrentando este erro:
```
ModuleNotFoundError: No module named 'rest_framework_simplejwt'
```

## ✅ Soluções (Execute uma por vez)

### Solução 1: Rebuild Completo do Docker (Recomendado)

Abra o PowerShell/CMD e execute:

```powershell
# 1. Navegar para a pasta do projeto
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"

# 2. Parar todos os containers
docker compose down

# 3. Remover imagens antigas
docker compose down --rmi all

# 4. Rebuild completo
docker compose up --build
```

### Solução 2: Se a Solução 1 não funcionar

```powershell
# 1. Limpar cache do Docker
docker system prune -a

# 2. Voltar para a pasta ops
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"

# 3. Rebuild
docker compose up --build
```

### Solução 3: Instalar Dependências Manualmente

```powershell
# 1. Iniciar apenas o backend
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"
docker compose up db -d

# 2. Entrar no container backend
docker compose run --rm backend bash

# 3. Dentro do container, instalar dependências
pip install --upgrade pip
pip install -r requirements.txt

# 4. Sair do container
exit

# 5. Iniciar todos os serviços
docker compose up
```

### Solução 4: Verificar e Corrigir requirements.txt

Se ainda não funcionar, verifique se o arquivo `backend/requirements.txt` está correto:

```txt
Django>=4.2
djangorestframework>=3.14
psycopg2-binary>=2.9
httpx>=0.27
pydantic[dotenv]>=2.8
pytest>=8.2
pytest-django>=4.8
factory_boy>=3.3
python-dotenv>=1.0
openai>=1.0
django-cors-headers>=4.0
djangorestframework-simplejwt>=5.0
Pillow>=10.0
PyPDF2>=3.0
```

## 🔍 Verificar se Funcionou

Após executar uma das soluções, teste:

```powershell
# Verificar se os containers estão rodando
docker compose ps

# Ver logs do backend
docker compose logs backend

# Testar dependências
docker compose exec backend python check_dependencies.py
```

## 📊 Status Esperado

Após a correção, você deve ver:

```
✅ djangorestframework-simplejwt - OK
✅ django - OK
✅ rest_framework - OK
✅ psycopg2 - OK
✅ httpx - OK
✅ openai - OK
✅ corsheaders - OK
```

## 🆘 Se Nada Funcionar

### Opção A: Reset Total
```powershell
# CUIDADO: Isso apaga TODOS os dados!
docker compose down -v --rmi all
docker system prune -a
docker compose up --build
```

### Opção B: Instalação Local (Sem Docker)

Se Docker continuar com problemas:

```powershell
# 1. Instalar PostgreSQL localmente
# 2. Instalar Python 3.11+

# 3. Backend
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\backend"
pip install -r requirements.txt
python manage.py migrate
python manage.py setup_company
python manage.py runserver

# 4. Frontend (em outro terminal)
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\frontend"
npm install
ng serve
```

## 📞 Logs para Debug

Se o problema persistir, execute e envie os logs:

```powershell
# Logs completos
docker compose logs > logs.txt

# Status dos containers
docker compose ps

# Versões
docker --version
docker compose version
```

## ✅ Checklist de Verificação

- [ ] Docker Desktop está rodando
- [ ] Pasta `ops` existe no projeto
- [ ] Arquivo `docker-compose.yml` existe
- [ ] Arquivo `requirements.txt` está correto
- [ ] Containers iniciam sem erro
- [ ] Dependências são instaladas corretamente
- [ ] Backend responde em http://localhost:8000

---

**💡 Dica**: A Solução 1 resolve 90% dos casos. Se não funcionar, tente a Solução 2.


