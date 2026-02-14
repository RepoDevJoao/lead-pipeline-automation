# Workflows n8n

Esta pasta contém os workflows exportados do n8n.

## workflow.json

Os arquivos serão gerados após configurar o n8n pela interface.
Para importar: n8n > Menu > Import Workflow > selecione o arquivo.

## Fluxos implementados

### 1. Ingestão de Lead (Webhook)
- Trigger: POST /webhook/novo-lead (chamado pela API)
- Etapas: recebe dados → envia e-mail de boas-vindas → marca lead como processado

### 2. Relatório Diário (Agendado)
- Trigger: Todo dia às 8h
- Etapas: consulta API /relatorio → formata resumo → envia e-mail