import pandas as pd
m=pd.read_csv('itens_metricas.csv')
def n(v,d=3):
    s=f'{v:.{d}f}'.replace('.','{,}')
    return f'${s}$'
eixo={'brasil':'BR','global':'GL'}
nome={'facil':'Fácil','medio':'Médio','dificil':'Difícil'}
bl={'compreender':'Compreender','analisar':'Analisar','avaliar':'Avaliar'}
order=['facil','medio','dificil']
L=[]
L.append(r'''\begin{table}[htb]
\centering
\caption{Taxas de acerto simuladas dos itens gerados por faixa de habilidade, no limiar $\theta = \pm 0{,}5$}
\label{tab:sim20-itens}
\small
\begin{tabular}{llcccccc}
\toprule
Item & Eixo & Baixa & Média & Alta & $D$ & $r_{pb}$ & $\hat{b}$ (DP) \\
\midrule''')
for nv in order:
    s=m[m.nivel==nv].sort_values('b_mean')
    for _,r in s.iterrows():
        L.append(f"{r.spec_id} & {eixo[r.eixo]} & {n(r['baixa_0.5'])} & {n(r['media_0.5'])} & {n(r['alta_0.5'])} & {n(r['D_0.5'])} & {n(r.rpb)} & {n(r.b_mean,2)} ({n(r.b_std,2)}) \\\\")
    g=s[['baixa_0.5','media_0.5','alta_0.5','D_0.5','rpb','b_mean']].mean()
    L.append(r'\midrule')
    L.append(f"\\multicolumn{{2}}{{l}}{{{nome[nv]} ({len(s)} itens)}} & {n(g['baixa_0.5'])} & {n(g['media_0.5'])} & {n(g['alta_0.5'])} & {n(g['D_0.5'])} & {n(g.rpb)} & {n(g.b_mean,2)} \\\\")
    L.append(r'\midrule' if nv!='dificil' else '')
g=m[['baixa_0.5','media_0.5','alta_0.5','D_0.5','rpb','b_mean']].mean()
L.append(r'\midrule')
L.append(f"\\multicolumn{{2}}{{l}}{{Global (20 itens)}} & {n(g['baixa_0.5'])} & {n(g['media_0.5'])} & {n(g['alta_0.5'])} & {n(g['D_0.5'])} & {n(g.rpb)} & {n(g.b_mean,2)} \\\\")
L.append(r'''\bottomrule
\end{tabular}
\par\smallskip
\parbox{\linewidth}{\footnotesize Nota: Item: identificador da especificação (habilidade, dificuldade-alvo e eixo). BR: Brasil; GL: global. Faixas: baixa ($\theta < -0{,}5$; $295$ estudantes), média ($-0{,}5 \le \theta \le 0{,}5$; $394$) e alta ($\theta > 0{,}5$; $311$). $D$: diferença entre as taxas das faixas alta e baixa. $r_{pb}$: correlação ponto-bisserial entre acerto e $\theta$ ($n = 1.000$). $\hat{b}$: parâmetro de dificuldade retornado pelo agente simulador, média (desvio padrão) dos $20$ lotes. Itens ordenados por $\hat{b}$ dentro de cada nível.}
\fonte{Elaborada pelo autor (2026).}
\end{table}''')
open('tab_itens_05.tex','w').write('\n'.join(x for x in L if x!=''))

# by level x limiar
L=[r'''\begin{table}[htb]
\centering
\caption{Taxas de acerto simuladas médias dos itens gerados por limiar e dificuldade-alvo}
\label{tab:sim20-niveis}
\small
\begin{tabular}{llccccc}
\toprule
Limiar & Nível & Baixa & Média & Alta & $D$ & Monotônicos \\
\midrule''']
cnt={0.5:'295/394/311',1.0:'171/692/137',1.5:'64/880/56'}
for lim in [0.5,1.0,1.5]:
    first=True
    for nv in order+['global']:
        s=m if nv=='global' else m[m.nivel==nv]
        g=s[[f'baixa_{lim}',f'media_{lim}',f'alta_{lim}',f'D_{lim}']].mean()
        lab=f"$\\theta = \\pm {str(lim).replace('.','{,}')}$" if first else ''
        first=False
        nm='Global' if nv=='global' else nome[nv]
        L.append(f"{lab} & {nm} & {n(g[f'baixa_{lim}'])} & {n(g[f'media_{lim}'])} & {n(g[f'alta_{lim}'])} & {n(g[f'D_{lim}'])} & ${int(s[f'mono_{lim}'].sum())}/{len(s)}$ \\\\")
    L.append(r'\midrule' if lim!=1.5 else '')
L.append(r'''\bottomrule
\end{tabular}
\par\smallskip
\parbox{\linewidth}{\footnotesize Nota: Monotônicos: itens cuja taxa simulada cresceu estritamente da faixa baixa para a média e da média para a alta. Estudantes por faixa (baixa/média/alta): $295/394/311$ ($\pm 0{,}5$), $171/692/137$ ($\pm 1{,}0$) e $64/880/56$ ($\pm 1{,}5$).}
\fonte{Elaborada pelo autor (2026).}
\end{table}''')
open('tab_niveis.tex','w').write('\n'.join(x for x in L if x!=''))

# pairs
pairs=[('H11-M','H11-M-BR','H11-M-GL'),('H11-M','H11-M-BR3','H11-M-GL'),('H15-M','H15-M-BR','H15-M-GL'),('H15-M','H15-M-BR2','H15-M-GL'),('H5-M','H5-M-BR','H5-M-GL'),('H11-D','H11-D-BR','H11-D-GL'),('H15-D','H15-D-BR','H15-D-GL'),('H23-D','H23-D-BR','H23-D-GL')]
mi=m.set_index('spec_id')
L=[r'''\begin{table}[htb]
\centering
\caption{Taxas de acerto simuladas nos pares de itens com mesma habilidade e dificuldade-alvo, por eixo}
\label{tab:sim20-pares}
\small
\begin{tabular}{llcclcc}
\toprule
Par & Item BR & $P_{sim}$ & $\hat{b}$ & Item GL & $P_{sim}$ & $\hat{b}$ \\
\midrule''']
rows=[]
for p,br,gl in pairs:
    a,b=mi.loc[br],mi.loc[gl]
    L.append(f"{p} & {br} & {n(a.P)} & {n(a.b_mean,2)} & {gl} & {n(b.P)} & {n(b.b_mean,2)} \\\\")
    rows.append((p,br,gl,a.P-b.P))
L.append(r'''\bottomrule
\end{tabular}
\par\smallskip
\parbox{\linewidth}{\footnotesize Nota: $P_{sim}$: taxa de acerto simulada sobre os $1.000$ estudantes. $\hat{b}$: média do parâmetro retornado pelo agente simulador nos $20$ lotes. Nos pares H11-M e H15-M, duas especificações do eixo Brasil foram aprovadas e ambas são comparadas ao mesmo item do eixo global.}
\fonte{Elaborada pelo autor (2026).}
\end{table}''')
open('tab_pares.tex','w').write('\n'.join(L))
for r in rows: print(r[0],r[1],r[2],round(r[3],3))

# apendice per item 1.0 and 1.5
L=[r'''\begin{table}[htb]
\centering
\caption{Taxas de acerto simuladas dos itens gerados por faixa de habilidade, nos limiares $\theta = \pm 1{,}0$ e $\theta = \pm 1{,}5$}
\label{tab:sim20-itens-apendice}
\small
\begin{tabular}{lcccccccc}
\toprule
& \multicolumn{4}{c}{$\theta = \pm 1{,}0$} & \multicolumn{4}{c}{$\theta = \pm 1{,}5$} \\
\cmidrule(lr){2-5}\cmidrule(lr){6-9}
Item & Baixa & Média & Alta & $D$ & Baixa & Média & Alta & $D$ \\
\midrule''']
for nv in order:
    s=m[m.nivel==nv].sort_values('b_mean')
    for _,r in s.iterrows():
        L.append(f"{r.spec_id} & "+' & '.join(n(r[f'{c}_{lim}']) for lim in [1.0,1.5] for c in ['baixa','media','alta','D'])+r' \\')
    if nv!='dificil': L.append(r'\midrule')
L.append(r'''\bottomrule
\end{tabular}
\par\smallskip
\parbox{\linewidth}{\footnotesize Nota: Estudantes por faixa (baixa/média/alta): $171/692/137$ ($\pm 1{,}0$) e $64/880/56$ ($\pm 1{,}5$). Itens agrupados por dificuldade-alvo (fácil, médio, difícil) e ordenados por $\hat{b}$.}
\fonte{Elaborada pelo autor (2026).}
\end{table}''')
open('tab_itens_apendice.tex','w').write('\n'.join(L))
