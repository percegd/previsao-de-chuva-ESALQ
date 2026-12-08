# -*- coding: utf-8 -*-
"""Monta o artigo V2 em .docx (ABNT: A4, margens 3/2/3/2 cm, Times 12,
espacamento 1,5 no corpo) a partir de texto.py e das figuras de resultados_v2."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from docx.shared import Cm, Pt, RGBColor
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

from texto import ABSTRACT, BLOCOS, REFERENCIAS, RESUMO, TABELAS, TITULO

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGDIR = os.path.join(RAIZ, "resultados_v2")
SAIDA = os.path.join(RAIZ, "Artigo_V2_LEB5052_ESALQ.docx")


def fluxograma():
    fig, ax = plt.subplots(figsize=(13, 4.8))
    ax.set_xlim(0, 13)
    ax.set_ylim(0.35, 4.85)
    ax.axis("off")
    caixas = [
        (0.3, 2.85, "#eef4fa", "#1351b4", "3.1 Definição e coleta de dados",
         "Posto Meteorológico ESALQ/USP\n1917–2024; 39.175 registros diários"),
        (4.6, 2.85, "#eef4fa", "#1351b4", "3.2 Limpeza dos dados",
         "Ausências excluídas, sem imputação\n38.307 dias completos"),
        (8.9, 2.85, "#eef4fa", "#1351b4", "3.3 Criação de variáveis",
         "12 variáveis até o dia t\nalvo: chuva em t+1"),
        (0.3, 0.65, "#eef7f1", "#168821", "3.4 Divisão cronológica",
         "Sub-treino 1917–2014 | Validação 2015–2019\nTeste independente 2020–2024"),
        (4.6, 0.65, "#eef7f1", "#168821", "3.5 Comparação de modelos",
         "Climatologia, persistência, Markov,\nregressão logística, RF e HGB"),
        (8.9, 0.65, "#fdf3e7", "#9a5b13", "3.6 Interpretação e decisão",
         "Calibração, limiar custo–perda\ne importância das variáveis"),
    ]
    for x, y, fc, ec, titulo, texto in caixas:
        ax.add_patch(FancyBboxPatch(
            (x, y), 3.8, 1.7, boxstyle="round,pad=0.05,rounding_size=0.18",
            facecolor=fc, edgecolor=ec, linewidth=1.6))
        ax.text(x + 1.9, y + 1.28, titulo, ha="center", va="center",
                fontsize=10.5, fontweight="bold", color=ec)
        ax.plot([x + 0.3, x + 3.5], [y + 0.98, y + 0.98], color="#b8c4d0", lw=0.9)
        ax.text(x + 1.9, y + 0.48, texto, ha="center", va="center",
                fontsize=8.8, color="#222222", linespacing=1.45)
    kw = dict(arrowstyle="-|>,head_length=0.6,head_width=0.35", color="#4a5568", lw=1.4)
    ax.add_patch(FancyArrowPatch((4.15, 3.70), (4.55, 3.70), **kw))
    ax.add_patch(FancyArrowPatch((8.45, 3.70), (8.85, 3.70), **kw))
    ax.plot([10.8, 10.8, 2.2], [2.80, 2.58, 2.58], color="#4a5568", lw=1.4)
    ax.add_patch(FancyArrowPatch((2.2, 2.58), (2.2, 2.40), **kw))
    ax.add_patch(FancyArrowPatch((4.15, 1.50), (4.55, 1.50), **kw))
    ax.add_patch(FancyArrowPatch((8.45, 1.50), (8.85, 1.50), **kw))
    fig.tight_layout()
    caminho = os.path.join(FIGDIR, "fig_fluxograma_v2.png")
    fig.savefig(caminho, dpi=300, bbox_inches="tight")
    plt.close(fig)
    return caminho


def fonte(run, tamanho=12, negrito=False, italico=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(tamanho)
    run.bold = negrito
    run.italic = italico
    run.font.color.rgb = RGBColor(0, 0, 0)
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    for atributo in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rfonts.set(qn(atributo), "Times New Roman")


def paragrafo(doc, texto, tamanho=12, negrito=False, alinhamento=WD_ALIGN_PARAGRAPH.JUSTIFY,
              espacamento=1.5, antes=0, depois=6, recuo_primeira=1.25):
    p = doc.add_paragraph()
    p.alignment = alinhamento
    pf = p.paragraph_format
    pf.line_spacing = espacamento
    pf.space_before = Pt(antes)
    pf.space_after = Pt(depois)
    if recuo_primeira:
        pf.first_line_indent = Cm(recuo_primeira)
    fonte(p.add_run(texto), tamanho, negrito)
    return p


def bordas_tabela(tabela):
    tbl = tabela._tbl
    tbl_pr = tbl.tblPr
    bordas = OxmlElement("w:tblBorders")
    for lado in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{lado}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:space"), "0")
        el.set(qn("w:color"), "808080")
        bordas.append(el)
    tbl_pr.append(bordas)


def montar():
    fluxograma()
    doc = Document()
    secao = doc.sections[0]
    secao.page_width, secao.page_height = Cm(21), Cm(29.7)
    secao.top_margin, secao.left_margin = Cm(3), Cm(3)
    secao.bottom_margin, secao.right_margin = Cm(2), Cm(2)

    estilo = doc.styles["Normal"]
    estilo.font.name = "Times New Roman"
    estilo.font.size = Pt(12)

    paragrafo(doc, TITULO, 13, True, WD_ALIGN_PARAGRAPH.CENTER, 1.15, 0, 12, 0)
    paragrafo(doc, "Arthur Cruvinel Marques¹; Renato Augusto Pamplona Pereira¹; "
                   "Roberto Fray da Silva¹",
              11, False, WD_ALIGN_PARAGRAPH.RIGHT, 1.0, 0, 2, 0)
    paragrafo(doc, "¹ Departamento de Engenharia de Biossistemas, Escola Superior de "
                   "Agricultura \"Luiz de Queiroz\", Universidade de São Paulo "
                   "(ESALQ/USP), Piracicaba, SP, Brasil.",
              9.5, False, WD_ALIGN_PARAGRAPH.RIGHT, 1.0, 0, 12, 0)

    paragrafo(doc, "RESUMO", 11, True, WD_ALIGN_PARAGRAPH.LEFT, 1.0, 6, 4, 0)
    paragrafo(doc, RESUMO, 11, False, WD_ALIGN_PARAGRAPH.JUSTIFY, 1.0, 0, 6, 0)
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(10)
    fonte(p.add_run("Palavras-chave: "), 11, True)
    fonte(p.add_run("aprendizado de máquina; séries temporais; validação cronológica; "
                    "cadeia de Markov; manejo de irrigação."), 11)

    paragrafo(doc, "ABSTRACT", 11, True, WD_ALIGN_PARAGRAPH.LEFT, 1.0, 6, 4, 0)
    paragrafo(doc, ABSTRACT, 11, False, WD_ALIGN_PARAGRAPH.JUSTIFY, 1.0, 0, 6, 0)
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_after = Pt(10)
    fonte(p.add_run("Keywords: "), 11, True)
    fonte(p.add_run("machine learning; time series; chronological validation; "
                    "Markov chain; irrigation management."), 11)

    for tipo, conteudo in BLOCOS:
        if tipo == "secao":
            paragrafo(doc, conteudo, 12, True, WD_ALIGN_PARAGRAPH.LEFT, 1.5, 12, 6, 0)
        elif tipo == "subsecao":
            paragrafo(doc, conteudo, 12, True, WD_ALIGN_PARAGRAPH.LEFT, 1.5, 10, 6, 0)
        elif tipo == "paragrafo":
            paragrafo(doc, conteudo)
        elif tipo in ("legenda_tabela", "legenda_figura"):
            paragrafo(doc, conteudo, 10, False, WD_ALIGN_PARAGRAPH.CENTER, 1.0, 10, 4, 0)
        elif tipo == "fonte":
            paragrafo(doc, conteudo, 9.5, False, WD_ALIGN_PARAGRAPH.CENTER, 1.0, 2, 10, 0)
        elif tipo == "figura":
            caminho = os.path.join(FIGDIR, conteudo)
            p = doc.add_paragraph()
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(2)
            largura = Cm(15.5) if "fluxograma" in conteudo or "matrizes" in conteudo else Cm(13)
            p.add_run().add_picture(caminho, width=largura)
        elif tipo == "tabela":
            cabecalho, linhas = TABELAS[conteudo]
            tabela = doc.add_table(rows=1, cols=len(cabecalho))
            tabela.alignment = WD_TABLE_ALIGNMENT.CENTER
            tabela.autofit = False
            larguras = {
                "variaveis": [5.2, 10.8],
                "resultados": [3.6, 1.5, 1.5, 1.3, 1.4, 1.4, 1.5, 1.5, 1.3],
                "cenarios": [2.6, 2.2, 1.8, 1.2, 2.4, 1.8, 1.9, 2.1],
                "alvos": [2.4, 2.6, 2.0, 2.0, 2.8, 2.1, 2.1],
            }[conteudo]
            for linha_tabela in tabela.rows:
                for i, largura in enumerate(larguras):
                    linha_tabela.cells[i].width = Cm(largura)
            bordas_tabela(tabela)
            for i, texto_celula in enumerate(cabecalho):
                celula = tabela.rows[0].cells[i]
                celula.text = ""
                p = celula.paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                p.paragraph_format.line_spacing = 1.0
                fonte(p.add_run(texto_celula), 9.5, True)
            for linha in linhas:
                celulas = tabela.add_row().cells
                for i, largura in enumerate(larguras):
                    celulas[i].width = Cm(largura)
                for i, texto_celula in enumerate(linha):
                    celulas[i].text = ""
                    p = celulas[i].paragraphs[0]
                    p.alignment = (WD_ALIGN_PARAGRAPH.LEFT if i == 0 and conteudo == "variaveis"
                                   else WD_ALIGN_PARAGRAPH.CENTER if i > 0 or conteudo != "variaveis"
                                   else WD_ALIGN_PARAGRAPH.LEFT)
                    if conteudo == "variaveis" and i == 1:
                        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
                    p.paragraph_format.line_spacing = 1.0
                    p.paragraph_format.space_after = Pt(2)
                    fonte(p.add_run(texto_celula), 9.5)

    paragrafo(doc, "REFERÊNCIAS", 12, True, WD_ALIGN_PARAGRAPH.LEFT, 1.5, 12, 6, 0)
    for referencia in REFERENCIAS:
        p = paragrafo(doc, referencia, 11, False, WD_ALIGN_PARAGRAPH.LEFT, 1.0, 0, 6, 0)
        p.paragraph_format.left_indent = Cm(0)

    doc.save(SAIDA)
    print("Salvo em", SAIDA)


if __name__ == "__main__":
    montar()
