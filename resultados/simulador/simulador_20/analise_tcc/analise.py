import json, pandas as pd, numpy as np
from scipy import stats
U='/mnt/user-data/uploads/ODG/'
d=json.load(open(U+'saida/simulador_20/simulador_20_itens_gerados.json',encoding='utf-8'))
rows=[]; brows=[]
for r in d:
    m=r['meta']; o=r['output']
    brows.append(dict(spec_id=m['spec_id'],lote=m['id_lote'],b_agente=o['param_b'],bloom=o['bloom']))
    for j,s in enumerate(o['students']):
        rows.append(dict(spec_id=m['spec_id'],id_anon=m['id_anon'],hab=m['habilidade'],nivel=m['dificuldade_alvo'],eixo=m['eixo'],lote=m['id_lote'],est=j,theta=s['theta'],score=s['score']))
df=pd.DataFrame(rows); bd=pd.DataFrame(brows)
df.to_csv('respostas_long.csv',index=False); bd.to_csv('b_agente_lotes.csv',index=False)
ordn={'facil':1,'medio':2,'dificil':3}
df['nv']=df.nivel.map(ordn)
def faixa(t,L): return np.where(t<-L,'baixa',np.where(t>L,'alta','media'))
out={}
for L in [0.5,1.0,1.5]:
    df[f'f{L}']=faixa(df.theta,L)
    est=df.drop_duplicates(['lote','est'])
    print('L',L, est[f'f{L}'].value_counts().to_dict())
# per item table at each L
items=df.groupby('spec_id').agg(id_anon=('id_anon','first'),hab=('hab','first'),nivel=('nivel','first'),nv=('nv','first'),eixo=('eixo','first'),P=('score','mean')).reset_index()
for L in [0.5,1.0,1.5]:
    p=df.pivot_table(index='spec_id',columns=f'f{L}',values='score',aggfunc='mean')[['baixa','media','alta']]
    p.columns=[f'{c}_{L}' for c in p.columns]
    items=items.merge(p,left_on='spec_id',right_index=True)
    items[f'D_{L}']=items[f'alta_{L}']-items[f'baixa_{L}']
    items[f'mono_{L}']=(items[f'baixa_{L}']<items[f'media_{L}'])&(items[f'media_{L}']<items[f'alta_{L}'])
# point-biserial
items['rpb']=items.spec_id.map(lambda s: stats.pointbiserialr(df[df.spec_id==s].score,df[df.spec_id==s].theta)[0])
bstat=bd.groupby('spec_id').b_agente.agg(['mean','std','min','max'])
items=items.merge(bstat.add_prefix('b_'),left_on='spec_id',right_index=True)
items['bloom_moda']=items.spec_id.map(bd.groupby('spec_id').bloom.agg(lambda x:x.value_counts().index[0]))
items['bloom_dist']=items.spec_id.map(bd.groupby('spec_id').bloom.agg(lambda x:dict(x.value_counts())))
# psim by lote sd
items['sd_lote']=items.spec_id.map(df.groupby(['spec_id','lote']).score.mean().groupby('spec_id').std())
items=items.sort_values(['nv','b_mean'])
pd.set_option('display.width',250); pd.set_option('display.max_columns',40)
print(items[['spec_id','id_anon','nivel','eixo','P','baixa_0.5','media_0.5','alta_0.5','D_0.5','mono_0.5','mono_1.0','mono_1.5','rpb','b_mean','b_std','sd_lote','bloom_moda']].round(3).to_string())
print(items[['spec_id','bloom_dist']].to_string())
items.to_csv('itens_metricas.csv',index=False)
# by level
for L in [0.5,1.0,1.5]:
    g=items.groupby('nivel')[[f'baixa_{L}',f'media_{L}',f'alta_{L}',f'D_{L}']].mean().reindex(['facil','medio','dificil'])
    g['n']=items.groupby('nivel').size(); print('L',L); print(g.round(3))
    # global
    print('global', items[[f'baixa_{L}',f'media_{L}',f'alta_{L}',f'D_{L}']].mean().round(3).to_dict())
    print('n mono', items[f'mono_{L}'].sum())
print(items.groupby('nivel')[['P','b_mean','rpb']].agg(['mean','min','max']).round(3))
# spearman
print('spearman nivel vs P', stats.spearmanr(items.nv,items.P))
print('spearman nivel vs b_agente', stats.spearmanr(items.nv,items.b_mean))
print('spearman P vs b_agente', stats.spearmanr(items.P,items.b_mean))
print('kruskal P by nivel', stats.kruskal(*[items[items.nv==k].P for k in [1,2,3]]))
print('kruskal b by nivel', stats.kruskal(*[items[items.nv==k].b_mean for k in [1,2,3]]))
# pairwise inversions within faixa, L=0.5
for L in [0.5,1.0,1.5]:
    tot=inv=tie=0
    for f in ['baixa','media','alta']:
        v=items[['nv',f'{f}_{L}']].values
        for i in range(len(v)):
            for j in range(len(v)):
                if v[i,0]<v[j,0]:
                    tot+=1
                    if v[i,1]<v[j,1]: inv+=1
                    elif v[i,1]==v[j,1]: tie+=1
    print('L',L,'pares nivel diferente',tot,'inversoes',inv,'empates',tie)
print('eixo', items.groupby('eixo')[['P','baixa_0.5','media_0.5','alta_0.5','b_mean']].mean().round(3), items.groupby(['nivel','eixo']).size())
