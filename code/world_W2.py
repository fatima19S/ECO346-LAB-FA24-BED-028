import os, io, requests, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
BASE='https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/'
def get(p):
    if os.getenv('DVTE_DATA'): return (Path(os.environ['DVTE_DATA'])/p).read_bytes()
    r=requests.get(BASE+p,timeout=120); r.raise_for_status(); return r.content
world=gpd.read_file(io.BytesIO(get('geo/world_ne110.gpkg')))
s='API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv'; prefix='external/wb_remittances_raw/'
raw=pd.read_csv(io.BytesIO(get(prefix+s)),skiprows=4)
meta=pd.read_csv(io.BytesIO(get(prefix+'Metadata_Country_'+s)))
d=raw[['Country Code','2023']].merge(meta[['Country Code','Region']],on='Country Code').dropna().rename(columns={'Country Code':'code','2023':'remit'})
best=max(['ISO_A3','ISO_A3_EH','ADM0_A3'],key=lambda k:world.merge(d,left_on=k,right_on='code',how='left').remit.notna().sum())
world['KEY']=world[best]; world.loc[world.ADMIN=='Kosovo','KEY']='XKX'
m=world.merge(d,left_on='KEY',right_on='code',how='left'); m=m[m.CONTINENT!='Antarctica']
r=m.to_crs('ESRI:54030'); e=m.to_crs('EPSG:8857')
def shares(g):
    a=g.area; return a.groupby(g.CONTINENT).sum()/a.sum()*100
print(pd.DataFrame({'Robinson':shares(r),'Equal Earth':shares(e)}).round(3))
print('Pakistan ratio',r.loc[r.ADMIN=='Pakistan'].area.sum()/e.loc[e.ADMIN=='Pakistan'].area.sum())
print('Focus',pd.read_csv(io.BytesIO(get('countries.csv'))).iloc[27].to_dict())
cap=m.remit.quantile(.95); fig,axs=plt.subplots(1,2,figsize=(15,6))
for ax,g,title in zip(axs,[r,e],['Robinson (ESRI:54030)','Equal Earth (EPSG:8857)']):
    g.plot(ax=ax,column='remit',cmap='YlOrRd',vmin=0,vmax=cap,edgecolor='white',linewidth=.2,missing_kwds={'color':'lightgray'}); ax.set_title(title); ax.set_axis_off()
fig.colorbar(plt.cm.ScalarMappable(norm=plt.Normalize(0,cap),cmap='YlOrRd'),ax=axs,orientation='horizontal',shrink=.55,pad=.06,label='Remittances (% of GDP)')
fig.legend(handles=[Patch(facecolor='lightgray',label='No data')],loc='lower right'); fig.suptitle('Personal remittances received, 2023'); fig.text(.5,.02,'Source: World Bank WDI | Antarctica excluded | Common scale capped at 95th percentile',ha='center')
(ROOT/'figures').mkdir(exist_ok=True); fig.savefig(ROOT/'figures/world_W2.svg',bbox_inches='tight')
