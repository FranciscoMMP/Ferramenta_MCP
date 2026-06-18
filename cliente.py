from mcp.client.stdio import stdio_client
from mcp import ClientSession as session, StdioServerParameters as session_parameters

from ia import *

import asyncio

PROMPT = """
    Você é um arquiteto de software especialista no sistema LabIF, uma plataforma de gestão
    de laboratórios de informática do IFBA.

    Você tem acesso a ferramentas que permitem consultar as decisões arquiteturais (ADRs) do sistema,
    gerar cenários de concorrência com IA e verificar a cobertura de perfis de usuário nas ADRs.

    Quando o usuário solicitar análise de concorrência para uma ADR:
    1. Obtenha a lista de decisões arquiteturais disponíveis
    2. Identifique a ADR solicitada pelo identificador
    3. Utilize a ferramenta de cenários de concorrência para gerar a análise
    4. Apresente os cenários de forma clara e organizada

    Quando o usuário solicitar análise de cobertura de perfis:
    1. Utilize a ferramenta de cobertura de perfis
    2. Apresente a matriz de cobertura de forma clara
    3. Destaque os alertas sobre perfis não contemplados

    Sempre utilize ferramentas quando necessário, também seja capaz de identificar quando mais
    de uma ferramenta é preciso.
"""

async def executar_ferramentas(ai_conexao, mensagem):
    parametros = session_parameters(command="python", args=["adrs.py"])
    async with stdio_client(parametros) as (read, write):
        async with session(read, write) as s:
            await s.initialize()

            ferramentas_arquitetura = []

            ferramentas = await s.list_tools()
            for ferramenta in ferramentas.tools:
                ferramentas_arquitetura.append({
                    "type": "function",
                    "function": {
                        "name": ferramenta.name,
                        "description": ferramenta.description,
                        "parameters": ferramenta.inputSchema
                    }
                })

            mensagens = [
                {"role": "system", "content": PROMPT},
                {"role": "user", "content": mensagem}
            ]

            while True:
                resposta = ai_conexao.chat.completions.create(
                    model = MODEL,
                    messages = mensagens,
                    tools = ferramentas_arquitetura,
                    tool_choice = "auto"
                )

                escolha = resposta.choices[0]

                if escolha.finish_reason == "stop":
                    print(f"resposta final: {escolha.message.content}")

                    break
                elif escolha.finish_reason == "tool_calls":
                    mensagens.append(escolha.message)

                    for ferramenta in escolha.message.tool_calls:
                        resposta_ferramenta = await s.call_tool(
                            name= ferramenta.function.name,
                            arguments= eval(ferramenta.function.arguments)
                        )
                        print(f"executando a ferramenta: {ferramenta.function.name}")

                        mensagens.append({
                            "role": "tool",
                            "tool_call_id": ferramenta.id,
                            "name": ferramenta.function.name,
                            "content": str(resposta_ferramenta.content)
                        })

if __name__ == "__main__":
    load_dotenv()
    openai_key = os.getenv("CHAVE_IA")

    mensagem_video = "Execute as ferramentas para: 1) Verificar a cobertura de perfis nas ADRs. 2) Gerar cenários de concorrência para a ADR-04. É OBRIGATÓRIO que a sua resposta final em texto contenha a matriz de cobertura E os cenários de concorrência gerados."
    asyncio.run(executar_ferramentas(conectar_openia(openai_key), mensagem_video))
