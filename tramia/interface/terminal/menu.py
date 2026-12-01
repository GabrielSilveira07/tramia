from datetime import date, datetime

from tramia.dao.demandaDAO import DemandaDAO
from tramia.dao.responsavelDAO import ResponsavelDAO
from tramia.models import status as st
from tramia.models.demanda import Demanda
from tramia.models.responsavel import Responsavel

# Interface: só entrada e saída. Regras ficam nos models, SQL fica nas DAOs.

responsavel_dao = ResponsavelDAO()
demanda_dao = DemandaDAO()


# --- Auxiliares de entrada -------------------------------------------------

def cabecalho(titulo: str) -> None:
    print("\n" + "=" * 50)
    print(f"  {titulo}")
    print("=" * 50)


def pausar() -> None:
    input("\nEnter para voltar ao menu...")


def ler_data(mensagem: str) -> date:
    """Converte dd/mm/aaaa em date. A conversão de texto é papel da interface."""
    while True:
        texto = input(mensagem).strip()
        try:
            return datetime.strptime(texto, "%d/%m/%Y").date()
        except ValueError:
            print("  Data inválida. Use o formato dd/mm/aaaa.")


def ler_inteiro_opcional(mensagem: str) -> int | None:
    """Enter vazio devolve None."""
    while True:
        texto = input(mensagem).strip()
        if not texto:
            return None
        if texto.isdigit():
            return int(texto)
        print("  Digite um número ou deixe vazio.")


# --- Telas de Responsável ---------------------------------------------------

def tela_cadastrar_responsavel() -> None:
    cabecalho("Cadastrar responsável")
    nome = input("Nome: ")
    email = input("E-mail: ")
    try:
        responsavel = Responsavel(nome, email)  # valida nome e e-mail
        responsavel_dao.inserir(responsavel)
        print(f"\n  Responsável cadastrado com id {responsavel.id}.")
    except ValueError as erro:
        print(f"\n  Não foi possível cadastrar: {erro}")
    pausar()


def tela_listar_responsaveis() -> None:
    cabecalho("Responsáveis")
    responsaveis = responsavel_dao.listar()
    if not responsaveis:
        print("  Nenhum responsável cadastrado.")
    else:
        print(f"  {'ID':<4} {'Nome':<25} E-mail")
        for r in responsaveis:
            print(f"  {r.id:<4} {r.nome:<25} {r.email}")
    pausar()


# --- Telas de Demanda --------------------------------------------------------

def tela_cadastrar_demanda() -> None:
    cabecalho("Cadastrar demanda")
    titulo = input("Título: ")
    prazo = ler_data("Prazo (dd/mm/aaaa): ")

    responsaveis = responsavel_dao.listar()
    for r in responsaveis:
        print(f"  [{r.id}] {r.nome}")
    responsavel_id = ler_inteiro_opcional("ID do responsável (Enter para deixar sem): ")

    if responsavel_id is not None and responsavel_dao.buscarID(responsavel_id) is None:
        print("\n  Responsável não encontrado. Demanda não cadastrada.")
        pausar()
        return

    try:
        demanda = Demanda(titulo, prazo, responsavel_id)  # valida título e prazo
        demanda_dao.inserir(demanda)
        print(f"\n  Demanda cadastrada com id {demanda.id} (status: {demanda.status}).")
    except (ValueError, TypeError) as erro:
        print(f"\n  Não foi possível cadastrar: {erro}")
    pausar()


def tela_listar_demandas() -> None:
    cabecalho("Demandas")
    print("  [1] Todas")
    print("  [2] Por responsável")
    print("  [3] Por status")
    filtro = input("Filtro: ").strip()

    if filtro == "2":
        responsavel_id = ler_inteiro_opcional("ID do responsável: ")
        demandas = demanda_dao.listar_por_responsavel(responsavel_id) if responsavel_id else []
    elif filtro == "3":
        print(f"  Status válidos: {', '.join(st.VALIDOS)}")
        demandas = demanda_dao.listar_por_status(input("Status: ").strip())
    else:
        demandas = demanda_dao.listar()

    if not demandas:
        print("\n  Nenhuma demanda encontrada.")
        pausar()
        return

    nomes = {r.id: r.nome for r in responsavel_dao.listar()}
    print(f"\n  {'ID':<4} {'Título':<25} {'Prazo':<11} {'Status':<13} Responsável")
    for d in demandas:
        responsavel = nomes.get(d.responsavel_id, "sem responsável")
        alerta = "  ATRASADA" if d.atrasada else ""
        print(
            f"  {d.id:<4} {d.titulo[:25]:<25} {d.prazo:%d/%m/%Y}  "
            f"{d.status:<13} {responsavel}{alerta}"
        )
    pausar()


# --- Menu principal -----------------------------------------------------------

OPCOES = {
    "1": ("Cadastrar responsável", tela_cadastrar_responsavel),
    "2": ("Listar responsáveis", tela_listar_responsaveis),
    "3": ("Cadastrar demanda", tela_cadastrar_demanda),
    "4": ("Listar demandas", tela_listar_demandas),
}


def menu_principal() -> None:
    while True:
        cabecalho("Tramia: demandas internas")
        for chave, (descricao, _) in OPCOES.items():
            print(f"  [{chave}] {descricao}")
        print("  [0] Sair")

        escolha = input("\nOpção: ").strip()
        if escolha == "0":
            print("Até logo.")
            break
        if escolha in OPCOES:
            OPCOES[escolha][1]()
        else:
            print("  Opção inválida.")
