from mcp.server.fastmcp import FastMCP
from utilidades import *
import os

from ia import *

import logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s - %(message)s"
)

ARQUIVO_ADRs = "arquitetura/IFBA_Arquitetura_LABIF.md"

NOME = "arch.IA.labif"
mcp = FastMCP(NOME)
logger = logging.getLogger(NOME)

INFO = {
    "descricao": "um servidor mcp para processamento de ADRs do sistema LabIF",
    "versao": "1.0"
}

global adrs
adrs = None
global adrs_carregadas
adrs_carregadas = False

load_dotenv()
openai_key = os.getenv("CHAVE_IA")

def iniciar_adrs():
    global adrs
    global adrs_carregadas

    if not adrs or len(adrs) == 0:
        adrs_carregadas, adrs = carregar_adrs(ARQUIVO_ADRs)
        if adrs_carregadas:
            logger.info("adrs carregadas com sucesso")
        else:
            logger.info("erro carregando adrs")

    return adrs_carregadas, adrs

@mcp.tool(name="informacoes", title="lista de informacoes", description="apresenta lista de informacoes basicas sobre este servidor mcp")
def get_info():
    return INFO

@mcp.tool(name="decisoes_arquiteturais", title="lista de decisoes arquiteturais do LabIF", description="retorna uma lista completa das decisoes arquiteturais que tem impacto no desenvolvimento do sistema LabIF")
def get_adrs():
    decisoes = []

    carregadas, adrs = iniciar_adrs()
    if carregadas:
        for adr in adrs.values():
            decisoes.append({
                "id": adr["id"],
                "titulo": adr["titulo"]
            })

    return decisoes

@mcp.tool(name="detalhe_decisao_arquitetural", title="lista os detalhes de uma decisao arquitetural", description="encontra as informacoes sobre uma decisao arquitetural atraves de um identificador unico")
def get_detalhes_adr(id_adr):
    detalhes = {}

    carregadas, adrs = iniciar_adrs()
    if carregadas:
        detalhes = adrs[id_adr]

    return detalhes

@mcp.tool(name="cenarios_concorrencia", title="gerador de cenarios de concorrencia", description="dado o identificador de uma decisao arquitetural, utiliza IA para gerar cenarios realistas de uso concorrente que exercitam a decisao, identificando condicoes de corrida, conflitos de acesso e estrategias de mitigacao")
def get_cenarios_concorrencia(id_adr):
    cenarios = []

    carregadas, adrs = iniciar_adrs()
    if carregadas:
        cenarios = ia_cenarios_concorrencia(conectar_openia(openai_key), adrs[id_adr])

    return cenarios

@mcp.tool(name="cobertura_perfis", title="verificador de cobertura de perfis de usuario", description="analisa todas as ADRs e verifica se cada um dos quatro perfis de usuario do sistema LabIF (Administrador, Tecnico, Professor, Coordenador) esta sendo contemplado nas decisoes arquiteturais, retornando uma matriz de cobertura com alertas sobre lacunas")
def get_cobertura_perfis():
    cobertura = {}

    carregadas, adrs = iniciar_adrs()
    if carregadas:
        cobertura = verificar_cobertura_perfis(adrs)

    return cobertura

if __name__ == "__main__":
    try:
        iniciar_adrs()
        mcp.run()
    except Exception as e:
        raise
