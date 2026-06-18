import re


PERFIS_USUARIO = ["Administrador", "Técnico", "Professor", "Coordenador"]


def separar_adrs(conteudo):
    padrao = r"(## ADR-\d+.*?)(?=\n---|\Z)"

    blocos = re.findall(padrao, conteudo, re.DOTALL)

    adrs = {}
    for block in blocos:
        id_match = re.search(r"## (ADR-\d+)", block)
        titulo_match = re.search(r"## ADR-\d+: (.+)", block)

        contexto_match = re.search(
            r"\*\*Contexto:\*\*\s*(.*?)\s*\*\*Decisão:",
            block,
            re.DOTALL
        )

        decisao_match = re.search(
            r"\*\*Decisão:\*\*\s*(.*?)\s*\*\*Status:",
            block,
            re.DOTALL
        )

        status_match = re.search(
            r"\*\*Status:\*\*\s*(.*)",
            block
        )

        consequencias_match = re.search(
            r"\*\*Consequências:\*\*\s*(.*)",
            block,
            re.DOTALL
        )

        consequencias = []
        if consequencias_match:
            itens = re.findall(r"- (.+)", consequencias_match.group(1))
            consequencias = [item.strip() for item in itens]

        id = id_match.group(1).strip() if id_match else None

        if id:
            adr = {
                "id": id,
                "titulo": titulo_match.group(1).strip() if titulo_match else None,
                "contexto": contexto_match.group(1).strip() if contexto_match else None,
                "decisao": decisao_match.group(1).strip() if decisao_match else None,
                "status": status_match.group(1).strip() if status_match else None,
                "consequencias": consequencias,
            }
            adrs[id] = adr

    return adrs


def carregar_adrs(arquivo):
    carregadas, adrs = False, []

    try:
        with open(arquivo, "r", encoding="utf-8") as a:
            adrs = separar_adrs(a.read())
            carregadas = True

            a.close()
    except Exception as e:
        print(f"erro carregando ADRs: {e}")

    return carregadas, adrs


def verificar_cobertura_perfis(adrs):
    resultados = []

    for id_adr, adr in adrs.items():
        texto_completo = " ".join([
            adr.get("contexto", "") or "",
            adr.get("decisao", "") or "",
            " ".join(adr.get("consequencias", []))
        ]).lower()

        perfis_encontrados = {}
        for perfil in PERFIS_USUARIO:
            perfis_encontrados[perfil] = perfil.lower() in texto_completo

        todos_cobertos = all(perfis_encontrados.values())
        nenhum_coberto = not any(perfis_encontrados.values())

        resultado = {
            "id": adr["id"],
            "titulo": adr["titulo"],
            "perfis": perfis_encontrados,
            "cobertura": "todos" if todos_cobertos else ("nenhum" if nenhum_coberto else "parcial"),
        }

        if not todos_cobertos:
            perfis_ausentes = [p for p, encontrado in perfis_encontrados.items() if not encontrado]
            resultado["perfis_ausentes"] = perfis_ausentes
            resultado["alerta"] = f"ADR {adr['id']} não menciona explicitamente: {', '.join(perfis_ausentes)}"

        resultados.append(resultado)

    resumo = {
        "total_adrs": len(adrs),
        "perfis_analisados": PERFIS_USUARIO,
        "cobertura_por_adr": resultados,
    }

    perfis_sem_cobertura = []
    for perfil in PERFIS_USUARIO:
        mencionado_em = sum(1 for r in resultados if r["perfis"].get(perfil, False))
        if mencionado_em == 0:
            perfis_sem_cobertura.append(perfil)

    if perfis_sem_cobertura:
        resumo["alerta_geral"] = f"Perfis sem menção em nenhuma ADR: {', '.join(perfis_sem_cobertura)}"

    return resumo
