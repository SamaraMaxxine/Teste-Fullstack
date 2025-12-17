-- Schema PostgreSQL para Sistema de Documentos
-- Adaptado do schema MySQL fornecido

-- Criar banco de dados (executar como superuser)
-- CREATE DATABASE SistemaDocumentos;
-- \c SistemaDocumentos;

-- Tabela: Empresa
CREATE TABLE IF NOT EXISTS signatures_empresa (
    id SERIAL PRIMARY KEY,
    name VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    "apiToken" VARCHAR(255)
);

-- Tabela: Documento
CREATE TABLE IF NOT EXISTS signatures_documento (
    id SERIAL PRIMARY KEY,
    "openID" INTEGER,
    token VARCHAR(255) NOT NULL,
    name VARCHAR(255) NOT NULL,
    status VARCHAR(100),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    created_by VARCHAR(255),
    company_id INTEGER NOT NULL,
    "externalID" VARCHAR(255),
    
    -- Campos adicionais para funcionalidade do sistema
    pdf_url TEXT,
    pdf_file VARCHAR(100),
    
    -- Campos de análise de IA
    analysis_summary TEXT,
    analysis_missing_topics JSONB,
    analysis_insights JSONB,
    analysis_completed_at TIMESTAMP WITH TIME ZONE,

    FOREIGN KEY (company_id) REFERENCES signatures_empresa(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Tabela: Signatario
CREATE TABLE IF NOT EXISTS signatures_signatario (
    id SERIAL PRIMARY KEY,
    token VARCHAR(255) NOT NULL,
    status VARCHAR(100),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255),
    "externalID" VARCHAR(255),
    documento_id INTEGER NOT NULL,

    FOREIGN KEY (documento_id) REFERENCES signatures_documento(id)
        ON DELETE CASCADE
        ON UPDATE CASCADE
);

-- Índices para melhor performance
CREATE INDEX IF NOT EXISTS idx_empresa_name ON signatures_empresa(name);
CREATE INDEX IF NOT EXISTS idx_documento_company ON signatures_documento(company_id);
CREATE INDEX IF NOT EXISTS idx_documento_status ON signatures_documento(status);
CREATE INDEX IF NOT EXISTS idx_documento_created_at ON signatures_documento(created_at);
CREATE INDEX IF NOT EXISTS idx_signatario_documento ON signatures_signatario(documento_id);
CREATE INDEX IF NOT EXISTS idx_signatario_email ON signatures_signatario(email);

-- Trigger para atualizar last_updated_at automaticamente
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Aplicar trigger nas tabelas
DROP TRIGGER IF EXISTS update_empresa_updated_at ON signatures_empresa;
CREATE TRIGGER update_empresa_updated_at
    BEFORE UPDATE ON signatures_empresa
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_documento_updated_at ON signatures_documento;
CREATE TRIGGER update_documento_updated_at
    BEFORE UPDATE ON signatures_documento
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Inserir dados de exemplo
INSERT INTO signatures_empresa (name, "apiToken") 
VALUES ('Empresa Padrão', '82f65ffa-34b7-4041-a5fa-19f7b4cdea0bdc5561cd-505d-4d7f-94b7-1bf4beb32ac9')
ON CONFLICT DO NOTHING;

-- Comentários nas tabelas
COMMENT ON TABLE signatures_empresa IS 'Tabela de empresas do sistema';
COMMENT ON TABLE signatures_documento IS 'Tabela de documentos com integração ZapSign';
COMMENT ON TABLE signatures_signatario IS 'Tabela de signatários dos documentos';

-- Comentários nas colunas principais
COMMENT ON COLUMN signatures_empresa."apiToken" IS 'Token da API ZapSign para a empresa';
COMMENT ON COLUMN signatures_documento."openID" IS 'ID do documento na ZapSign';
COMMENT ON COLUMN signatures_documento.token IS 'Token do documento na ZapSign';
COMMENT ON COLUMN signatures_documento."externalID" IS 'ID externo do documento';
COMMENT ON COLUMN signatures_signatario."externalID" IS 'ID externo do signatário na ZapSign';


