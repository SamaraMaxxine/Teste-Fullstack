# 🚀 Solução Rápida: Frontend com Erro

## ⚡ Soluções em Ordem de Prioridade

### 1. **Rebuild do Frontend (Mais Comum)**

```powershell
# Navegar para pasta ops
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\ops"

# Rebuild apenas o frontend
docker compose up --build frontend
```

### 2. **Se não funcionar - Reset Completo**

```powershell
# Parar tudo
docker compose down

# Rebuild completo
docker compose up --build
```

### 3. **Se ainda não funcionar - Verificar Logs**

```powershell
# Ver logs do frontend
docker compose logs frontend

# Ver status dos containers
docker compose ps
```

### 4. **Diagnóstico Automático**

```powershell
# Navegar para pasta frontend
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\frontend"

# Executar diagnóstico
python diagnose_frontend.py
```

## 🔍 Problemas Específicos

### **"This site can't be reached"**
- Container frontend não está rodando
- Solução: `docker compose up frontend`

### **"Connection refused"**
- Porta 4200 em uso por outro processo
- Solução: Matar processo ou usar porta diferente

### **Página em branco**
- Angular não está servindo arquivos
- Solução: `docker compose restart frontend`

### **Erro de dependências**
- node_modules não instalados
- Solução: `docker compose exec frontend npm install --legacy-peer-deps`

## ✅ Verificar se Funcionou

1. **Container rodando:**
   ```powershell
   docker compose ps
   ```
   Deve mostrar `frontend` com status `Up`

2. **Logs corretos:**
   ```powershell
   docker compose logs frontend
   ```
   Deve mostrar: `Angular Live Development Server is listening`

3. **Navegador funcionando:**
   - Acesse: http://localhost:4200
   - Deve carregar sem erros

## 🆘 Se Nada Funcionar

### Desenvolvimento Local (Sem Docker)

```powershell
# 1. Instalar Node.js 18+
# 2. Instalar Angular CLI
npm install -g @angular/cli

# 3. Navegar para frontend
cd "C:\Users\thott\OneDrive\Área de Trabalho\zapsign-challenge\frontend"

# 4. Instalar dependências
npm install --legacy-peer-deps

# 5. Iniciar servidor
ng serve --host 0.0.0.0 --port 4200
```

## 📞 Informações para Suporte

Se precisar de ajuda, execute e envie:

```powershell
# Logs completos
docker compose logs frontend > frontend_logs.txt

# Status dos containers
docker compose ps > containers_status.txt

# Diagnóstico
cd frontend
python diagnose_frontend.py > diagnosis.txt
```

---

**💡 90% dos problemas são resolvidos com `docker compose up --build frontend`**


