"""Núcleo do ARA 579 Relações Públicas — imprensa, reputação e crise.

Tudo local e determinístico, só com dados que o usuário registra: nenhum
veículo é consultado, nenhuma menção é buscada na rede e nenhum e-mail é
enviado. O agente organiza releases (com fluxo de status), contatos de
imprensa, menções já registradas (com tom) e o checklist de crise, e
calcula indicadores simples e auditáveis a partir desses registros.
"""
import json
from datetime import date, timedelta

VERSAO = "1.0.0"
HOJE_DEMO = date(2026, 12, 15)

STATUS_RELEASE = ("rascunho", "revisao", "aprovado", "enviado", "publicado")
# Transições permitidas: avançar um passo, ou voltar para revisão.
TRANSICOES = {
    "rascunho": ("revisao",),
    "revisao": ("rascunho", "aprovado"),
    "aprovado": ("revisao", "enviado"),
    "enviado": ("publicado",),
    "publicado": (),
}
TONS = ("positivo", "neutro", "negativo")
PESO_TOM = {"positivo": 1.0, "neutro": 0.5, "negativo": 0.0}


class ErroImprensa(ValueError):
    pass


def _data(valor):
    if isinstance(valor, date):
        return valor
    try:
        return date.fromisoformat(str(valor))
    except ValueError:
        raise ErroImprensa(f"data inválida (esperado AAAA-MM-DD): {valor!r}")


def _texto(valor, campo):
    texto = str(valor or "").strip()
    if not texto:
        raise ErroImprensa(f"campo obrigatório vazio: {campo}")
    return texto


def novo_release(titulo, porta_voz, data_alvo, editoria="geral"):
    return {
        "titulo": _texto(titulo, "titulo"),
        "porta_voz": _texto(porta_voz, "porta_voz"),
        "editoria": _texto(editoria, "editoria"),
        "data_alvo": _data(data_alvo).isoformat(),
        "status": "rascunho",
    }


def avancar_status(release, novo_status):
    """Devolve cópia do release no novo status, se a transição for válida."""
    atual = release.get("status")
    if atual not in TRANSICOES:
        raise ErroImprensa(f"status desconhecido: {atual!r}")
    if novo_status not in STATUS_RELEASE:
        raise ErroImprensa(f"status desconhecido: {novo_status!r}")
    if novo_status not in TRANSICOES[atual]:
        permitidos = ", ".join(TRANSICOES[atual]) or "nenhum (fluxo encerrado)"
        raise ErroImprensa(
            f"transição inválida: {atual} → {novo_status} "
            f"(permitido a partir de {atual}: {permitidos})")
    novo = dict(release)
    novo["status"] = novo_status
    return novo


def resumo_releases(releases, hoje=HOJE_DEMO):
    hoje = _data(hoje)
    por_status = {s: 0 for s in STATUS_RELEASE}
    atrasados, prontos = [], []
    for r in releases:
        status = r.get("status")
        if status not in por_status:
            raise ErroImprensa(f"status desconhecido: {status!r}")
        por_status[status] += 1
        if status == "aprovado":
            prontos.append(r["titulo"])
        if status not in ("enviado", "publicado") and _data(r["data_alvo"]) < hoje:
            atrasados.append({"titulo": r["titulo"], "status": status,
                              "data_alvo": r["data_alvo"],
                              "dias_atraso": (hoje - _data(r["data_alvo"])).days})
    return {"total": len(releases), "por_status": por_status,
            "prontos_para_envio": prontos,
            "atrasados": sorted(atrasados, key=lambda a: -a["dias_atraso"])}


def _validar_mencao(m):
    if m.get("tom") not in TONS:
        raise ErroImprensa(f"tom inválido (positivo/neutro/negativo): {m.get('tom')!r}")
    alcance = int(m.get("alcance_estimado", 0))
    if alcance < 0:
        raise ErroImprensa("alcance_estimado não pode ser negativo")
    _data(m["data"])
    return alcance


def pontuacao_reputacao(mencoes):
    """Índice 0–100: média do peso do tom, ponderada pelo alcance estimado.

    Positivo vale 1, neutro 0,5 e negativo 0. Menção sem alcance registrado
    pesa 1 (conta, mas não domina). Sem menções, o índice é None — não
    inventamos reputação sem registro.
    """
    if not mencoes:
        return None
    soma = peso_total = 0.0
    for m in mencoes:
        peso = max(1, _validar_mencao(m))
        soma += PESO_TOM[m["tom"]] * peso
        peso_total += peso
    return round(100 * soma / peso_total, 1)


def resumo_mencoes(mencoes, hoje=HOJE_DEMO, dias=7):
    hoje = _data(hoje)
    por_tom = {t: 0 for t in TONS}
    alcance_por_tom = {t: 0 for t in TONS}
    por_veiculo = {}
    for m in mencoes:
        alcance = _validar_mencao(m)
        por_tom[m["tom"]] += 1
        alcance_por_tom[m["tom"]] += alcance
        v = por_veiculo.setdefault(m["veiculo"], {"veiculo": m["veiculo"],
                                                  "mencoes": 0, "negativas": 0})
        v["mencoes"] += 1
        v["negativas"] += 1 if m["tom"] == "negativo" else 0
    serie = []
    for i in range(dias - 1, -1, -1):
        dia = hoje - timedelta(days=i)
        do_dia = [m for m in mencoes if _data(m["data"]) == dia]
        serie.append({
            "data": dia.isoformat(),
            "positivo": sum(1 for m in do_dia if m["tom"] == "positivo"),
            "neutro": sum(1 for m in do_dia if m["tom"] == "neutro"),
            "negativo": sum(1 for m in do_dia if m["tom"] == "negativo"),
        })
    return {
        "total": len(mencoes), "por_tom": por_tom,
        "alcance_por_tom": alcance_por_tom,
        "alcance_total_estimado": sum(alcance_por_tom.values()),
        "indice_reputacao": pontuacao_reputacao(mencoes),
        "veiculos": sorted(por_veiculo.values(),
                           key=lambda v: (-v["mencoes"], v["veiculo"])),
        "serie_diaria": serie,
    }


def contatos_prioritarios(contatos, hoje=HOJE_DEMO, limite=5):
    """Quem merece contato primeiro: relacionamento forte e silêncio longo.

    Prioridade = relacionamento (1–5) × 10 + dias sem contato (teto 60).
    """
    hoje = _data(hoje)
    ordenados = []
    for c in contatos:
        rel = int(c.get("relacionamento", 0))
        if not 1 <= rel <= 5:
            raise ErroImprensa("relacionamento precisa ser de 1 a 5")
        dias = max(0, (hoje - _data(c["ultimo_contato"])).days)
        ordenados.append({
            "nome": c["nome"], "veiculo": c["veiculo"],
            "editoria": c.get("editoria", "geral"),
            "relacionamento": rel, "dias_sem_contato": dias,
            "prioridade": rel * 10 + min(dias, 60),
        })
    ordenados.sort(key=lambda c: (-c["prioridade"], c["nome"]))
    return ordenados[:limite]


def avaliar_crise(checklist, severidade="media"):
    """Prontidão do checklist de crise: % feito e pendências críticas.

    Item: {tarefa, feito, critico, responsavel, prazo_horas}. A leitura é
    uma regra simples e declarada — não é consultoria de crise.
    """
    if severidade not in ("baixa", "media", "alta"):
        raise ErroImprensa("severidade precisa ser baixa, media ou alta")
    if not checklist:
        raise ErroImprensa("checklist de crise vazio")
    feitos = [i for i in checklist if i.get("feito")]
    pendentes = [i for i in checklist if not i.get("feito")]
    criticos_pendentes = [i["tarefa"] for i in pendentes if i.get("critico")]
    pct = round(100 * len(feitos) / len(checklist))
    if criticos_pendentes:
        nivel = "critico"
        leitura = ("Há item crítico pendente: resolva antes de qualquer "
                   "pronunciamento novo.")
    elif pct == 100:
        nivel = "pronto"
        leitura = "Checklist completo: registre o que foi feito e monitore."
    elif pct >= 70:
        nivel = "quase"
        leitura = "Falta pouco: feche os itens restantes e confirme o porta-voz."
    else:
        nivel = "em_andamento"
        leitura = "Menos de 70% feito: priorize os itens de menor prazo."
    return {
        "severidade": severidade, "total_itens": len(checklist),
        "feitos": len(feitos), "percentual_feito": pct, "nivel": nivel,
        "criticos_pendentes": criticos_pendentes,
        "pendentes": [{"tarefa": i["tarefa"],
                       "responsavel": i.get("responsavel", ""),
                       "prazo_horas": i.get("prazo_horas"),
                       "critico": bool(i.get("critico"))}
                      for i in sorted(pendentes,
                                      key=lambda i: (i.get("prazo_horas") is None,
                                                     i.get("prazo_horas") or 0))],
        "leitura": leitura,
    }


def analisar(dados, hoje=HOJE_DEMO):
    """Painel completo a partir de {releases, contatos, mencoes, crise}."""
    hoje = _data(hoje)
    crise = dados.get("crise") or {}
    return {
        "data_referencia": hoje.isoformat(),
        "releases": resumo_releases(dados.get("releases") or [], hoje),
        "mencoes": resumo_mencoes(dados.get("mencoes") or [], hoje),
        "contatos_prioritarios": contatos_prioritarios(
            dados.get("contatos") or [], hoje),
        "crise": avaliar_crise(crise.get("checklist") or [],
                               crise.get("severidade", "media")),
    }


def dados_demo():
    """Dados 100% fictícios (veículos e pessoas inventados), data fixa."""
    return {
        "releases": [
            {"titulo": "Nova unidade de atendimento abre em janeiro",
             "porta_voz": "Marina Exemplo", "editoria": "cidades",
             "data_alvo": "2026-12-18", "status": "aprovado"},
            {"titulo": "Programa de bolsas recebe inscrições",
             "porta_voz": "Marina Exemplo", "editoria": "educação",
             "data_alvo": "2026-12-16", "status": "revisao"},
            {"titulo": "Relatório anual de transparência",
             "porta_voz": "Paulo Fictício", "editoria": "economia",
             "data_alvo": "2026-12-10", "status": "rascunho"},
            {"titulo": "Parceria com biblioteca municipal",
             "porta_voz": "Paulo Fictício", "editoria": "cultura",
             "data_alvo": "2026-12-12", "status": "publicado"},
            {"titulo": "Mutirão de atendimento no sábado",
             "porta_voz": "Marina Exemplo", "editoria": "cidades",
             "data_alvo": "2026-12-14", "status": "enviado"},
        ],
        "contatos": [
            {"nome": "Lúcia Repórter (fictícia)", "veiculo": "Jornal da Praça (fictício)",
             "editoria": "cidades", "email": "lucia@exemplo.invalid",
             "relacionamento": 5, "ultimo_contato": "2026-11-20"},
            {"nome": "Rui Colunista (fictício)", "veiculo": "Rádio Bairro (fictícia)",
             "editoria": "cultura", "email": "rui@exemplo.invalid",
             "relacionamento": 3, "ultimo_contato": "2026-12-12"},
            {"nome": "Ana Editora (fictícia)", "veiculo": "Portal Vale (fictício)",
             "editoria": "economia", "email": "ana@exemplo.invalid",
             "relacionamento": 4, "ultimo_contato": "2026-12-01"},
            {"nome": "Tomás Produtor (fictício)", "veiculo": "TV Serrana (fictícia)",
             "editoria": "educação", "email": "tomas@exemplo.invalid",
             "relacionamento": 2, "ultimo_contato": "2026-10-30"},
        ],
        "mencoes": [
            {"veiculo": "Jornal da Praça (fictício)", "data": "2026-12-09",
             "tom": "positivo", "alcance_estimado": 12000,
             "titulo": "Biblioteca ganha parceira nova"},
            {"veiculo": "Portal Vale (fictício)", "data": "2026-12-10",
             "tom": "neutro", "alcance_estimado": 8000,
             "titulo": "Inscrições de bolsas abrem na segunda"},
            {"veiculo": "Rádio Bairro (fictícia)", "data": "2026-12-11",
             "tom": "positivo", "alcance_estimado": 5000,
             "titulo": "Mutirão atende moradores do centro"},
            {"veiculo": "TV Serrana (fictícia)", "data": "2026-12-12",
             "tom": "negativo", "alcance_estimado": 20000,
             "titulo": "Fila grande no primeiro dia de inscrições"},
            {"veiculo": "Jornal da Praça (fictício)", "data": "2026-12-13",
             "tom": "neutro", "alcance_estimado": 9000,
             "titulo": "Nova unidade deve abrir em janeiro"},
            {"veiculo": "Portal Vale (fictício)", "data": "2026-12-14",
             "tom": "positivo", "alcance_estimado": 15000,
             "titulo": "Atendimento de sábado é elogiado"},
            {"veiculo": "Rádio Bairro (fictícia)", "data": "2026-12-15",
             "tom": "positivo", "alcance_estimado": 6000,
             "titulo": "Porta-voz explica prazos das bolsas"},
            {"veiculo": "TV Serrana (fictícia)", "data": "2026-12-15",
             "tom": "neutro", "alcance_estimado": 11000,
             "titulo": "Relatório anual sai na próxima semana"},
        ],
        "crise": {
            "severidade": "media",
            "checklist": [
                {"tarefa": "Confirmar fatos com a área responsável",
                 "feito": True, "critico": True,
                 "responsavel": "Marina Exemplo", "prazo_horas": 1},
                {"tarefa": "Definir porta-voz único",
                 "feito": True, "critico": True,
                 "responsavel": "Marina Exemplo", "prazo_horas": 2},
                {"tarefa": "Publicar nota oficial no canal próprio",
                 "feito": False, "critico": True,
                 "responsavel": "Paulo Fictício", "prazo_horas": 4},
                {"tarefa": "Responder veículos que já procuraram",
                 "feito": False, "critico": False,
                 "responsavel": "Marina Exemplo", "prazo_horas": 6},
                {"tarefa": "Registrar menções e tom a cada hora",
                 "feito": True, "critico": False,
                 "responsavel": "Equipe fictícia", "prazo_horas": 8},
                {"tarefa": "Revisar perguntas e respostas prováveis",
                 "feito": False, "critico": False,
                 "responsavel": "Paulo Fictício", "prazo_horas": 12},
            ],
        },
    }


def demo():
    painel = analisar(dados_demo(), HOJE_DEMO)
    return {
        "agente": "ARA 579 Relações Públicas",
        "descricao": "ARA 579 · Relações Públicas — imprensa, reputação e "
                     "gestão de crise (família ARA 5xx)",
        "data_referencia": HOJE_DEMO.isoformat(),
        "aviso": "dados fictícios; nada é buscado nem enviado pela rede",
        "painel": painel,
    }


def grafico_svg(mencoes=None):
    """SVG determinístico: menções por dia empilhadas por tom (7 dias)."""
    if mencoes is None:
        mencoes = dados_demo()["mencoes"]
    serie = resumo_mencoes(mencoes, HOJE_DEMO)["serie_diaria"]
    indice = pontuacao_reputacao(mencoes)
    cores = {"positivo": "#2e7d5b", "neutro": "#c9a227", "negativo": "#b23a2e"}
    largura, altura, base, topo = 760, 420, 350, 70
    maximo = max(1, max(s["positivo"] + s["neutro"] + s["negativo"]
                        for s in serie))
    passo = (largura - 120) / len(serie)
    partes = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{largura}" '
        f'height="{altura}" viewBox="0 0 {largura} {altura}">',
        f'<rect width="{largura}" height="{altura}" fill="#14243e"/>',
        '<text x="380" y="36" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="22" fill="#f6f1e5">Menções registradas por tom — 7 dias</text>',
        f'<text x="380" y="58" text-anchor="middle" font-family="Georgia,serif" '
        f'font-size="14" fill="#d8cfae">índice de reputação (ponderado pelo '
        f'alcance): {indice}</text>',
    ]
    for i, dia in enumerate(serie):
        x = 70 + i * passo
        y = base
        for tom in ("positivo", "neutro", "negativo"):
            n = dia[tom]
            if n:
                h = (base - topo) * n / maximo
                y -= h
                partes.append(
                    f'<rect x="{x:.1f}" y="{y:.1f}" width="{passo - 18:.1f}" '
                    f'height="{h:.1f}" fill="{cores[tom]}"/>')
                partes.append(
                    f'<text x="{x + (passo - 18) / 2:.1f}" y="{y + h / 2 + 5:.1f}" '
                    f'text-anchor="middle" font-size="14" fill="#ffffff">{n}</text>')
        partes.append(
            f'<text x="{x + (passo - 18) / 2:.1f}" y="{base + 22}" '
            f'text-anchor="middle" font-size="13" fill="#f6f1e5">'
            f'{dia["data"][8:10]}/{dia["data"][5:7]}</text>')
    partes.append(f'<line x1="60" y1="{base}" x2="{largura - 40}" y2="{base}" '
                  'stroke="#f6f1e5" stroke-width="2"/>')
    lx = 190
    for tom in ("positivo", "neutro", "negativo"):
        partes.append(f'<rect x="{lx}" y="388" width="16" height="16" '
                      f'fill="{cores[tom]}"/>')
        partes.append(f'<text x="{lx + 22}" y="401" font-size="14" '
                      f'fill="#f6f1e5">{tom}</text>')
        lx += 140
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def carregar_json(caminho):
    with open(caminho, encoding="utf-8") as arq:
        return json.load(arq)
