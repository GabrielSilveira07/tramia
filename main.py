from tramia.database.criar_banco import criar_banco
from tramia.interface.terminal.menu import menu_principal


def main() -> None:
    criar_banco()
    menu_principal()


if __name__ == "__main__":
    main()
