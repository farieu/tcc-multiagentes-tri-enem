import pandas as pd, re
m=pd.read_csv('itens_metricas.csv')
def f(v): s=f'{v:.3f}'.replace('.',','); return s
m['hn']=m.hab.str[1:].astype(int)
order={'facil':0,'medio':1,'dificil':2}; m['o']=m.nivel.map(order)
m=m.sort_values(['o','hn','eixo','spec_id'])
nv={'facil':'F','medio':'M','dificil':'D'}; ex={'brasil':'BR','global':'GL'}
cols=[f'{c}_{L}' for L in [0.5,1.0,1.5] for c in ['baixa','media','alta']]
out=[r'''\begin{table}[H]
\footnotesize
\setlength{\tabcolsep}{4pt}
\centering
\caption{Taxas de acerto simuladas dos itens gerados por faixa de habilidade, nos limiares $\theta = \pm$0,5, $\pm$1,0 e $\pm$1,5}
\label{tab:gerados-faixas}
\begin{tabular}{lccccccccccc}
\toprule
 & & & \multicolumn{3}{c}{\textbf{$\theta = \pm$0,5}} & \multicolumn{3}{c}{\textbf{$\theta = \pm$1,0}} & \multicolumn{3}{c}{\textbf{$\theta = \pm$1,5}} \\
\cmidrule(lr){4-6} \cmidrule(lr){7-9} \cmidrule(lr){10-12}
\textbf{Item} & \textbf{Nível} & \textbf{Eixo} & Baixa & Média & Alta & Baixa & Média & Alta & Baixa & Média & Alta \\
\midrule''']
prev=None
for _,r in m.iterrows():
    if prev is not None and r.nivel!=prev: out.append(r'\addlinespace')
    prev=r.nivel
    out.append(f"{r.spec_id} & {nv[r.nivel]} & {ex[r.eixo]} & "+' & '.join(f(r[c]) for c in cols)+r' \\')
out.append(r'\midrule')
for k,lab in [('facil','Fácil (3 itens)'),('medio','Médio (10 itens)'),('dificil','Difícil (7 itens)')]:
    g=m[m.nivel==k][cols].mean()
    out.append(f"\\multicolumn{{3}}{{l}}{{\\textit{{{lab}}}}} & "+' & '.join(f(g[c]) for c in cols)+r' \\')
out.append(r'\addlinespace')
for k,lab in [('brasil','Brasil (11 itens)'),('global','Global (9 itens)')]:
    g=m[m.eixo==k][cols].mean()
    out.append(f"\\multicolumn{{3}}{{l}}{{\\textit{{Eixo {lab}}}}} & "+' & '.join(f(g[c]) for c in cols)+r' \\')
out.append(r'\addlinespace')
g=m[cols].mean()
out.append(r"\multicolumn{3}{l}{\textit{Todos (20 itens)}} & "+' & '.join(f(g[c]) for c in cols)+r' \\')
out.append(r'''\bottomrule
\end{tabular}
\nota{F: fácil; M: médio; D: difícil (dificuldade-alvo da especificação). BR: Brasil; GL: global. Faixas: baixa ($\theta < -L$), média ($-L \le \theta \le L$) e alta ($\theta > L$), com $295/394/311$ estudantes no limiar $\pm$0,5, $171/692/137$ no $\pm$1,0 e $64/880/56$ no $\pm$1,5.}
\fonte{Elaborada pelo autor (2026).}
\end{table}''')
open('tab_gerados_faixas.tex','w').write('\n'.join(out))
