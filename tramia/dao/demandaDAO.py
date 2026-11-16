from datetime import date

from tramia.database.conexao import conectar
from tramia.models import status as st
from tramia.models.demanda import Demanda

COLUNAS = "id, titulo, prazo, status, responsavel_id"


class DemandaDAO:
    def inserir(self, demanda: Demanda) -> None:
        if demanda.id is not None:
            raise ValueError("Demanda já cadastrada.")
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            cursor.execute(
                """
                INSERT INTO demanda (titulo, prazo, responsavel_id, status)
                VALUES (?, ?, ?, ?)
                """,
                (demanda.titulo, demanda.prazo.isoformat(), demanda.responsavel_id, demanda.status),
            )
            conexao.commit()
            demanda.id = cursor.lastrowid
        finally:
            conexao.close()

    def atualizar_status(self, id: int, status: str) -> None:
        status = st.validar(status)
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            cursor.execute("UPDATE demanda SET status = ? WHERE id = ?", (status, id))
            conexao.commit()
        finally:
            conexao.close()

    def deletar(self, id: int) -> None:
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            cursor.execute("DELETE FROM demanda WHERE id = ?", (id,))
            conexao.commit()
        finally:
            conexao.close()

    def buscar_id(self, id: int) -> Demanda | None:
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            cursor.execute(f"SELECT {COLUNAS} FROM demanda WHERE id = ?", (id,))
            linha = cursor.fetchone()
        finally:
            conexao.close()
        return self._para_objeto(linha) if linha else None

    def listar(self) -> list[Demanda]:
        return self._consultar(f"SELECT {COLUNAS} FROM demanda ORDER BY prazo")

    def listar_por_responsavel(self, responsavel_id: int) -> list[Demanda]:
        return self._consultar(
            f"SELECT {COLUNAS} FROM demanda WHERE responsavel_id = ? ORDER BY prazo",
            (responsavel_id,),
        )

    def listar_por_status(self, status: str) -> list[Demanda]:
        return self._consultar(
            f"SELECT {COLUNAS} FROM demanda WHERE status = ? ORDER BY prazo",
            (status,),
        )

    def _consultar(self, sql: str, parametros: tuple = ()) -> list[Demanda]:
        conexao = conectar()
        try:
            cursor = conexao.cursor()
            cursor.execute(sql, parametros)
            linhas = cursor.fetchall()
        finally:
            conexao.close()
        return [self._para_objeto(linha) for linha in linhas]

    @staticmethod
    def _para_objeto(linha) -> Demanda:
        return Demanda(
            id=linha["id"],
            titulo=linha["titulo"],
            prazo=date.fromisoformat(linha["prazo"]),
            status=linha["status"],
            responsavel_id=linha["responsavel_id"],
        )