"""
Lead Pipeline Automation - API Principal
FastAPI + PostgreSQL + integração com n8n via webhook
"""

import os
import httpx
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
from sqlalchemy import create_engine, text
from typing import Optional
from qualificador import qualificar_lead

# ─── Configuração ────────────────────────────────────────────────────────────

DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://leads_user:leads_pass@localhost:5435/leads_db")
N8N_WEBHOOK_URL = os.getenv("N8N_WEBHOOK_URL", "http://n8n:5678/webhook/novo-lead")

engine = create_engine(DATABASE_URL)

app = FastAPI(
    title="Lead Pipeline Automation",
    description="API para captura, qualificação e automação de leads",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ─── Schemas ─────────────────────────────────────────────────────────────────

class LeadInput(BaseModel):
    nome: str
    email: str
    telefone: Optional[str] = None
    interesse: str  # 'consultoria', 'curso', 'informacao'
    mensagem: Optional[str] = None

class LeadResponse(BaseModel):
    id: int
    nome: str
    email: str
    score: int
    classificacao: str
    mensagem: str

# ─── Rotas ───────────────────────────────────────────────────────────────────

@app.get("/", response_class=HTMLResponse)
async def formulario():
    """Serve o formulário HTML de captura de leads."""
    with open("form.html", "r", encoding="utf-8") as f:
        return f.read()


@app.post("/leads", response_model=LeadResponse)
async def criar_lead(lead: LeadInput):
    """
    Recebe um lead do formulário, qualifica e salva no banco.
    Em seguida, dispara o webhook do n8n para automação.
    """
    # 1. Qualificar o lead
    qualificacao = qualificar_lead(lead.dict())

    # 2. Salvar no PostgreSQL
    try:
        with engine.connect() as conn:
            result = conn.execute(
                text("""
                    INSERT INTO leads (nome, email, telefone, interesse, mensagem, score, classificacao)
                    VALUES (:nome, :email, :telefone, :interesse, :mensagem, :score, :classificacao)
                    RETURNING id
                """),
                {
                    "nome": lead.nome,
                    "email": lead.email,
                    "telefone": lead.telefone,
                    "interesse": lead.interesse,
                    "mensagem": lead.mensagem,
                    "score": qualificacao["score"],
                    "classificacao": qualificacao["classificacao"],
                }
            )
            lead_id = result.fetchone()[0]
            conn.commit()
    except Exception as e:
        if "unique" in str(e).lower() or "duplicate" in str(e).lower():
            raise HTTPException(status_code=409, detail="Este e-mail já está cadastrado.")
        raise HTTPException(status_code=500, detail="Erro ao salvar lead. Tente novamente.")

    # 3. Disparar webhook do n8n
    # Payload FLAT para acesso direto no n8n: $json.email, $json.nome
    payload = {
        "lead_id": lead_id,
        "nome": lead.nome,
        "email": lead.email,
        "telefone": lead.telefone,
        "interesse": lead.interesse,
        "score": qualificacao["score"],
        "classificacao": qualificacao["classificacao"],
    }
    try:
        async with httpx.AsyncClient(timeout=5.0) as client:
            await client.post(N8N_WEBHOOK_URL, json=payload)
    except Exception:
        pass

    return LeadResponse(
        id=lead_id,
        nome=lead.nome,
        email=lead.email,
        score=qualificacao["score"],
        classificacao=qualificacao["classificacao"],
        mensagem=f"Lead '{qualificacao['classificacao']}' cadastrado com sucesso!"
    )


@app.get("/leads")
async def listar_leads(classificacao: Optional[str] = None):
    """Lista todos os leads, com filtro opcional por classificação."""
    with engine.connect() as conn:
        if classificacao:
            result = conn.execute(
                text("SELECT * FROM leads WHERE classificacao = :c ORDER BY data_cadastro DESC"),
                {"c": classificacao}
            )
        else:
            result = conn.execute(
                text("SELECT * FROM leads ORDER BY data_cadastro DESC")
            )
        leads = [dict(row._mapping) for row in result.fetchall()]
    return {"total": len(leads), "leads": leads}


@app.get("/leads/{lead_id}")
async def buscar_lead(lead_id: int):
    """Busca um lead específico por ID."""
    with engine.connect() as conn:
        result = conn.execute(
            text("SELECT * FROM leads WHERE id = :id"),
            {"id": lead_id}
        )
        row = result.fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Lead não encontrado")
    return dict(row._mapping)


@app.get("/relatorio")
async def relatorio_resumo():
    """Retorna um resumo dos leads — usado pelo n8n para relatório diário."""
    with engine.connect() as conn:
        result = conn.execute(text("""
            SELECT
                COUNT(*) as total,
                COUNT(*) FILTER (WHERE classificacao = 'quente') as quentes,
                COUNT(*) FILTER (WHERE classificacao = 'morno') as mornos,
                COUNT(*) FILTER (WHERE classificacao = 'frio') as frios,
                COUNT(*) FILTER (WHERE DATE(data_cadastro) = CURRENT_DATE) as hoje
            FROM leads
        """))
        dados = dict(result.fetchone()._mapping)
    return dados


@app.get("/health")
async def health():
    """Endpoint de health check."""
    return {"status": "ok", "service": "lead-pipeline-api"}