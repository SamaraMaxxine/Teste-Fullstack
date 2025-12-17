# 🚨 Solução: Erro do Frontend Angular

## Problemas Comuns do Frontend

### 1. **Erro: "This site can't be reached" ou "Connection refused"**

**Causa**: Frontend não está rodando ou porta bloqueada.

**Soluções:**

```powershell
# 1. Verificar se containers estão rodando
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"
docker compose ps

# 2. Se frontend não estiver rodando, iniciar
docker compose up frontend

# 3. Ver logs do frontend
docker compose logs frontend
```

### 2. **Erro: "Module not found" ou dependências faltando**

**Causa**: node_modules não instalados corretamente.

**Soluções:**

```powershell
# Opção A: Rebuild do frontend
docker compose down frontend
docker compose up --build frontend

# Opção B: Reinstalar dependências
docker compose exec frontend npm install --legacy-peer-deps

# Opção C: Limpar e reinstalar
docker compose exec frontend rm -rf node_modules package-lock.json
docker compose exec frontend npm install --legacy-peer-deps
```

### 3. **Erro: "Angular CLI not found"**

**Causa**: Angular CLI não instalado no container.

**Soluções:**

```powershell
# Instalar Angular CLI globalmente
docker compose exec frontend npm install -g @angular/cli

# Ou usar npx
docker compose exec frontend npx ng serve --host 0.0.0.0
```

### 4. **Erro: "Port 4200 already in use"**

**Causa**: Porta 4200 já está sendo usada.

**Soluções:**

#### Windows:
```powershell
# Encontrar processo usando a porta
netstat -ano | findstr :4200

# Matar processo (substitua PID)
taskkill /PID <PID> /F
```

#### Linux/Mac:
```bash
# Encontrar processo
lsof -i :4200

# Matar processo
kill -9 <PID>
```

#### Alternativa: Usar porta diferente
Edite `ops/docker-compose.yml`:
```yaml
frontend:
  ports: ["4201:4200"]  # Mude para 4201
```

### 5. **Erro: "Cannot GET /" ou página em branco**

**Causa**: Angular não está servindo arquivos corretamente.

**Soluções:**

```powershell
# Verificar se Angular está rodando
docker compose exec frontend ps aux | grep ng

# Reiniciar servidor Angular
docker compose exec frontend npm start

# Verificar configuração
docker compose exec frontend cat angular.json
```

### 6. **Erro: "CORS" ou problemas de API**

**Causa**: Frontend não consegue se comunicar com backend.

**Soluções:**

```powershell
# Verificar se backend está rodando
docker compose ps backend

# Verificar logs do backend
docker compose logs backend

# Testar API diretamente
curl http://localhost:8000/api/
```

## 🔧 Soluções Completas

### Solução 1: Reset Completo do Frontend

```powershell
# 1. Parar frontend
docker compose down frontend

# 2. Remover volumes
docker compose down -v

# 3. Rebuild completo
docker compose up --build
```

### Solução 2: Desenvolvimento Local (Sem Docker)

Se Docker continuar com problemas:

```powershell
# 1. Instalar Node.js 18+ localmente
# 2. Instalar Angular CLI
npm install -g @angular/cli

# 3. Navegar para frontend
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\frontend"

# 4. Instalar dependências
npm install --legacy-peer-deps

# 5. Iniciar servidor
ng serve --host 0.0.0.0 --port 4200
```

### Solução 3: Verificar Configuração

```powershell
# Verificar package.json
docker compose exec frontend cat package.json

# Verificar angular.json
docker compose exec frontend cat angular.json

# Verificar se arquivos existem
docker compose exec frontend ls -la src/app/
```

## 🧪 Testes de Diagnóstico

### Teste 1: Verificar Containers
```powershell
docker compose ps
```
**Resultado esperado:**
```
NAME                    IMAGE                    STATUS
zapsign-challenge-backend-1   zapsign-challenge-backend   Up
zapsign-challenge-frontend-1  zapsign-challenge-frontend  Up
zapsign-challenge-db-1        postgres:15                 Up
```

### Teste 2: Verificar Logs
```powershell
docker compose logs frontend
```
**Resultado esperado:**
```
frontend-1  | ** Angular Live Development Server is listening on 0.0.0.0:4200 **
frontend-1  | Local: http://localhost:4200/
```

### Teste 3: Testar Conectividade
```powershell
# Testar se porta está aberta
curl http://localhost:4200

# Ou no navegador
# http://localhost:4200
```

### Teste 4: Verificar Dependências
```powershell
docker compose exec frontend npm list --depth=0
```

## 📊 Status Esperado

Após correção, você deve ver:

1. **Container rodando:**
   ```
   frontend-1  | ** Angular Live Development Server is listening on 0.0.0.0:4200 **
   ```

2. **Navegador funcionando:**
   - URL: http://localhost:4200
   - Página carrega sem erros
   - Console do navegador sem erros

3. **API funcionando:**
   - Backend responde em http://localhost:8000
   - Frontend consegue fazer requisições

## 🆘 Se Nada Funcionar

### Opção A: Reset Total
```powershell
# CUIDADO: Apaga TODOS os dados!
docker compose down -v --rmi all
docker system prune -a
docker compose up --build
```

### Opção B: Desenvolvimento Local Completo

```powershell
# Backend (Terminal 1)
cd backend
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver

# Frontend (Terminal 2)
cd frontend
npm install --legacy-peer-deps
ng serve --host 0.0.0.0

# PostgreSQL (Terminal 3)
# Instalar PostgreSQL localmente
# Criar banco zapsign
```

## 📝 Logs para Debug

Se o problema persistir, execute e envie:

```powershell
# Logs do frontend
docker compose logs frontend > frontend_logs.txt

# Status dos containers
docker compose ps > containers_status.txt

# Informações do sistema
docker --version
docker compose version
node --version
```

## ✅ Checklist de Verificação

- [ ] Docker Desktop está rodando
- [ ] Container frontend está UP
- [ ] Porta 4200 não está em uso por outro processo
- [ ] node_modules instalados corretamente
- [ ] Angular CLI disponível
- [ ] Servidor Angular rodando
- [ ] Backend respondendo em http://localhost:8000
- [ ] Navegador acessa http://localhost:4200 sem erros

## 🎯 URLs para Testar

- **Frontend**: http://localhost:4200
- **Backend API**: http://localhost:8000/api/
- **Admin Django**: http://localhost:8000/admin
- **n8n**: http://localhost:5678

---

**💡 Dica**: A maioria dos problemas é resolvida com `docker compose up --build frontend`


