# Integração n8n - Workflow de Análise de IA

Este documento descreve como configurar e usar o workflow n8n para integração com o sistema ZapSign Challenge.

## 📋 Visão Geral

O workflow n8n implementa um processo automatizado que:
1. **Recebe novos documentos** via webhook
2. **Cria documentos na ZapSign** automaticamente
3. **Processa callbacks da ZapSign** para iniciar análise de IA
4. **Envia e-mail** com relatório de insights

## 🔧 Configuração do Workflow

### 1. Importar o Workflow

O workflow JSON fornecido pode ser importado diretamente no n8n:

```json
{
  "nodes": [
    {
      "parameters": {
        "httpMethod": "POST",
        "path": "webhook-new-document",
        "options": {}
      },
      "name": "Webhook Novo Documento",
      "type": "n8n-nodes-base.webhook",
      "typeVersion": 1,
      "position": [250, 300]
    },
    {
      "parameters": {
        "url": "https://sandbox.api.zapsign.com.br/api/v1/docs/",
        "method": "POST",
        "jsonParameters": true,
        "options": {},
        "bodyParametersJson": "={{ JSON.stringify({ file_url: $json[\"file_url\"], signers: $json[\"signers\"] }) }}"
      },
      "credentials": {
        "httpHeaderAuth": {
          "id": "1",
          "name": "ZapSign API Key"
        }
      },
      "name": "Criar Documento na ZapSign",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 2,
      "position": [500, 300]
    },
    {
      "parameters": {
        "httpMethod": "POST",
        "path": "webhook-zapsign-callback",
        "options": {}
      },
      "name": "Webhook Callback ZapSign",
      "type": "n8n-nodes-base.webhook",
      "typeVersion": 1,
      "position": [250, 500]
    },
    {
      "parameters": {
        "url": "http://localhost:8000/api/documents/{{$json[\"documentId\"]}}/analyse/",
        "method": "POST",
        "jsonParameters": false,
        "options": {}
      },
      "credentials": {
        "httpHeaderAuth": {
          "id": "1",
          "name": "ZapSign API Key"
        }
      },
      "name": "Iniciar Análise IA (Django)",
      "type": "n8n-nodes-base.httpRequest",
      "typeVersion": 2,
      "position": [500, 500]
    },
    {
      "parameters": {
        "toEmail": "client@example.com",
        "subject": "Relatório de Insights do Documento",
        "text": "O relatório de análise está pronto. Acesse: http://localhost:8000/dashboard/reports"
      },
      "name": "Enviar E-mail",
      "type": "n8n-nodes-base.emailSend",
      "typeVersion": 1,
      "position": [750, 500]
    }
  ],
  "connections": {
    "Webhook Novo Documento": {
      "main": [
        [
          {
            "node": "Criar Documento na ZapSign",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Webhook Callback ZapSign": {
      "main": [
        [
          {
            "node": "Iniciar Análise IA (Django)",
            "type": "main",
            "index": 0
          }
        ]
      ]
    },
    "Iniciar Análise IA (Django)": {
      "main": [
        [
          {
            "node": "Enviar E-mail",
            "type": "main",
            "index": 0
          }
        ]
      ]
    }
  }
}
```

### 2. Configurar Credenciais

#### ZapSign API Key
1. Acesse o painel da ZapSign sandbox
2. Obtenha sua API key
3. Configure no n8n como "ZapSign API Key"

**Token pré-configurado do projeto:**
```
82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9
```

#### Django API Authentication
Para o endpoint de análise de IA, você precisará de um token JWT:

1. **Registrar usuário:**
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "n8n_user",
    "password": "n8n_password",
    "email": "n8n@example.com"
  }'
```

2. **Obter token:**
```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "n8n_user",
    "password": "n8n_password"
  }'
```

3. **Configurar no n8n:**
   - Use o token retornado no header `Authorization: Bearer {token}`

## 🚀 Como Usar

### Fluxo 1: Novo Documento

1. **Enviar dados para o webhook:**
```bash
curl -X POST http://localhost:5678/webhook/webhook-new-document \
  -H "Content-Type: application/json" \
  -d '{
    "file_url": "https://example.com/document.pdf",
    "signers": [
      {
        "name": "João Silva",
        "email": "joao@example.com"
      }
    ]
  }'
```

2. **O workflow irá:**
   - Criar o documento na ZapSign
   - Retornar o ID do documento criado

### Fluxo 2: Callback da ZapSign

1. **Quando a ZapSign processar o documento, ela enviará um callback:**
```bash
curl -X POST http://localhost:5678/webhook/webhook-zapsign-callback \
  -H "Content-Type: application/json" \
  -d '{
    "documentId": 123,
    "status": "completed",
    "signers": [
      {
        "name": "João Silva",
        "email": "joao@example.com",
        "signed": true
      }
    ]
  }'
```

2. **O workflow irá:**
   - Iniciar análise de IA do documento
   - Enviar e-mail com relatório

## 📊 Endpoints da API

### Análise de IA
- **URL:** `POST /api/documents/{id}/analyse/`
- **Headers:** `Authorization: Bearer {token}`
- **Resposta:**
```json
{
  "success": true,
  "document_id": 123,
  "document_name": "Contrato de Serviços",
  "analysis": {
    "summary": "Resumo da análise...",
    "missing_topics": ["tópico 1", "tópico 2"],
    "insights": ["insight 1", "insight 2"],
    "completed_at": "2024-01-15T10:30:00Z"
  },
  "message": "Análise de IA concluída para o documento 'Contrato de Serviços'"
}
```

### Obter Análise
- **URL:** `GET /api/documents/{id}/analysis/`
- **Headers:** `Authorization: Bearer {token}`
- **Resposta:**
```json
{
  "summary": "Resumo da análise...",
  "missing_topics": ["tópico 1", "tópico 2"],
  "insights": ["insight 1", "insight 2"],
  "completed_at": "2024-01-15T10:30:00Z",
  "has_analysis": true
}
```

## 🔧 Configurações Avançadas

### Personalizar E-mail
Edite o nó "Enviar E-mail" para:
- Alterar destinatário
- Personalizar assunto
- Adicionar conteúdo HTML
- Incluir dados da análise

### Adicionar Validações
Você pode adicionar nós de validação:
- Verificar se o documento existe
- Validar dados de entrada
- Tratar erros de API

### Logs e Monitoramento
Configure logs para:
- Rastrear execuções
- Monitorar erros
- Analisar performance

## 🐛 Troubleshooting

### Erro 401 - Não Autorizado
- Verifique se o token JWT está correto
- Confirme se o token não expirou
- Teste a autenticação manualmente

### Erro 404 - Documento Não Encontrado
- Verifique se o documentId está correto
- Confirme se o documento existe no banco
- Teste o endpoint diretamente

### Erro 500 - Erro Interno
- Verifique os logs do Django
- Confirme se o banco de dados está acessível
- Teste a análise de IA manualmente

### Webhook Não Recebe Dados
- Verifique se o n8n está rodando
- Confirme a URL do webhook
- Teste com curl ou Postman

## 📝 Exemplos de Uso

### Teste Completo do Workflow

1. **Iniciar o sistema:**
```bash
cd ops
docker compose up -d
```

2. **Aguardar inicialização completa**

3. **Testar webhook de novo documento:**
```bash
curl -X POST http://localhost:5678/webhook/webhook-new-document \
  -H "Content-Type: application/json" \
  -d '{
    "file_url": "https://example.com/contract.pdf",
    "signers": [
      {
        "name": "Maria Santos",
        "email": "maria@empresa.com"
      },
      {
        "name": "Pedro Oliveira",
        "email": "pedro@empresa.com"
      }
    ]
  }'
```

4. **Simular callback da ZapSign:**
```bash
curl -X POST http://localhost:5678/webhook/webhook-zapsign-callback \
  -H "Content-Type: application/json" \
  -d '{
    "documentId": 1,
    "status": "completed",
    "signers": [
      {
        "name": "Maria Santos",
        "email": "maria@empresa.com",
        "signed": true
      },
      {
        "name": "Pedro Oliveira",
        "email": "pedro@empresa.com",
        "signed": true
      }
    ]
  }'
```

5. **Verificar resultado:**
   - E-mail enviado com relatório
   - Análise salva no banco de dados
   - Logs do n8n mostram execução

## 🔗 Links Úteis

- **n8n Interface:** http://localhost:5678
- **Django Admin:** http://localhost:8000/admin
- **API Documentation:** http://localhost:8000/api/
- **Frontend:** http://localhost:4200

## 📞 Suporte

Para problemas com a integração n8n:
1. Verifique os logs do n8n
2. Teste os endpoints individualmente
3. Consulte a documentação da API
4. Verifique as credenciais configuradas

