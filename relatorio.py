import statistics

from al_pcv import (
    gerar_solucao_inicial,
    encosta,
    encosta_iterativa,
    gerar_caixeiro_viajante_2,
    avalia,
    tempera_simulada,
)

from ag_pcv import AlgoritmoGenetico

from io import BytesIO
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas
from flask import make_response


def testar_algoritimos_completo(n=30, qt=5):
    matriz = gerar_caixeiro_viajante_2(n)
    relatorios = []

    # =====================
    # ENCOSTA
    # =====================
    ganhos: list[float] = []
    for _ in range(qt):
        si = gerar_solucao_inicial(n)
        vi = avalia(n, si, matriz)
        _, vf = encosta(si, vi, n, matriz)
        ganhos.append(round((100.0 * abs(vi - vf)) / vi, 2))

    media = round(sum(ganhos) / qt)
    relatorios.append(
        {"algoritmo": "Encosta", "parametros": "--", "ganho": f"{media}%"}
    )

    # =====================
    # ENCOSTA ITERATIVA
    # =====================
    for tentativas in [50, 100, 200, 250, 300]:
        ganhos: list[float] = []
        for _ in range(qt):
            si = gerar_solucao_inicial(n)
            vi = avalia(n, si, matriz)
            _, vf = encosta_iterativa(si, vi, n, matriz, tentativas=tentativas)
            ganhos.append(round((100.0 * abs(vi - vf)) / vi, 2))
        media = round(sum(ganhos) / qt)
        relatorios.append(
            {
                "algoritmo": "Encosta Iterativa",
                "parametros": f"tentativas={tentativas}",
                "ganho": f"{media}%",
            }
        )

    # =====================
    # TÊMPERA SIMULADA
    # =====================
    combinacoes_tempera = [
        (200.0, 0.05, 0.90),
        (500.0, 0.03, 0.92),
        (1000.0, 0.01, 0.95),
        (1500.0, 0.005, 0.97),
        (2000.0, 0.001, 0.98),
    ]
    for ti, tf, fr in combinacoes_tempera:
        ganhos = []
        for _ in range(qt):
            si = gerar_solucao_inicial(n)
            vi = avalia(n, si, matriz)
            _, vf = tempera_simulada(ti, tf, fr, si, vi, n, matriz)
            ganhos.append(round((100.0 * abs(vi - vf)) / vi, 2))
        media = round(sum(ganhos) / qt)
        relatorios.append(
            {
                "algoritmo": "Têmpera Simulada",
                "parametros": f"ti={ti}, tf={tf}, fr={fr}",
                "ganho": f"{media}%",
            }
        )

    # =====================
    # ALGORITMO GENÉTICO
    # =====================
    combinacoes_genetico = [
        (20, 200, 0.8, 0.1, 0.2),
        (30, 300, 0.9, 0.1, 0.2),
        (50, 500, 0.85, 0.15, 0.3),
        (80, 500, 0.8, 0.15, 0.2),
        (100, 300, 0.95, 0.1, 0.2),
    ]
    for TP, NG, TC, TM, IG in combinacoes_genetico:
        ganhos: list[float] = []
        for _ in range(qt):
            si = gerar_solucao_inicial(n)
            vi = avalia(n, si, matriz)
            _, _, vi, vf = AlgoritmoGenetico(n, matriz, si, TP, NG, TC, TM, IG)
            ganhos.append(round((100.0 * abs(vi - vf)) / vi, 2))
        media = round(sum(ganhos) / qt)
        relatorios.append(
            {
                "algoritmo": "Algoritmo Genético",
                "parametros": (f"TP={TP}, NG={NG}, TC={TC}, TM={TM}, IG={IG}"),
                "ganho": f"{media}%",
            }
        )

    # Ordenar pela média do ganho
    relatorios.sort(key=lambda r: (r["algoritmo"], -float(r["ganho"].replace("%", ""))))

    # Gera relatório PDF
    return gerar_relatorio_pdf(relatorios, n, qt)


def gerar_relatorio_pdf(relatorios, n, qt) -> bytes:
    buffer = BytesIO()
    pdf = canvas.Canvas(buffer, pagesize=A4)
    pdf.setTitle("Relatório de Algoritmos de Busca")

    # ============================
    # Cabeçalho
    # ============================
    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawString(150, 800, "Relatório Comparativo de Algoritmos")

    pdf.setFont("Helvetica", 11)
    pdf.drawString(50, 780, f"Tamanho do problema (n): {n}")
    pdf.drawString(280, 780, f"Execuções por algoritmo (qt): {qt}")

    # ============================
    # Cabeçalho da tabela
    # ============================
    pdf.setFont("Helvetica-Bold", 12)
    y = 750
    pdf.drawString(50, y, "Algoritmo")
    pdf.drawString(220, y, "Parâmetros")
    pdf.drawString(460, y, "Ganho Médio")

    pdf.setFont("Helvetica", 11)
    y -= 25

    # ============================
    # Tabela de resultados
    # ============================
    ultimo_alg = None
    for item in relatorios:
        # espaçamento extra entre blocos de algoritmos
        if ultimo_alg != item["algoritmo"]:
            y -= 10
            ultimo_alg = item["algoritmo"]

        pdf.drawString(50, y, item["algoritmo"])
        pdf.drawString(220, y, item["parametros"])
        pdf.drawString(460, y, str(item["ganho"]))
        y -= 20

        # quebra de página
        if y < 80:
            pdf.showPage()
            pdf.setFont("Helvetica", 11)
            y = 780

    # ============================
    # Resumo do melhor resultado
    # ============================
    # Ordena para pegar o melhor ganho
    relatorios_ordenados = sorted(
        relatorios, key=lambda r: float(r["ganho"].replace("%", "")), reverse=True
    )
    vencedor = relatorios_ordenados[0]
    best_alg = vencedor["algoritmo"]
    best_params = vencedor["parametros"]
    best_ganho = vencedor["ganho"]

    y -= 40
    if y < 100:
        pdf.showPage()
        y = 780

    pdf.setFont("Helvetica-Bold", 13)
    pdf.drawString(50, y, "Resumo Final:")
    y -= 20

    pdf.setFont("Helvetica", 11)
    pdf.drawString(60, y, f"Melhor Algoritmo: {best_alg}")
    y -= 15
    pdf.drawString(60, y, f"Parâmetros: {best_params}")
    y -= 15
    pdf.drawString(60, y, f"Ganho Médio: {best_ganho}")

    pdf.save()
    buffer.seek(0)

    # resposta Flask
    response = make_response(buffer.getvalue())
    response.headers["Content-Type"] = "application/pdf"
    response.headers["Content-Disposition"] = (
        "inline; filename=relatorio_algoritmos.pdf"
    )
    return response
