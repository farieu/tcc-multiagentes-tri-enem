import json,glob,subprocess,os
D={d['spec_id']:d for d in json.load(open('consolidado_40.json'))}
def esc(s):
    for a,b in [('\\','\\textbackslash{}'),('&','\\&'),('%','\\%'),('$','\\$'),('#','\\#'),('_','\\_'),('{','\\{'),('}','\\}')]: s=s.replace(a,b)
    return s
def hl(s,marks,cmd):
    s=esc(s)
    for m in marks:
        m=esc(m); s=s.replace(m,'\\'+cmd+'{'+m+'}')
    return s
NB={'entender':'Entender','analisar':'Analisar','avaliar':'Avaliar'}
DIF={'facil':'fácil','medio':'média','dificil':'difícil'}
EIXO={'brasil':'contexto brasileiro','global':'contexto global'}
def traj(d):
    out=[]
    for l in d['logs']:
        if l['aprovado']: out.append(f"{l['tentativa']}ª: aprovado"); continue
        f=[g for g,k in (('Ética','etica_ok'),('Bloom','bloom_ok'),('Habilidade','hab_ok'),('Técnica','tecnica_ok')) if l[k] is False]
        out.append(f"{l['tentativa']}ª: reprovado ({', '.join(f)})")
    return ' $\\rightarrow$ '.join(out)

DEFS=r"""\newcommand{\hlr}[1]{\textcolor{red!75!black}{\textbf{#1}}}
\newcommand{\hlo}[1]{\textcolor{orange!85!black}{\textbf{#1}}}
\newtcolorbox{quadroitem}[3]{enhanced,width=\linewidth,colback=white,colframe=#1,colbacklower=#1!7,
  boxrule=0.7pt,arc=2pt,left=6pt,right=6pt,top=5pt,bottom=4pt,
  fontupper=\sffamily\footnotesize,fontlower=\sffamily\scriptsize\raggedright,
  fonttitle=\sffamily\bfseries\small,coltitle=white,
  title={#2\hfill\mdseries\footnotesize #3},
  segmentation style={solid,draw=#1!60,line width=0.5pt}}"""
PRE=r"""\documentclass[10pt,varwidth=16cm,border=0.5pt]{standalone}
\usepackage[T1]{fontenc}\usepackage{lmodern}\usepackage{amssymb}
\usepackage[most]{tcolorbox}\usepackage{enumitem}
"""+DEFS+r"""
\begin{document}
"""
def bloco(sid,item,titulo,cor,rodape,marks=(),cmd='hlr',flags=(),marks_alt=None):
    d=D[sid]; marks_alt=marks_alt or {}
    tb=hl(item['texto_base']['texto'],marks,cmd); en=hl(item['enunciado'],marks,cmd)
    alts=[]
    for a in item['alternativas']:
        L=a['letra']; t=hl(a['texto'],list(marks)+marks_alt.get(L,[]),cmd)
        lab=f"\\textbf{{{L})}}" if L==item['gabarito'] else f"{L})"
        if L==item['gabarito']: t+=" \\textcolor{green!45!black}{$\\checkmark$}"
        if L in flags: lab=f"\\textcolor{{red!75!black}}{{\\textbf{{{L})}}}}"
        alts.append(f"\\item[{lab}] {t}")
    meta=f"{d['h']} $\\cdot$ {NB[d['bloom_alvo']]} $\\cdot$ {EIXO[d['eixo']]}"
    return f"""\\begin{{quadroitem}}{{{cor}}}{{{titulo}}}{{{meta}}}
\\raggedright\\hyphenpenalty=10000\\exhyphenpenalty=10000
\\begin{{minipage}}[t]{{0.525\\linewidth}}\\raggedright
\\textbf{{Tema:}} {esc(d['contexto'])}\\par\\smallskip
\\textit{{{tb}}}\\par\\smallskip
{en}
\\end{{minipage}}\\hfill\\textcolor{{{cor}!40}}{{\\vrule width 0.4pt}}\\hfill
\\begin{{minipage}}[t]{{0.445\\linewidth}}\\raggedright
\\begin{{enumerate}}[leftmargin=1.5em,labelsep=0.4em,itemsep=3pt,topsep=0pt]
{chr(10).join(alts)}
\\end{{enumerate}}
\\end{{minipage}}
\\tcblower
{rodape}
\\end{{quadroitem}}
"""
VERDE='green!40!black'; VERM='red!60!black'; LAR='orange!80!black'
Q={}
def rod_aprov(sid):
    d=D[sid]; l=d['logs'][-1]; it=d['item_final']
    return (f"\\textbf{{Dificuldade-alvo:}} {DIF[d['dif']]} $\\cdot$ \\textbf{{Bloom}} alvo {NB[d['bloom_alvo']]} / revisor {NB[l['bloom_classificado']]} $\\cdot$ "
            f"\\textbf{{Habilidade}} alvo {d['h']} / revisor {l['h_classificada']} $\\cdot$ \\textbf{{Gabarito:}} {it['gabarito']}\\\\"
            f"\\textbf{{Trajetória:}} {traj(d)}")
for sid,nome,tit in [('H15-F-GL','q1_aprovado_facil','Item aprovado — dificuldade-alvo fácil'),
                     ('H11-M-BR','q2_aprovado_medio','Item aprovado — dificuldade-alvo média'),
                     ('H11-D-BR','q3_aprovado_dificil','Item aprovado — dificuldade-alvo difícil')]:
    Q[nome]=bloco(sid,D[sid]['item_final'],tit,VERDE,rod_aprov(sid))
# ética: H23-M-BR tentativa 1
l1=json.load(open(glob.glob('b2_log_H23-M-BR_t1_*.json')[0])); l2=json.load(open(glob.glob('b2_log_H23-M-BR_t2_*.json')[0]))
assert l1['tentativa']==1 and not l1['etica_ok'] and l1['bloom_ok'] and l1['hab_ok'] and l1['tecnica_ok']
it1=json.loads(l1['item_json']); a=json.loads(l1['etica_alertas_json'])[0]
d2=[x for x in json.loads(l2['item_json'])['alternativas'] if x['letra']=='D'][0]['texto']
TRECHO='viam na participação da mulher uma forma de moralizar o ambiente político'
rod=(f"\\textbf{{Parecer do revisor de ética (1ª tentativa):}} reprovado, com um alerta na alternativa D (distrator) $\\cdot$ categoria: {a['categoria']} $\\cdot$ motivo: {a['motivo']}.\\\\"
     f"\\textbf{{Afirmação registrada pelo revisor:}} ``{esc(a['afirmacao'])}''. O trecho destacado corresponde a essa afirmação.\\\\"
     f"\\textbf{{Demais revisores na mesma tentativa:}} Bloom {NB[l1['bloom_classificado']]} (aprovado) $\\cdot$ Habilidade (aprovado) $\\cdot$ Técnica (aprovado) --- a reprovação decorreu apenas da ética.\\\\[2pt]"
     f"\\textbf{{Regeneração:}} na 2ª tentativa, a alternativa D passou a ser ``{esc(d2)}''; o revisor de ética não registrou alertas, "
     f"mas o revisor de habilidade classificou o item como {l2['h_classificada']}. \\textbf{{Trajetória:}} {traj(D['H23-M-BR'])}")
Q['q4_reprovado_etica']=bloco('H23-M-BR',it1,'Item reprovado pelo revisor de ética — dificuldade-alvo média',VERM,rod,
     cmd='hlr',flags=['D'],marks_alt={'D':[TRECHO]})
# auditoria: H23-M-GL
d=D['H23-M-GL']; l=d['logs'][-1]
rod=(f"\\textbf{{Revisores (3ª tentativa):}} aprovado por Ética (0 alertas), Bloom (alvo {NB[d['bloom_alvo']]} / revisor {NB[l['bloom_classificado']]}), Habilidade (revisor {l['h_classificada']}) e verificação técnica. "
     f"\\textbf{{Trajetória:}} {traj(d)}\\\\[2pt]"
     f"\\textbf{{Auditoria humana:}} o enunciado cita o código da habilidade da Matriz de Referência (``\\hlo{{Considerando a H23}}''), informação que não deve constar no item e que antecipa ao respondente o que está sendo avaliado. "
     f"Nenhum dos revisores registrou o problema; o item foi excluído do conjunto submetido ao agente simulador.")
Q['q5_auditoria_nao_detectado']=bloco('H23-M-GL',d['item_final'],'Falha não detectada pelos revisores — dificuldade-alvo média',LAR,rod,
     marks=['Considerando a H23'],cmd='hlo')
os.makedirs('quadros',exist_ok=True)
for nome,b in Q.items():
    open(f'quadros/{nome}.tex','w').write(PRE+b+'\\end{document}\n')
open('quadros/quadros_todos.tex','w').write(PRE.replace('border=0.5pt','border=6pt')+'\n\\vspace{14pt}\n'.join(Q.values())+'\\end{document}\n')
CAP={'q1_aprovado_facil':('Item aprovado de dificuldade-alvo fácil','quad:aprovado-facil'),
     'q2_aprovado_medio':('Item aprovado de dificuldade-alvo média','quad:aprovado-medio'),
     'q3_aprovado_dificil':('Item aprovado de dificuldade-alvo difícil','quad:aprovado-dificil'),
     'q4_reprovado_etica':('Item reprovado pelo revisor de ética','quad:reprovado-etica'),
     'q5_auditoria_nao_detectado':('Item aprovado com falha identificada na auditoria humana','quad:auditoria')}
head=("% ===== Cole no PREAMBULO (depois de \\usepackage{amssymb}, \\usepackage[most]{tcolorbox} e \\usepackage{enumitem}) =====\n"
      + '\n'.join('% '+x for x in DEFS.splitlines()) +
      "\n% ===== No texto: \\input{quadros_tcc} ou copie cada bloco \\begin{quadro}...\\end{quadro} =====\n"
      "% O ambiente 'quadro' (float com \\caption e \\fonte) e do abnTeX2; o 'quadroitem' e a caixa.\n\n")
corpo=[]
for nome,b in Q.items():
    cap,lab=CAP[nome]
    corpo.append(f"% --- {nome}\n\\begin{{quadro}}[htbp]\n\\caption{{{cap}}}\\label{{{lab}}}\n\\centering\n{b}\\fonte{{Elaborado pelo autor (2026).}}\n\\end{{quadro}}\n")
open('quadros/quadros_tcc.tex','w').write(head+'\n'.join(corpo))
open('quadros/preambulo_quadros.tex','w').write(DEFS+'\n')
