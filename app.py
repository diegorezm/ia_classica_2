from flask import Flask, render_template, request
from ag_pcv import AlgoritmoGenetico

from relatorio import testar_algoritimos_completo

from al_pcv import (
    gerar_solucao_inicial,
    encosta,
    encosta_iterativa,
    gerar_caixeiro_viajante_2,
    avalia,
    tempera_simulada,
)

app = Flask(__name__)


@app.route("/", methods=["GET", "POST"])
def index():
    resultado = None
    tamanho = ""
    metodo = ""

    if request.method == "POST":
        tamanho = int(request.form["tamanho"])

        if tamanho > 30:
            return render_template(
                "index.html",
                resultado="Números maiores do que 30 não são suportados.",
                tamanho=tamanho,
                metodo=metodo,
            )

        metodo = request.form["metodo"]
        matriz = gerar_caixeiro_viajante_2(tamanho)
        si = gerar_solucao_inicial(tamanho)

        # --- SUBIDA DE ENCOSTA ---
        if metodo in ("encosta", "encosta_iterativa"):
            vi = avalia(tamanho, si, matriz)
            tentativas = -1

            if metodo == "encosta":
                melhor, vf = encosta(si, vi, tamanho, matriz)
            else:
                tentativas = int(request.form.get("tentativas", 100))
                melhor, vf = encosta_iterativa(
                    si, vi, tamanho, matriz, tentativas=tentativas
                )

            ganho = round((100.0 * abs(vi - vf)) / vi, 2)

            resultado = (
                f"Método: {metodo}<br>"
                f"Tamanho: {tamanho}<br>"
                f"Solução inicial: {si}<br>"
                f"Melhor rota encontrada: {melhor}<br>"
                f"Custo inicial (vi): {vi}<br>"
                f"Custo final (vf): {vf}<br>"
                f"Ganho: {ganho}%<br>"
            )

            if tentativas >= 0:
                resultado += f"<br>Tentativas: {tentativas}"

            return render_template(
                "index.html",
                resultado=resultado,
                tamanho=tamanho,
                metodo=metodo,
                tentativas=tentativas,
            )

        # --- TÊMPERA SIMULADA ---
        elif metodo == "tempera":
            vi = avalia(tamanho, si, matriz)
            ti = float(request.form.get("ti", 1000.0))
            tf = float(request.form.get("tf", 0.01))
            fr = float(request.form.get("fr", 0.95))

            melhor, vf = tempera_simulada(ti, tf, fr, si, vi, tamanho, matriz)
            ganho = round((100.0 * abs(vi - vf)) / vi, 2)

            resultado = (
                f"Método: Têmpera Simulada<br>"
                f"Tamanho: {tamanho}<br>"
                f"Solução inicial: {si}<br>"
                f"Melhor rota encontrada: {melhor}<br>"
                f"Custo inicial (vi): {vi}<br>"
                f"Custo final (vf): {vf}<br>"
                f"Ganho: {ganho}%<br>"
                f"Parâmetros: ti={ti}, tf={tf}, fr={fr}"
            )

            return render_template(
                "index.html",
                resultado=resultado,
                tamanho=tamanho,
                metodo=metodo,
                ti=ti,
                tf=tf,
                fr=fr,
            )

        # --- ALGORITMO GENÉTICO ---
        elif metodo == "genetico":
            TP = int(request.form.get("tp", 30))
            NG = int(request.form.get("ng", 300))
            TC = float(request.form.get("tc", 0.9))
            TM = float(request.form.get("tm", 0.1))
            IG = float(request.form.get("ig", 0.2))

            si, sf, vi, vf = AlgoritmoGenetico(tamanho, matriz, si, TP, NG, TC, TM, IG)
            ganho = round((100.0 * abs(vi - vf)) / vi, 2)

            resultado = (
                f"Método: Algoritmo Genético<br>"
                f"Tamanho: {tamanho}<br>"
                f"Solução inicial: {si}<br>"
                f"Solução final: {sf}<br>"
                f"Valor inicial (vi): {vi}<br>"
                f"Valor final (vf): {vf}<br>"
                f"Ganho: {ganho}%<br>"
                f"Parâmetros: TP={TP}, NG={NG}, TC={TC}, TM={TM}, IG={IG}"
            )

            return render_template(
                "index.html",
                resultado=resultado,
                tamanho=tamanho,
                metodo=metodo,
                TP=TP,
                NG=NG,
                TC=TC,
                TM=TM,
                IG=IG,
            )

        # --- CASO INVÁLIDO ---
        else:
            return render_template(
                "index.html",
                resultado="Método inválido ou não implementado ainda.",
                tamanho=tamanho,
                metodo=metodo,
            )

    # --- Caso GET (primeiro carregamento) ---
    return render_template("index.html", resultado=None, tamanho="", metodo="")


@app.route("/relatorio")
def relatorio():
    return testar_algoritimos_completo(30, 5)


if __name__ == "__main__":
    app.run(debug=True)
