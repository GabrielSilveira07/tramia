from datetime import date

from flask import Flask, redirect, render_template, request, url_for

from tramia.dao.demandaDAO import DemandaDAO
from tramia.dao.responsavelDAO import ResponsavelDAO
from tramia.database.criar_banco import criar_banco
from tramia.models import status as st
from tramia.models.demanda import Demanda
from tramia.models.responsavel import Responsavel

app = Flask(__name__)
demanda_dao = DemandaDAO()
responsavel_dao = ResponsavelDAO()

ROTULOS = {st.ABERTA: "Aberta", st.EM_ANDAMENTO: "Em andamento", st.CONCLUIDA: "Concluída"}


@app.context_processor
def globais():
    return {"ROTULOS": ROTULOS, "STATUS": st.VALIDOS}


@app.get("/")
def demandas():
    # as rotas só traduzem HTTP: a regra fica nos models e o SQL nos DAOs
    resp = request.args.get("responsavel", type=int)
    status = request.args.get("status") or None
    if resp:
        itens = demanda_dao.listar_por_responsavel(resp)
        if status:
            itens = [d for d in itens if d.status == status]
    elif status:
        itens = demanda_dao.listar_por_status(status)
    else:
        itens = demanda_dao.listar()
    nomes = {r.id: r.nome for r in responsavel_dao.listar()}
    return render_template(
        "demandas.html", demandas=itens, nomes=nomes, responsaveis=responsavel_dao.listar(),
        filtro_resp=resp, filtro_status=status,
    )


@app.route("/demandas/nova", methods=["GET", "POST"])
def demanda_nova():
    erro = None
    if request.method == "POST":
        try:
            prazo = date.fromisoformat(request.form.get("prazo", ""))  # <input type=date> envia ISO
            resp = request.form.get("responsavel_id", type=int)
            demanda_dao.inserir(Demanda(request.form.get("titulo"), prazo, resp))
            return redirect(url_for("demandas"))
        except ValueError as e:
            erro = str(e) if "obrigat" in str(e) or "Respons" in str(e) else "Informe um prazo válido."
    return render_template("demanda_nova.html", responsaveis=responsavel_dao.listar(), erro=erro, form=request.form)


@app.post("/demandas/<int:id>/status")
def demanda_status(id):
    try:
        demanda_dao.atualizar_status(id, request.form.get("status", ""))
    except ValueError:
        pass  # status inválido: ignora e volta para a lista
    return redirect(url_for("demandas"))


@app.get("/responsaveis")
def responsaveis():
    return render_template("responsaveis.html", responsaveis=responsavel_dao.listar())


@app.route("/responsaveis/novo", methods=["GET", "POST"])
def responsavel_novo():
    erro = None
    if request.method == "POST":
        try:
            responsavel_dao.inserir(Responsavel(request.form.get("nome"), request.form.get("email")))
            return redirect(url_for("responsaveis"))
        except ValueError as e:
            erro = str(e)
    return render_template("responsavel_novo.html", erro=erro, form=request.form)


if __name__ == "__main__":
    criar_banco()
    app.run(debug=True)
