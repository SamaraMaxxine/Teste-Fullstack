# Guia passo a passo – Desafio ZapSign

Este guia foi pensado para quem **não usou o ChatGPT**. Ele descreve a execução do desafio do zero até a entrega.

## 1) O que será entregue
- Backend Django/DRF com PostgreSQL;
- CRUD de Company, Document, Signer;
- Integração com a **ZapSign (sandbox)** para criar documentos e salvar `open_id` e `token` retornados;
- Análise com IA (resumo, tópicos faltantes, insights) após salvar o documento;
- Endpoints REST autenticados para automações (ex.: n8n);
- Testes automatizados (Pytest) e esqueleto de testes no frontend;
- Docker Compose para subir tudo rapidamente;
- README com instruções.

## 2) Pré-requisitos
- Docker + Docker Compose.
- Conta no sandbox da ZapSign e **API Token**: https://sandbox.app.zapsign.com.br/

## 3) Como rodar (Docker)
1. Baixe o projeto e entre na pasta `ops`.
2. Execute: `docker compose up --build`.
3. API disponível em `http://localhost:8000/api/`.
4. Banco de dados PostgreSQL exposto em `localhost:5432` (usuário, senha, nome: `zapsign`).

## 4) Configurações iniciais
1. Crie um usuário admin (opcional) e registre ao menos **uma Company** com o `api_token` da ZapSign.
2. O token pode ser usado pelo backend para enviar documentos à ZapSign.

## 5) Fluxo de criação de documento
1. Faça `POST /api/documents/` com JSON contendo `name` e `company` (id).
2. O backend chama a ZapSign (sandbox) e recebe `open_id`, `token` e `status`.
3. Esses campos são salvos no banco automaticamente.
4. Para ver a análise com IA: `GET /api/documents/{id}/analysis/`.
5. Para reprocessar a análise: `POST /api/documents/{id}/reanalisar/`.

## 6) Estrutura do backend
- App `signatures` com modelos:
  - `Company(name, api_token, timestamps)`
  - `Document(company, name, status, open_id, token, created_by, external_id, timestamps, analysis_*)`
  - `Signer(document, name, email, status, token, external_id)`
- Serviço `ZapSignClient` para integrar com a API.
- Serviço `Analyser` para gerar resumo/tópicos/insights (placeholder).
- Teste de API de exemplo usando Pytest com monkeypatch.

## 7) Frontend (Angular)
- Inclui serviços e componentes básicos:
  - `DocumentsService` (list, create, delete, reanalisar, analysis);
  - `DocumentsComponent` (lista e atualização dinâmica);
  - `CreateDocumentComponent` (formulário reativo com nome, PDF e signatário).
- Para rodar, inicialize um projeto Angular na pasta `frontend` (ex.: `ng new`), mova os arquivos e registre os componentes e rotas.

## 8) n8n (opcional)
- O `docker-compose` sobe um `n8n` básico em `http://localhost:5678`.
- Crie um **Webhook** que chame `POST /api/documents/` e `POST /api/documents/{id}/reanalisar/` com seu token.

## 9) Testes
- Backend: `cd backend && pytest -q`.
- Frontend: configurar Jest conforme `package.json` e criar testes de componentes.

## 10) Segurança e boas práticas
- Use Token/JWT no DRF e injete no frontend via interceptor.
- Valide e sanitize entradas (email, URL de PDF).
- Implemente timeouts/retries nas chamadas à ZapSign.
- Versione sem segredos (use `.env`).

## 11) Entrega
- Gere um repositório público/privado com esse conteúdo.
- Inclua instruções no README e exemplos de requisições (curl/Insomnia).
- Opcional: exporte seu workflow do n8n como JSON na pasta `docs/`.
