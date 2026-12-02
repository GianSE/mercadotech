"""Gera o roteiro da apresentação em PDF: fala de cada slide (das notas do .pptx), tempo e a demo no slide do dashboard.

Uso: python gerar_roteiro.py <apresentacao.pptx> <pasta-das-miniaturas> <saida.tex>

Passo a passo, a partir do .odp mestre (dentro de uma pasta de trabalho):
    soffice --headless --convert-to pptx apresentacao-tcc2.odp
    soffice --headless --convert-to pdf apresentacao-tcc2.odp
    pdftoppm -r 50 -png apresentacao-tcc2.pdf mini/s      # miniaturas s-01.png, s-02.png...
    python gerar_roteiro.py apresentacao-tcc2.pptx mini roteiro.tex
    xelatex roteiro.tex   (duas vezes; usa a fonte Segoe UI)
"""
import sys
from pathlib import Path

from pptx import Presentation

PPM = 130  # palavras por minuto de fala
DEMO_MIN = 2.5
SLIDE_DEMO = 18

pptx, pasta, saida = sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3])
prs = Presentation(pptx)


def esc(t: str) -> str:
    rep = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#",
           "_": r"\_", "{": r"\{", "}": r"\}", "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(rep.get(c, c) for c in t)


def titulo(slide) -> tuple[str, str]:
    textos = [sh.text_frame.text.strip() for sh in slide.shapes if sh.has_text_frame and sh.text_frame.text.strip()]
    if not textos:
        return "", ""
    rotulo = textos[0].split("\n")[0]
    frase = textos[1].split("\n")[0] if len(textos) > 1 else ""
    return rotulo, frase


def mmss(minutos: float) -> str:
    s = round(minutos * 60)
    return f"{s // 60}:{s % 60:02d}"


DEMO = r"""
\textbf{Transição:} ``E agora eu vou mostrar o painel funcionando, em quatro telas: a visão geral, o filtro por estado, o mapa, e a hierarquia daquele filtro de CBO e CNAE que eu mostrei.'' \textbf{Alt+Tab} para o navegador.

\begin{enumerate}[leftmargin=1.4em, itemsep=4pt]
  \item \textbf{Visão geral} \hfill \textcolor{cinza}{20 s · aba 1}\\
  ``Essa é a página inicial. Cada cartão é a resposta de uma das cinco perguntas, e clicando nele eu vou direto para a aba da pergunta.''
  \item \textbf{Crescimento} \hfill \textcolor{cinza}{50 s · aba 2}\\
  ``Aqui é a primeira pergunta, com o estoque da RAIS e as contratações do CAGED.'' Abra o filtro de estado e escolha o \textbf{Paraná}: ``Eu posso escolher um estado, e todos os números e gráficos são refeitos só para ele. E o filtro fica no próprio link, então se eu mandar esse endereço para alguém, a pessoa vê exatamente isso.'' Clique em \textbf{Tabela} num gráfico e mostre o \textbf{CSV}: ``E todo gráfico mostra a tabela com os números e deixa baixar os dados.'' Limpe o filtro (volte para Brasil).
  \item \textbf{Onde} \hfill \textcolor{cinza}{40 s · aba 3}\\
  ``Aqui é o mapa por estado.'' Clique num estado (o \textbf{Paraná} de novo, ou o seu): ``E dá para entrar em qualquer estado e ver os municípios. Cada bolha é um município, e clicando nela abre a ficha dele.''
  \item \textbf{Método} \hfill \textcolor{cinza}{40 s · última aba}\\
  ``E essa é a parte de que eu mais gosto. É aquele filtro que eu mostrei no começo: a hierarquia da CBO, do grande grupo até a ocupação, e o tamanho de cada pedaço é o número de vínculos.'' Clique num anel para descer um nível. Troque para \textbf{Atividades (CNAE)}: ``E aqui é a mesma coisa para as atividades das empresas. Então qualquer pessoa consegue ver exatamente o que eu contei como TI.'' Fechamento: ``E o site não guarda os dados: ele lê direto o que o pipeline publica. Então, quando sai um mês novo do CAGED, o painel já mostra sozinho.''
\end{enumerate}

\textbf{Alt+Tab} de volta para o Impress, um clique no console e avance para o \textbf{19} (Considerações finais).

\begin{tcolorbox}[colback=reserva, colframe=reserva, boxsep=2pt, left=6pt, right=6pt]
\small\textbf{Se o site não abrir:} fique no slide 18 e leia o trecho entre colchetes da nota (o endereço está no slide, e o resumo das quatro telas).\\[3pt]
\textbf{Gráfico demorando:} fale por cima e siga para a próxima aba; não espere mais que 5 segundos. \textbf{Faltando tempo:} pule a ficha do município e a troca para CNAE; o Método nunca fica de fora, porque fecha com o slide 6.
\end{tcolorbox}
"""

blocos, acumulado = [], 0.0
tempos = []
for n, slide in enumerate(prs.slides, 1):
    fala = slide.notes_slide.notes_text_frame.text.strip() if slide.has_notes_slide else ""
    minutos = DEMO_MIN if n == SLIDE_DEMO else len(fala.split()) / PPM
    acumulado += minutos
    tempos.append((n, minutos, acumulado))
    rotulo, frase = titulo(slide)
    if n == len(prs.slides) and not frase:
        frase = rotulo
    img = (pasta / f"s-{n:02d}.png").as_posix()
    corpo = esc(fala).replace("\n", "\n\n")
    if n == SLIDE_DEMO:
        corpo = "{\\small\\setlength{\\parskip}{2pt}\n" + corpo + "\\par}"
    cab = (f"\\textcolor{{cinza}}{{\\footnotesize SLIDE {n} · {esc(rotulo.upper())}}}\\\\[2pt]"
           f"{{\\large\\bfseries {esc(frase)}}}\\\\[6pt]"
           f"\\textcolor{{destaque}}{{\\small {'Demonstração ao vivo · ' if n == SLIDE_DEMO else ''}"
           f"{mmss(minutos)} · termina em {mmss(acumulado)}}}")
    blocos.append(f"""
\\noindent\\begin{{minipage}}{{\\textwidth}}\\setlength{{\\parskip}}{{4pt}}
\\begin{{minipage}}[t]{{0.36\\textwidth}}\\vspace{{0pt}}
\\includegraphics[width=\\linewidth]{{{img}}}
\\end{{minipage}}\\hfill
\\begin{{minipage}}[t]{{0.6\\textwidth}}\\vspace{{0pt}}
{cab}
\\end{{minipage}}\\par\\vspace{{8pt}}
{corpo}
\\par\\vspace{{6pt}}\\noindent\\textcolor{{linha}}{{\\rule{{\\textwidth}}{{0.4pt}}}}
\\end{{minipage}}\\par\\vspace{{12pt}}
""")

total = acumulado
links = [("Visão geral", "https://mercadotech.pages.dev/"),
         ("Crescimento", "https://mercadotech.pages.dev/crescimento"),
         ("Onde", "https://mercadotech.pages.dev/onde"),
         ("Equidade", "https://mercadotech.pages.dev/equidade"),
         ("Método", "https://mercadotech.pages.dev/metodo")]
lista_links = "\n".join(f"  \\item \\textbf{{{a}}}: \\url{{{u}}}" for a, u in links)
metade = (len(tempos) + 1) // 2
celulas = [f"{n} & {mmss(m)} & {mmss(a)}" for n, m, a in tempos]
tabela_tempos = " \\\\\n".join(
    celulas[i] + (" & " + celulas[i + metade] if i + metade < len(celulas) else " & & &")
    for i in range(metade))

tex = rf"""\documentclass[12pt,a4paper]{{article}}
\usepackage[margin=1.8cm]{{geometry}}
\usepackage{{fontspec}}
\setmainfont{{Segoe UI}}[BoldFont={{Segoe UI Bold}}, ItalicFont={{Segoe UI Italic}}]
\usepackage[portuguese]{{babel}}
\usepackage{{graphicx,xcolor,enumitem,multicol}}
\usepackage[most]{{tcolorbox}}
\usepackage[hidelinks]{{hyperref}}
\usepackage{{xurl}}
\definecolor{{cinza}}{{HTML}}{{6B7280}}
\definecolor{{destaque}}{{HTML}}{{B45309}}
\definecolor{{linha}}{{HTML}}{{D1D5DB}}
\definecolor{{reserva}}{{HTML}}{{FEF3C7}}
\setlength{{\parindent}}{{0pt}}
\setlength{{\parskip}}{{4pt}}
\linespread{{1.15}}
\pagestyle{{plain}}
\begin{{document}}

{{\footnotesize\textcolor{{cinza}}{{DEFESA DO TCC 2 · 02/12/2026 · ONLINE · 20 MINUTOS}}}}\\[4pt]
{{\LARGE\bfseries Roteiro da apresentação}}\\[4pt]
Análise, Visualização e Previsão do Mercado de Tecnologia no Brasil

\vspace{{6pt}}
Fala estimada a {PPM} palavras por minuto, com {mmss(DEMO_MIN)} de demonstração no slide {SLIDE_DEMO}: \textbf{{{mmss(total)} no total}}, deixando cerca de {mmss(20 - total)} de folga.

\section*{{Antes de começar (15 minutos antes)}}
\begin{{itemize}}[leftmargin=1.4em, itemsep=2pt]
  \item Teste câmera, microfone e compartilhamento de tela.
  \item Abra o site numa aba só e passe por estas telas, escolhendo o Paraná no filtro, clicando num estado no mapa e trocando para CNAE no Método, para tudo ficar carregado (depois limpe o filtro e volte para a visão geral). Teste uma vez com o Wi-Fi desligado:
  \begin{{enumerate}}[itemsep=1pt]
{lista_links}
  \end{{enumerate}}
  \item Feche as outras abas e as notificações (e-mail, WhatsApp, Telegram).
  \item Zoom do navegador em 125\%.
  \item Win+P em \textbf{{Estender}}. No Impress (Apresentação de slides › Configurações): tela de apresentação em \textit{{Automático externo}}, console do apresentador em \textit{{Tela cheia}} e \textit{{Manter apresentação sempre em primeiro plano}} desmarcado. F5: slides no monitor, console com as notas no notebook.
  \item Na chamada, compartilhe \textbf{{só a tela do monitor}}, nunca a do notebook. O navegador da demo fica no monitor.
  \item Na demo, Alt+Tab para o navegador; na volta, Alt+Tab para o Impress e um clique no console antes de avançar. Nas perguntas, Esc encerra e a chamada volta à frente.
\end{{itemize}}

\section*{{Tempo por slide}}
{{\small
\begin{{tabular}}{{rrr@{{\hspace{{3em}}}}rrr}}
\textbf{{Slide}} & \textbf{{Fala}} & \textbf{{Fim}} & \textbf{{Slide}} & \textbf{{Fala}} & \textbf{{Fim}} \\
{tabela_tempos} \\
\end{{tabular}}}}\par\vspace{{8pt}}
\textcolor{{cinza}}{{\small Se no fim do slide 10 o relógio passar de {mmss(tempos[9][2] + 1)}, encurte as falas dos slides 14 e 15.}}

\newpage
{''.join(blocos)}
\end{{document}}
"""
saida.write_text(tex, encoding="utf-8")
print(f"total {mmss(total)}; gravado {saida}")
