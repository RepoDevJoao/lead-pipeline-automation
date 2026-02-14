# 🚀 Lead Pipeline Automation

Sistema de automação de captura e qualificação de leads, integrando **Python (FastAPI)**, **n8n**, **PostgreSQL** e um formulário HTML.

Projeto desenvolvido como demonstração prática de automação de processos com foco em back-end.

---

## 📌 O problema que resolve

Empresas perdem leads qualificados por falta de processo: o potencial cliente preenche um formulário e fica sem resposta por horas. Esse pipeline automatiza todo o fluxo, desde a captura até o envio automático de e-mail de boas-vindas e o relatório diário para a equipe.

---

## 🏗️ Arquitetura

```
[Formulário HTML]
       ↓
[API Python (FastAPI)]  ──→  qualifica o lead (score)
       ↓
[PostgreSQL]  ──→  persiste dados
       ↓
[n8n Webhook]  ──→  dispara automação
    ↓           ↓
[E-mail        [Atualiza
boas-vindas]    status no banco]
       ↓
[Relatório diário agendado]  ──→  resumo por e-mail às 8h
```

---

## 🧩 Tecnologias

| Tecnologia | Uso |
|---|---|
| **Python 3.11 + FastAPI** | API REST de captura e qualificação |
| **PostgreSQL 15** | Persistência de leads e logs |
| **n8n** | Orquestração dos workflows de automação |
| **Docker + Docker Compose** | Ambiente completo em um comando |
| **HTML + JavaScript** | Formulário de captura |

---

## ⚡ Como rodar

### Pré-requisitos
- [Docker Desktop](https://www.docker.com/products/docker-desktop/) instalado

### Subir o ambiente completo

```bash
git clone https://github.com/seu-usuario/lead-pipeline-automation
cd lead-pipeline-automation
docker-compose up --build
```

Aguarde os containers subirem (~30 segundos) e acesse:

| Serviço | URL |
|---|---|
| Formulário de leads | http://localhost:8000 |
| API (documentação) | http://localhost:8000/docs |
| n8n (interface visual) | http://localhost:5678 |

Login do n8n: `admin`

---

## 📋 Endpoints da API

| Método | Rota | Descrição |
|---|---|---|
| `GET` | `/` | Formulário HTML |
| `POST` | `/leads` | Cria e qualifica um lead |
| `GET` | `/leads` | Lista todos os leads |
| `GET` | `/leads/{id}` | Busca lead por ID |
| `GET` | `/relatorio` | Resumo para relatório diário |
| `GET` | `/health` | Health check |

### Exemplo de cadastro via cURL

```bash
curl -X POST http://localhost:8000/leads \
  -H "Content-Type: application/json" \
  -d '{
    "nome": "João Silva",
    "email": "joao@empresa.com.br",
    "telefone": "11999990000",
    "interesse": "Consultoria financeira",
    "mensagem": "Preciso de ajuda com planejamento financeiro"
  }'
```

---

## 🧠 Lógica de qualificação de leads

O módulo `qualificador.py` pontua cada lead automaticamente:

| Critério | Pontos |
|---|---|
| Interesse em consultoria | +3 |
| Interesse em curso | +2 |
| Interesse genérico | +1 |
| E-mail corporativo | +1 |
| Telefone informado | +1 |
| Mensagem personalizada | +1 |

**Classificação final:**
- 🔴 **Quente**: score ≥ 4 — contato prioritário
- 🟡 **Morno**: score ≥ 2 — nutrir com conteúdo
- 🔵 **Frio**: score < 2 — aguardar

---

## 🔄 Workflows n8n

### Workflow 1 — Boas-vindas (Webhook)
Disparado automaticamente pela API quando um novo lead é cadastrado. Envia e-mail personalizado de boas-vindas.

### Workflow 2 — Relatório Diário (Agendado)
Executa todo dia às 8h. Consulta o banco, gera um resumo dos leads por classificação e envia por e-mail para a equipe.

Os workflows exportados estão em `/n8n/`.

---

## 📁 Estrutura do projeto

```
lead-pipeline-automation/
├── docker-compose.yml       # Orquestra todos os serviços
├── README.md
├── api/
│   ├── Dockerfile
│   ├── requirements.txt
│   ├── main.py              # API FastAPI
│   ├── qualificador.py      # Lógica de pontuação
│   └── form.html            # Formulário de captura
├── database/
│   └── init.sql             # Criação das tabelas + dados de exemplo
└── n8n/
    ├── workflow_boas_vindas.json         # Workflows exportados
    ├── workflow_relatorio_diario.json         # Workflows exportados
    └── README.md
```

---

## 🔮 Próximos passos (melhorias planejadas)

- [ ] Deploy na GCP com Cloud Functions para o processamento Python
- [ ] Dashboard simples para visualização dos leads em tempo real
- [ ] Integração com CRM via n8n
- [ ] Testes automatizados com pytest