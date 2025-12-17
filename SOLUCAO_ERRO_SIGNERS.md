# 🔧 Solução para Erro "Este campo é obrigatório" nos Signatários

## 🚨 Problema Identificado

Você estava enfrentando o erro:
```json
{"signers":[{"document":["Este campo é obrigatório."]}]}
```

## 🔍 Causa do Problema

O campo `document` no modelo `Signer` estava sendo validado como obrigatório no serializer, mas ele deve ser preenchido automaticamente quando o signatário é criado, não enviado na requisição.

### **Antes (❌ Incorreto)**:
```python
class SignerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Signer
        fields = "__all__"
        read_only_fields = ("token", "status", "external_id")  # ❌ Faltava "document"
```

### **Depois (✅ Correto)**:
```python
class SignerSerializer(serializers.ModelSerializer):
    class Meta:
        model = Signer
        fields = "__all__"
        read_only_fields = ("document", "token", "status", "external_id")  # ✅ "document" adicionado
```

## ✅ Correção Implementada

Já corrigi o arquivo `backend/signatures/serializers.py` para incluir o campo `document` como `read_only`.

## 🧪 Como Testar a Correção

### **Opção 1: Script Python**
```bash
python teste_rapido.py
```

### **Opção 2: Script PowerShell**
```powershell
.\teste_api.ps1
```

### **Opção 3: Comando cURL**
```bash
# 1. Fazer login
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{"username": "admin", "password": "admin123"}'

# 2. Criar documento (substitua TOKEN e COMPANY_ID)
curl -X POST http://localhost:8000/api/documents/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer TOKEN" \
  -d '{
    "name": "Teste Correção",
    "company": COMPANY_ID,
    "pdf_url": "https://example.com/test.pdf",
    "signers": [
      {
        "name": "João Teste",
        "email": "joao@teste.com"
      }
    ]
  }'
```

## 📋 Saída Esperada

**✅ Sucesso**:
```json
{
  "id": 1,
  "name": "Teste Correção",
  "company": 1,
  "pdf_url": "https://example.com/test.pdf",
  "status": "created",
  "signers": [
    {
      "id": 1,
      "name": "João Teste",
      "email": "joao@teste.com",
      "status": "pending"
    }
  ],
  "created_at": "2025-01-19T...",
  "updated_at": "2025-01-19T..."
}
```

## 🔄 Se Ainda Houver Problemas

### **1. Reiniciar Backend**
```bash
# Parar backend
docker compose -f ops/docker-compose.yml stop backend

# Iniciar backend
docker compose -f ops/docker-compose.yml start backend
```

### **2. Verificar Logs**
```bash
docker compose -f ops/docker-compose.yml logs backend --tail=20
```

### **3. Testar Endpoint Diretamente**
```bash
# Verificar se o endpoint está funcionando
curl -X GET http://localhost:8000/api/documents/ \
  -H "Authorization: Bearer SEU_TOKEN"
```

## 🎯 Próximos Passos

Após a correção funcionar:

1. **Testar no Frontend**: Acesse http://localhost:4200 e tente criar um documento
2. **Verificar Integração ZapSign**: O documento deve ser enviado automaticamente para a ZapSign
3. **Verificar Análise de IA**: A análise deve ser executada automaticamente

## 📄 Arquivos Modificados

- ✅ `backend/signatures/serializers.py` - Corrigido SignerSerializer
- ✅ `teste_rapido.py` - Script para testar a correção

---

**Status**: ✅ **CORREÇÃO IMPLEMENTADA - TESTE AGORA**


