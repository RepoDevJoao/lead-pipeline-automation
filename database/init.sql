-- Cria banco separado para o n8n (internamente)
-- O PostgreSQL principal (leads_db) é criado automaticamente pelo Docker

-- Tabela principal de leads
CREATE TABLE IF NOT EXISTS leads (
    id SERIAL PRIMARY KEY,
    nome VARCHAR(100) NOT NULL,
    email VARCHAR(150) NOT NULL UNIQUE,
    telefone VARCHAR(20),
    interesse VARCHAR(50) NOT NULL,  -- ex: 'consultoria', 'curso', 'informacao'
    mensagem TEXT,
    score INTEGER DEFAULT 0,
    classificacao VARCHAR(20) DEFAULT 'novo',  -- 'quente', 'morno', 'frio'
    data_cadastro TIMESTAMP DEFAULT NOW(),
    processado BOOLEAN DEFAULT FALSE
);

-- Tabela de log de e-mails enviados pelo n8n
CREATE TABLE IF NOT EXISTS email_logs (
    id SERIAL PRIMARY KEY,
    lead_id INTEGER REFERENCES leads(id),
    tipo VARCHAR(50) NOT NULL,  -- 'boas_vindas', 'relatorio'
    enviado_em TIMESTAMP DEFAULT NOW(),
    status VARCHAR(20) DEFAULT 'enviado'
);

-- Tabela de relatórios diários
CREATE TABLE IF NOT EXISTS relatorios_diarios (
    id SERIAL PRIMARY KEY,
    data_referencia DATE NOT NULL UNIQUE,
    total_leads INTEGER DEFAULT 0,
    leads_quentes INTEGER DEFAULT 0,
    leads_mornos INTEGER DEFAULT 0,
    leads_frios INTEGER DEFAULT 0,
    gerado_em TIMESTAMP DEFAULT NOW()
);

-- Dados de exemplo para demonstração
INSERT INTO leads (nome, email, telefone, interesse, mensagem, score, classificacao, processado)
VALUES
    ('Ana Souza', 'ana.souza@email.com', '11999990001', 'consultoria', 'Preciso de ajuda para organizar minhas finanças', 4, 'quente', TRUE),
    ('Bruno Lima', 'bruno.lima@gmail.com', '21988880002', 'curso', 'Quero aprender a investir', 3, 'quente', TRUE),
    ('Carla Mendes', 'carla@empresa.com.br', '31977770003', 'consultoria', NULL, 3, 'quente', TRUE),
    ('Diego Rocha', 'diego.rocha@outlook.com', NULL, 'informacao', 'Só quero saber mais', 1, 'frio', FALSE),
    ('Elena Castro', 'elena@negocio.com', '11966660005', 'consultoria', 'Tenho uma empresa e preciso de planejamento', 5, 'quente', FALSE);