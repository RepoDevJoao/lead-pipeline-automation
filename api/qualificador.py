"""
Módulo de qualificação de leads.
Aplica regras de negócio para pontuar e classificar cada lead.
"""


def qualificar_lead(dados: dict) -> dict:
    """
    Recebe os dados brutos de um lead e retorna score + classificação.

    Regras de pontuação:
    - Interesse em consultoria: +3 pontos (maior intenção de compra)
    - Interesse em curso: +2 pontos
    - Interesse genérico (informação): +1 ponto
    - E-mail corporativo (.com.br, .net, empresa): +1 ponto
    - Telefone informado: +1 ponto
    - Mensagem personalizada: +1 ponto

    Classificação final:
    - score >= 4: quente
    - score >= 2: morno
    - score < 2:  frio
    """
    score = 0

    # Pontuação por tipo de interesse
    interesse = dados.get("interesse", "").lower()
    if interesse == "consultoria":
        score += 3
    elif interesse == "curso":
        score += 2
    else:
        score += 1

    # E-mail corporativo vale mais
    email = dados.get("email", "").lower()
    dominios_corporativos = [".com.br", ".net.br", ".org.br", ".empresa", ".negocio"]
    dominios_pessoais = ["gmail.com", "hotmail.com", "yahoo.com", "outlook.com"]
    if any(d in email for d in dominios_corporativos):
        score += 1
    elif not any(d in email for d in dominios_pessoais):
        score += 1  # domínio desconhecido mas não pessoal = possivelmente corporativo

    # Telefone informado = lead mais engajado
    if dados.get("telefone"):
        score += 1

    # Mensagem personalizada = maior intenção
    if dados.get("mensagem") and len(dados["mensagem"]) > 10:
        score += 1

    # Classificação baseada no score total
    if score >= 4:
        classificacao = "quente"
    elif score >= 2:
        classificacao = "morno"
    else:
        classificacao = "frio"

    return {
        "score": score,
        "classificacao": classificacao,
        "detalhes": {
            "interesse": interesse,
            "tem_telefone": bool(dados.get("telefone")),
            "tem_mensagem": bool(dados.get("mensagem")),
            "email": email,
        }
    }