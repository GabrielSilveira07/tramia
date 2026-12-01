from datetime import date

from tramia.database.conexao import conectar
from tramia.models import status as st
from tramia.models.demanda import Demanda

COLUNAS = "id, titulo, prazo, status, responsavel_id"


class DemandaDAO:   #classe DemandaDAO
    def inserir(self, demanda: Demanda) -> None:    #função que apenas recebe Demanda 
        if demanda.id is not None:  #verifica se a demanda ja existe pelo ID
            raise ValueError("Demanda já cadastrada.")  #se sim, retorna erro
        conexao = conectar()    #inicia a conexao com o banco
        try:    #inicia o banco
            cursor = conexao.cursor()   #cria o cursor que executa as ações em sql
            # o cursor executa o comando dentro de """ """:
            # insere nas colunas de demanda os 4 valores, recebidos em ordem pelos "?"
            # (comentário nunca dentro das aspas: o "#" viraria parte do SQL e quebraria o INSERT)
            cursor.execute(
                """
                INSERT INTO demanda (titulo, prazo, responsavel_id, status)
                VALUES (?, ?, ?, ?)
                """,
                (demanda.titulo, demanda.prazo.isoformat(), demanda.responsavel_id, demanda.status),    #ordem dos valores recebidos
            )
            conexao.commit()    #confirma e grava no banco
            demanda.id = cursor.lastrowid   #copia as alterações do banco para o objeto
        finally:    #sempre roda, com erro ou sem erro...
            conexao.close() #... para fechar a conexaõ

    def atualizar_status(self, id: int, status: str) -> None:   #recebe o id e o novo status
        status = st.validar(status) #valida o status, se não da erro e para
        conexao = conectar()    #inicia o cursor sql
        try:    #inicia o banco 
            cursor = conexao.cursor()   #criar o cursor
            cursor.execute("UPDATE demanda SET status = ? WHERE id = ?",    #atualiza demanda definindo status como o novo valor com base no id
            (status, id))  #valores para alteração no objeto
            conexao.commit()    #confirma as alterações
        finally:
            conexao.close() #fecha a conexao

    def deletar(self, id: int) -> None: #recebe o id
        conexao = conectar()    #cria o cursor
        try:    #inicia o banco protegido
            cursor = conexao.cursor()   #incia o cursor   
            cursor.execute("DELETE FROM demanda WHERE id = ?", (id,))   #deleta de demanda com base no id informado
            conexao.commit()    #confirma
        finally:
            conexao.close() #encerra a coenxao

    def buscar_id(self, id: int) -> Demanda | None: #recebe id para busca
        conexao = conectar()    #cria o cursor
        try:    #inicia o banco
            cursor = conexao.cursor()   #inicia o cursor
            cursor.execute(f"SELECT {COLUNAS} FROM demanda WHERE id = ?", (id,))    #seleciona as strings das colunas de demanda com base no id
            linha = cursor.fetchone()   #retorna a linha da tabela
        finally:  
            conexao.close() #encerra a conexao
        return self._para_objeto(linha) if linha else None     #converte a linha em Demanda

    def listar(self) -> list[Demanda]:
        return self._consultar(f"SELECT {COLUNAS} FROM demanda ORDER BY prazo") #retorna todas as linhas da tabela demanda ordenadas por prazo

    def listar_por_responsavel(self, responsavel_id: int) -> list[Demanda]:
        return self._consultar( #utiliza o mesmo metodo de consultar por id aplicado ao responsavel
            f"SELECT {COLUNAS} FROM demanda WHERE responsavel_id = ? ORDER BY prazo",   #como string, seleciona de demanda as demandas do responsavel com base em seu id
            (responsavel_id,), #id informado
        )

    def listar_por_status(self, status: str) -> list[Demanda]:  
        return self._consultar(
            f"SELECT {COLUNAS} FROM demanda WHERE status = ? ORDER BY prazo",   #mesmo padrao de buscar por responsavel aplicado ao status
            (status,),
        )

    def _consultar(self, sql: str, parametros: tuple = ()) -> list[Demanda]:
        conexao = conectar()    #cria o cursor
        try:    #inicia o banco
            cursor = conexao.cursor()   #inicia o cursor
            cursor.execute(sql, parametros) 
            linhas = cursor.fetchall()  #retorna todas as linhas da tabela
        finally:
            conexao.close()     #fecha a conexao
        return [self._para_objeto(linha) for linha in linhas]   #retorna as linhas

    @staticmethod
    def _para_objeto(linha) -> Demanda:
        return Demanda(     #define a estrutura de demanda
            id=linha["id"],
            titulo=linha["titulo"],
            prazo=date.fromisoformat(linha["prazo"]),
            status=linha["status"],
            responsavel_id=linha["responsavel_id"],
        )