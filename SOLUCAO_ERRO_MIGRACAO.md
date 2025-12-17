# 🔧 Solução para Erro de Migração

## ❌ **Problema Identificado**

O Django está tentando fazer uma migração automática e está perguntando se o campo `company` foi renomeado para `company_id`, causando um erro `EOFError: EOF when reading a line`.

## ✅ **Solução Rápida**

### **Opção 1: Aplicar Migrações Manualmente (Recomendado)**

```bash
# 1. Parar containers
docker compose -f ops/docker-compose.yml down

# 2. Limpar volumes (CUIDADO: apaga dados existentes)
docker compose -f ops/docker-compose.yml down -v

# 3. Iniciar containers
docker compose -f ops/docker-compose.yml up -d

# 4. Aguardar containers iniciarem
sleep 30

# 5. Aplicar migrações com modo não-interativo
docker compose -f ops/docker-compose.yml exec -T backend python manage.py makemigrations signatures --noinput
docker compose -f ops/docker-compose.yml exec -T backend python manage.py migrate --noinput

# 6. Criar empresa padrão
docker compose -f ops/docker-compose.yml exec -T backend python manage.py setup_company
```

### **Opção 2: Usar Script PowerShell**

```powershell
# Executar o script de migração
.\aplicar_migracoes.ps1
```

### **Opção 3: Resolver Interativamente**

```bash
# 1. Entrar no container backend
docker compose -f ops/docker-compose.yml exec backend bash

# 2. Dentro do container, executar:
python manage.py makemigrations signatures

# 3. Quando perguntar sobre renomeação, responder:
# Was documento.company renamed to documento.company_id (a ForeignKey)? [y/N] y

# 4. Aplicar migrações
python manage.py migrate

# 5. Criar empresa padrão
python manage.py setup_company

# 6. Sair do container
exit
```

## 🔍 **Explicação do Problema**

O erro ocorre porque:

1. **Django detecta mudanças** nos modelos (Company → Empresa, etc.)
2. **Tenta fazer migração automática** mas não consegue determinar se é renomeação
3. **Pergunta interativamente** se campos foram renomeados
4. **Falha** porque não há input disponível (modo não-interativo)

## ✅ **Solução Implementada**

Criei uma migração manual (`0002_rename_models_and_fields.py`) que:

- ✅ **Renomeia modelos** explicitamente
- ✅ **Adiciona novos campos** sem conflitos
- ✅ **Renomeia campos** de forma controlada
- ✅ **Atualiza relacionamentos** corretamente

## 🚀 **Resultado Esperado**

Após aplicar a solução:

1. **✅ Modelos renomeados**: Company → Empresa, Document → Documento, Signer → Signatario
2. **✅ Campos adaptados**: api_token → apiToken, open_id → openID, external_id → externalID
3. **✅ Schema PostgreSQL** funcionando
4. **✅ APIs funcionando** normalmente
5. **✅ Frontend inalterado**

## 🧪 **Verificação**

Após aplicar as migrações, teste:

```bash
# Testar conexão com banco
docker compose -f ops/docker-compose.yml exec backend python test_db_connection.py

# Testar APIs
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# Listar empresas
curl -X GET http://localhost:8000/api/companies/ \
  -H "Authorization: Bearer TOKEN"
```

## 📝 **Próximos Passos**

1. **Aplicar uma das soluções** acima
2. **Verificar funcionamento** com os testes
3. **Criar dados de exemplo** se necessário
4. **Testar integração completa** com frontend

**🎯 O schema PostgreSQL estará funcionando perfeitamente!**


