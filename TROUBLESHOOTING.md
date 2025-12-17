# 🛠️ Troubleshooting - ZapSign Challenge

Guia para resolver problemas comuns no projeto.

## 🚨 Erro: ModuleNotFoundError: No module named 'rest_framework_simplejwt'

### Problema
```
ModuleNotFoundError: No module named 'rest_framework_simplejwt'
```

### Causa
Dependências Python não foram instaladas corretamente no container Docker.

### Soluções

#### Solução 1: Rebuild do Container (Recomendado)

```bash
# Parar containers
docker compose down

# Remover imagens antigas
docker compose down --rmi all

# Rebuild completo
docker compose up --build
```

#### Solução 2: Instalar Dependências Manualmente

```bash
# Entrar no container
docker compose exec backend bash

# Instalar dependências
pip install -r requirements.txt

# Ou instalar individualmente
pip install djangorestframework-simplejwt
```

#### Solução 3: Verificar Dependências

```bash
# Verificar dependências instaladas
docker compose exec backend pip list

# Verificar dependências faltando
docker compose exec backend python check_dependencies.py
```

#### Solução 4: Limpar Cache do Docker

```bash
# Limpar tudo
docker system prune -a

# Rebuild
docker compose up --build
```

---

## 🚨 Erro: PostgreSQL Connection Refused

### Problema
```
django.db.utils.OperationalError: could not connect to server
```

### Soluções

```bash
# Verificar se PostgreSQL está rodando
docker compose ps

# Ver logs do banco
docker compose logs db

# Reiniciar banco
docker compose restart db

# Resetar banco (CUIDADO: apaga dados!)
docker compose down -v
docker compose up --build
```

---

## 🚨 Erro: Port Already in Use

### Problema
```
Error starting userland proxy: listen tcp 0.0.0.0:8000: bind: address already in use
```

### Soluções

#### Windows
```powershell
# Encontrar processo usando a porta
netstat -ano | findstr :8000

# Matar processo (substitua PID pelo número encontrado)
taskkill /PID <PID> /F
```

#### Linux/Mac
```bash
# Encontrar processo
lsof -i :8000

# Matar processo
kill -9 <PID>
```

#### Alternativa: Usar Portas Diferentes

Edite `ops/docker-compose.yml`:
```yaml
backend:
  ports: ["8001:8000"]  # Mude para 8001

frontend:
  ports: ["4201:4200"]  # Mude para 4201
```

---

## 🚨 Erro: Permission Denied

### Problema
```
Permission denied: '/app/media'
```

### Soluções

```bash
# Dar permissões corretas
docker compose exec backend chmod -R 755 /app/media
docker compose exec backend chmod -R 755 /app/static

# Ou recriar diretórios
docker compose exec backend mkdir -p /app/media /app/static
```

---

## 🚨 Erro: Migrations Not Applied

### Problema
```
django.db.utils.ProgrammingError: relation "signatures_company" does not exist
```

### Soluções

```bash
# Executar migrações
docker compose exec backend python manage.py migrate

# Ver status das migrações
docker compose exec backend python manage.py showmigrations

# Resetar migrações (CUIDADO!)
docker compose exec backend python manage.py migrate signatures zero
docker compose exec backend python manage.py migrate
```

---

## 🚨 Erro: Token ZapSign Inválido

### Problema
```
HTTPStatusError: 401 Unauthorized
```

### Soluções

```bash
# Verificar token configurado
docker compose exec backend env | grep ZAPSIGN

# Reconfigurar empresa
docker compose exec backend python manage.py setup_company

# Testar conexão
docker compose exec backend python test_zapsign_connection.py
```

---

## 🚨 Erro: Frontend Não Carrega

### Problema
Frontend Angular não inicia ou mostra erros.

### Soluções

```bash
# Ver logs do frontend
docker compose logs frontend

# Reinstalar node_modules
docker compose exec frontend npm install

# Rebuild frontend
docker compose down frontend
docker compose up --build frontend
```

---

## 🚨 Erro: n8n Não Inicia

### Problema
n8n não acessível em http://localhost:5678

### Soluções

```bash
# Ver logs do n8n
docker compose logs n8n

# Reiniciar n8n
docker compose restart n8n

# Resetar dados do n8n
docker compose down
docker volume rm zapsign-challenge_n8n_data
docker compose up --build
```

---

## 🔧 Comandos de Diagnóstico

### Verificar Status dos Serviços
```bash
# Status de todos os containers
docker compose ps

# Logs em tempo real
docker compose logs -f

# Logs de um serviço específico
docker compose logs -f backend
docker compose logs -f db
docker compose logs -f frontend
```

### Verificar Recursos do Sistema
```bash
# Uso de memória e CPU
docker stats

# Espaço em disco
docker system df
```

### Verificar Conectividade
```bash
# Testar PostgreSQL
docker compose exec backend python test_db_connection.py

# Testar ZapSign
docker compose exec backend python test_zapsign_connection.py

# Testar dependências
docker compose exec backend python check_dependencies.py
```

### Verificar Configurações
```bash
# Variáveis de ambiente
docker compose exec backend env

# Configurações Django
docker compose exec backend python manage.py diffsettings

# Status das migrações
docker compose exec backend python manage.py showmigrations
```

---

## 🧹 Limpeza Completa

### Reset Total (CUIDADO: Apaga TUDO!)

```bash
# Parar e remover tudo
docker compose down -v --rmi all

# Limpar cache do Docker
docker system prune -a

# Remover volumes órfãos
docker volume prune

# Rebuild completo
docker compose up --build
```

### Limpeza Parcial

```bash
# Apenas parar containers
docker compose down

# Remover apenas containers
docker compose rm

# Rebuild sem remover volumes
docker compose up --build
```

---

## 📊 Logs Úteis

### Backend Django
```bash
# Logs detalhados
docker compose logs -f backend

# Logs com timestamps
docker compose logs -f -t backend

# Últimas 100 linhas
docker compose logs --tail=100 backend
```

### PostgreSQL
```bash
# Logs do banco
docker compose logs -f db

# Conectar ao banco
docker compose exec db psql -U zapsign -d zapsign
```

### Frontend Angular
```bash
# Logs do frontend
docker compose logs -f frontend

# Acessar container
docker compose exec frontend bash
```

---

## 🆘 Quando Nada Funciona

### 1. Verificar Pré-requisitos
```bash
# Docker version
docker --version
docker compose version

# Espaço em disco
df -h  # Linux/Mac
dir    # Windows
```

### 2. Reset Completo
```bash
# Parar Docker Desktop
# Limpar cache
# Reiniciar máquina
# Executar novamente
```

### 3. Usar Modo Desenvolvimento Local

Se Docker continuar com problemas, use instalação local:

```bash
# Instalar PostgreSQL localmente
# Instalar Python 3.11+
# Instalar Node.js 18+

# Backend
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

# Frontend
cd frontend
npm install
ng serve
```

---

## 📞 Suporte

### Informações para Debug

Quando reportar problemas, inclua:

1. **Sistema Operacional**: Windows/Linux/Mac
2. **Versões**:
   ```bash
   docker --version
   docker compose version
   python --version
   node --version
   ```

3. **Logs completos**:
   ```bash
   docker compose logs > logs.txt
   ```

4. **Status dos containers**:
   ```bash
   docker compose ps
   ```

5. **Comando que causou o erro**

### Recursos Adicionais

- [Documentação Docker](https://docs.docker.com/)
- [Documentação Django](https://docs.djangoproject.com/)
- [Documentação Angular](https://angular.io/docs)
- [Documentação ZapSign](https://docs.zapsign.com.br/)

---

**💡 Dica**: A maioria dos problemas é resolvida com `docker compose down -v && docker compose up --build`


