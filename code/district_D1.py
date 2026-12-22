import os, io, requests, numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from matplotlib.lines import Line2D
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/'
def get(p):
    if os.getenv('DVTE_DATA'): return (Path(os.environ['DVTE_DATA'])/p).read_bytes()
    r=requests.get(BASE+p,timeout=120); r.raise_for_status(); return r.content
hh=pd.read_csv(io.BytesIO(get('pslm_hh_subset.csv'))); geo=gpd.read_file(io.BytesIO(get('geo/pak_districts_pslm2019.gpkg'))); codes=pd.read_csv(io.BytesIO(get('geo/pslm2019_district_codes.csv')))
fd=int(codes.iloc[27].dist_code); print('Focus',codes.iloc[27].to_dict())
# Exact Fisher–Jenks dynamic programming: minimize within-class squared deviations.
def fisher(y,k=5):
    x=np.sort(np.asarray(y)); n=len(x); s=np.r_[0,np.cumsum(x)]; q=np.r_[0,np.cumsum(x*x)]; dp=np.full((k+1,n+1),np.inf); prev=np.zeros((k+1,n+1),int); dp[0,0]=0
    for c in range(1,k+1):
        for j in range(c,n+1):
            i=np.arange(c-1,j); cost=dp[c-1,i]+q[j]-q[i]-(s[j]-s[i])**2/(j-i); a=np.argmin(cost); dp[c,j]=cost[a]; prev[c,j]=i[a]
    ends=[]; j=n
    for c in range(k,0,-1): ends.append(x[j-1]); j=prev[c,j]
    return np.array(ends[::-1])
proj='+proj=aea +lat_1=25 +lat_2=37 +lat_0=30 +lon_0=70 +datum=WGS84 +units=m'; pal=plt.get_cmap('YlOrRd')(np.linspace(.12,.95,5)); fig,axs=plt.subplots(1,2,figsize=(15,9))
for ax,var,title in zip(axs,['hh_inc_remit_for','hh_inc_remit_dom'],['Foreign remittances','Domestic remittances']):
    ok=hh.dropna(subset=[var]).copy(); ok['num']=(ok[var]>0)*ok.hhweight; sums=ok.groupby('dist_code')[['num','hhweight']].sum(); dist=(100*sums.num/sums.hhweight).rename('share').to_frame(); dist['n_hh']=hh.groupby('dist_code').size(); bins=fisher(dist.share); dist['cls']=np.searchsorted(bins,dist.share,side='left'); print(title,'breaks',bins,'zeros',int((dist.share==0).sum()),'focus',dist.loc[fd].to_dict())
    m=geo.merge(dist.reset_index(),on='dist_code',how='left').to_crs(proj); m.plot(ax=ax,color='lightgray',edgecolor='white',linewidth=.3)
    for c in range(5):
        sub=m[m.cls==c];
        if len(sub): sub.plot(ax=ax,color=pal[c],edgecolor='white',linewidth=.3)
    for _,row in m[m.share.isna()].iterrows():
        p=row.geometry.representative_point(); ax.annotate('not surveyed',(p.x,p.y),fontsize=5,ha='center',color='dimgray')
    small=m[m.n_hh<50].geometry.representative_point(); ax.scatter(small.x,small.y,s=10,c='black',zorder=5)
    edges=np.r_[0,bins]; handles=[Patch(facecolor=pal[i],label=f'{edges[i]:.2f}–{edges[i+1]:.2f}%') for i in range(5)]; handles += [Patch(facecolor='lightgray',label='Not surveyed'),Line2D([],[],marker='o',color='black',ls='',label='<50 households')]; ax.legend(handles=handles,loc='lower center',bbox_to_anchor=(.5,-.12),ncol=2,fontsize=8,frameon=False); ax.set_title(title+' | Fisher–Jenks (5 classes)'); ax.set_axis_off()
fig.suptitle('Weighted share of households receiving remittances, PSLM 2019–20'); fig.text(.5,.015,'Source: PSLM household file | Albers equal-area conic | Separate Fisher–Jenks breaks',ha='center'); (ROOT/'figures').mkdir(exist_ok=True); fig.savefig(ROOT/'figures/district_D1.svg',bbox_inches='tight')
