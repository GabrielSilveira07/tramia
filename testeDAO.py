from datetime import date, timedelta

from tramia.database.criar_banco import criar_banco
from tramia.dao.demandaDAO import DemandaDAO
from tramia.dao.responsavelDAO import ResponsavelDAO
from tramia.models.demanda import Demanda
from tramia.models.responsavel import Responsavel

criar_banco()
dao = DemandaDAO()

r = Responsavel("Teste", "teste@tramia.com")
ResponsavelDAO().inserir(r)

a = Demanda("Vencida", date.today() - timedelta(days=1), r.id)
b = Demanda("Sem responsável", date.today() + timedelta(days=3))
dao.inserir(a)
dao.inserir(b)

print("listar:", dao.listar())
print("atrasadas:", [d.atrasada for d in dao.listar()])
print("por responsável:", dao.listar_por_responsavel(r.id))
print("por status:", dao.listar_por_status("aberta"))
dao.atualizar_status(a.id, "concluida")
print("após concluir:", dao.buscar_id(a.id), dao.buscar_id(a.id).atrasada)
dao.deletar(b.id)
print("após deletar:", dao.buscar_id(b.id))