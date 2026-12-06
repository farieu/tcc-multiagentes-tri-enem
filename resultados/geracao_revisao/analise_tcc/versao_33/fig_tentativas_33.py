import json, collections, matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
D=json.load(open('consolidado_33.json'))
T=[1,2,3]; n=collections.Counter(); ap=collections.Counter(); rej=collections.Counter()
for d in D:
    for l in d['logs']:
        t=l['tentativa']; n[t]+=1; ap[t]+=bool(l['aprovado'])
        for g,k in (('Bloom','bloom_ok'),('Habilidade','hab_ok'),('Ética','etica_ok'),('Técnica','tecnica_ok')):
            if l[k] is False: rej[g,t]+=1
N=n[1]
TXT='#191919'; TXT2='#666666'; GRID='#e6e6e6'
BLUE='#257de0'; ORANGE='#f47230'; GRAY='#c7c7c7'
plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.edgecolor':'#bdbdbd','axes.labelcolor':TXT,'xtick.color':TXT2,'ytick.color':TXT2,'text.color':TXT})
fig,(a,b)=plt.subplots(1,2,figsize=(11,4.6),gridspec_kw={'width_ratios':[1,1.3],'wspace':0.25})
# (a)
w=0.58; cum=0
for t in T:
    ok=ap[t]; seg2=n[t]-ok; c2=ORANGE if t==3 else GRAY
    a.bar(t,ok,w,color=BLUE,edgecolor='white',linewidth=2)
    a.bar(t,seg2,w,bottom=ok,color=c2,edgecolor='white',linewidth=2)
    a.text(t,ok/2,str(ok),ha='center',va='center',color='white',fontweight='bold')
    a.text(t,ok+seg2/2,str(seg2),ha='center',va='center',color=TXT if t<3 else 'white',fontweight='bold')
    a.text(t,n[t]+0.8,f'n = {n[t]}',ha='center',va='bottom',fontsize=9,color=TXT2)
    cum+=ok
a.set_xticks(T,[f'{t}ª tentativa' for t in T])
# aprovação acumulada como linha discreta abaixo dos rótulos
cum=0
for t in T:
    cum+=ap[t]
    a.text(t,-4.6,f'{cum} de {N}\n({100*cum/N:.0f} %)',ha='center',va='top',fontsize=8.5,color=BLUE,fontweight='bold')
a.text(0.42,-4.6,'Aprovados\nacumulados',ha='right',va='top',fontsize=8.5,color=BLUE)
a.set_xlim(0.45,3.55); a.set_ylim(0,40); a.set_yticks(range(0,36,5)); a.set_ylabel('Itens avaliados na tentativa')
a.yaxis.grid(True,color=GRID,lw=.8); a.set_axisbelow(True)
for s in ('top','right'): a.spines[s].set_visible(False)
a.legend(handles=[Patch(color=BLUE,label='Aprovado'),Patch(color=GRAY,label='Reprovado, regenerado'),Patch(color=ORANGE,label='Reprovado no limite')],
         loc='upper right',frameon=False,fontsize=8.5,handlelength=1.2)
a.set_title('(a) Desfecho dos itens em cada tentativa',loc='left',fontsize=11,color=TXT)
# (b)
G=['Bloom','Habilidade','Ética']; RAMP=['#84b9f3','#2370cd','#0e3d7e']; bw=0.26
for j,t in enumerate(T):
    xs=[i+(j-1)*bw for i in range(len(G))]; vs=[rej[g,t] for g in G]
    b.bar(xs,vs,bw,color=RAMP[j],edgecolor='white',linewidth=1.5,label=f'{t}ª tentativa ({n[t]} itens avaliados)')
    for x,v in zip(xs,vs): b.text(x,v+0.3,f'{v}/{n[t]}',ha='center',va='bottom',fontsize=8,color=TXT2)
b.set_xticks(range(len(G)),['Revisor\nde Bloom','Revisor\nde habilidade','Revisor\nde ética'])
b.set_ylim(0,18); b.set_yticks(range(0,16,5))
b.set_ylabel('Itens reprovados pelo revisor'); b.yaxis.grid(True,color=GRID,lw=.8); b.set_axisbelow(True)
for s_ in ('top','right'): b.spines[s_].set_visible(False)
b.legend(frameon=False,fontsize=8.5,loc='upper right')
b.set_title('(b) Reprovações por revisor em cada tentativa',loc='left',fontsize=11,color=TXT)
for ext in ('png','pdf'): fig.savefig(f'/mnt/user-data/outputs/res33/figura_tentativas_revisores_33.{ext}',dpi=300,bbox_inches='tight',facecolor='white')
