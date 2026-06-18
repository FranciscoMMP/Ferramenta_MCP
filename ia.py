from openai import OpenAI
import json

from dotenv import load_dotenv
import os
import re

MODEL = "gemini-2.5-flash"


def conectar_openia(key):
    client = OpenAI(
        api_key=key,
        base_url="https://generativelanguage.googleapis.com/v1beta/openai/"
    )

    return client


def ia_cenarios_concorrencia(connection, adr):
    prompt = f"""
    Você é um arquiteto de software especialista em sistemas de gestão de laboratórios acadêmicos.

    Tarefa:
    Analise a seguinte decisão arquitetural (ADR) do sistema LabIF e gere cenários realistas
    de uso concorrente que exercitam essa decisão, identificando possíveis condições de corrida,
    conflitos de acesso ou sobrecarga operacional.

    ADR analisada:
    - ID: {adr['id']}
    - Título: {adr['titulo']}
    - Contexto: {adr['contexto']}
    - Decisão: {adr['decisao']}
    - Consequências: {', '.join(adr.get('consequencias', []))}

    Instruções:
    - Gere exatamente 3 cenários de concorrência realistas e específicos para o sistema LabIF
    - Para cada cenário, descreva: (i) a situação concreta de uso simultâneo, (ii) o problema
      potencial que pode ocorrer, (iii) uma estratégia de mitigação alinhada à ADR
    - Considere que o LabIF possui 4 perfis de usuários: Administrador, Técnico, Professor e Coordenador
    - Os cenários devem ser plausíveis no contexto de laboratórios de informática do IFBA

    Formato de saída (JSON):
    {{
        "adr_id": "ADR-XX",
        "adr_titulo": "título da ADR",
        "cenarios": [
            {{
                "numero": 1,
                "descricao": "descrição do cenário de concorrência",
                "problema_potencial": "o que pode dar errado",
                "mitigacao": "estratégia de mitigação sugerida"
            }}
        ]
    }}

    Restrições:
    - Retorne apenas o JSON. Não inclua explicações sobre o seu processo de raciocínio,
      comentários ou texto adicional.
    - Cada descrição deve ser concisa e tecnicamente precisa.
    """

    response = connection.chat.completions.create(
        model=MODEL,
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    if response and len(response.choices):
        cenarios = response.choices[0].message.content
        cenarios = re.search(r'\{.*\}', cenarios, re.DOTALL)
        if cenarios:
            cenarios = cenarios.group(0)

    cenarios = json.loads(cenarios)

    return cenarios
