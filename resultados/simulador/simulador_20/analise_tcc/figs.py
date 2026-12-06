import pandas as pd, numpy as np, matplotlib
matplotlib.use('Agg'); import matplotlib.pyplot as plt
m=pd.read_csv('itens_metricas.csv')
cor={'facil':'#257de0','medio':'#f47230','dificil':'#00b894'}
mk={'facil':'o','medio':'s','dificil':'^'}
nome={'facil':'Fácil','medio':'Médio','dificil':'Difícil'}
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':'#9c9c9c','axes.labelcolor':'#333','xtick.color':'#555','ytick.color':'#555'})
fig,axs=plt.subplots(1,3,figsize=(10,3.6),sharey=True)
x=[0,1,2]
for ax,nv in zip(axs,['facil','medio','dificil']):
    s=m[m.nivel==nv]
    for _,r in s.iterrows():
        y=[r['baixa_0.5'],r['media_0.5'],r['alta_0.5']]
        ax.plot(x,y,color=cor[nv],lw=1,alpha=.45,marker=mk[nv],ms=4)
    mean=s[['baixa_0.5','media_0.5','alta_0.5']].mean().values
    ax.plot(x,mean,color='#222',lw=2,marker=mk[nv],ms=8,mfc=cor[nv],mec='#222',label='Média do nível')
    for xi,v in zip(x,mean): ax.annotate(f'{v:.3f}'.replace('.',','),(xi,v),textcoords='offset points',xytext=(14 if xi==0 else 0,-16 if xi==0 else 9),ha='center',fontsize=8.5,color='#222')
    ax.axhline(.2,ls='--',lw=1,color='#9c9c9c'); 
    ax.set_title(f'{nome[nv]} ({len(s)} itens)',fontsize=10.5,color='#222')
    ax.set_xticks(x,['Baixa','Média','Alta']); ax.set_xlabel('Faixa de habilidade ($\\theta = \\pm 0{,}5$)')
    ax.grid(axis='y',color='#e6e6e6',lw=.8); ax.set_axisbelow(True)
    for sp in ['top','right']: ax.spines[sp].set_visible(False)
    ax.set_ylim(0,1.05)
axs[0].set_ylabel('Taxa de acerto simulada')
axs[0].text(2.05,.205,'acerto casual (0,20)',fontsize=7.5,color='#777',ha='right',va='bottom')
h=[plt.Line2D([],[],color='#888',lw=1,alpha=.6,label='Item'),plt.Line2D([],[],color='#222',lw=2,label='Média do nível')]
fig.legend(handles=h,loc='upper center',ncol=2,frameon=False,bbox_to_anchor=(.5,1.02),fontsize=9)
fig.tight_layout(rect=(0,0,1,.95))
# decimal comma on y
for ax in axs: ax.yaxis.set_major_formatter(matplotlib.ticker.FuncFormatter(lambda v,p: f'{v:.1f}'.replace('.',',')))
fig.savefig('fig_faixas_itens_gerados.pdf',bbox_inches='tight'); fig.savefig('fig_faixas_itens_gerados.png',dpi=200,bbox_inches='tight')

fig,ax=plt.subplots(figsize=(6,4))
for nv in ['facil','medio','dificil']:
    s=m[m.nivel==nv]
    ax.errorbar(s.b_mean,s.P,xerr=s.b_std,fmt=mk[nv],color=cor[nv],ms=7,mec='white',mew=.8,elinewidth=.8,capsize=0,alpha=.95,label=nome[nv])
for _,r in m[m.spec_id.isin(['H23-D-GL','H23-D-BR'])].iterrows():
    ax.annotate(r.spec_id,(r.b_mean,r.P),textcoords='offset points',xytext=(6,4),fontsize=7.5,color='#444')
ax.set_xlabel('$b$ estimado pelo agente simulador (média dos 20 lotes $\\pm$ DP)')
ax.set_ylabel('Taxa de acerto simulada (1.000 estudantes)')
ax.legend(title='Dificuldade-alvo',frameon=False,fontsize=8.5,title_fontsize=8.5)
ax.grid(color='#e6e6e6',lw=.8); ax.set_axisbelow(True)
for sp in ['top','right']: ax.spines[sp].set_visible(False)
f=matplotlib.ticker.FuncFormatter(lambda v,p: f'{v:g}'.replace('.',',').replace('-','−'))
ax.xaxis.set_major_formatter(f); ax.yaxis.set_major_formatter(f)
fig.tight_layout(); fig.savefig('fig_b_agente_vs_acerto.pdf',bbox_inches='tight'); fig.savefig('fig_b_agente_vs_acerto.png',dpi=200,bbox_inches='tight')
