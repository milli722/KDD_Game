"""Build the Weka master table from raw CSV files and the two prior review tables."""
from pathlib import Path
import csv, re, unicodedata, sys
import pandas as pd
base=Path(__file__).resolve().parent
raw=Path(sys.argv[1])
def save(df,path):
    out=base/path
    out.parent.mkdir(exist_ok=True,parents=True)
    df.to_csv(out,index=False,encoding='utf-8-sig')
def read(name):
    return pd.read_csv(raw/(name+'.csv'),dtype=str)
def clean(s):
    try: s=s.encode('cp1252').decode('utf8')
    except UnicodeError: pass
    return ''.join(c for c in unicodedata.normalize('NFKD',s.casefold()) if c.isalnum())
def decode(line):
    try: s=line.decode('utf8')
    except UnicodeDecodeError: s=line.decode('cp1252')
    return re.sub(r'<U\+([\da-fA-F]{4,6})>',lambda m:chr(int(m[1],16)),s)
# 1. 沿用本人前一步的日期及名稱審查清單。未確認的名稱候選不進入主樣本。
k='review_igdb_id'
d=pd.read_csv(base/'checks/Game_Date_Check.csv').set_index(k)
r=pd.read_csv(base/'checks/Games_Need_Review.csv')
d=d.drop(r[k])
bad=d.Game.map(clean)!=d.IGDB_Name.map(clean)
save(d[bad].reset_index(),'audit/extra_review.csv')
d=d[~bad]
g=read('igdb_games_2016_2023')
g['igdb_id']=g.igdb_id.astype(int)
g=g.set_index('igdb_id').loc[d.index].rename_axis(k)
assert g.index.is_unique and (g.first_release_date==d.Release_Date).all()
with (raw/'twitch_top_games_monthly.csv').open('rb') as f:
    t=pd.DataFrame(csv.DictReader(map(decode,f)))
cat=read('twitch_categories')
ids=g.twitch_game_id.str.split('|',regex=False).explode().dropna().reset_index()
x=t.merge(cat.dropna(subset=['twitch_game_id']),on='Game',validate='m:1').merge(ids,on='twitch_game_id',validate='m:1')
assert x.groupby(k).size().eq(d.Records).all()
x['ym']=pd.to_datetime(x[['Year','Month']].astype(int).assign(day=1)).dt.to_period('M')
x['offset']=x.ym.astype('int64')-pd.to_datetime(x[k].map(d.Release_Date)).dt.to_period('M').astype('int64')
metrics=['Rank','Avg_viewers','Peak_viewers','Hours_watched','Hours_streamed','Avg_channels','Peak_channels','Streamers','Avg_viewer_ratio']
x[metrics]=x[metrics].apply(pd.to_numeric)
assert x[metrics].ge(0).all().all()
dup=x.duplicated([k,'ym'],False)
save(x[dup],'audit/conflicting_months.csv')
# 同款同月兩筆的上榜狀態仍可判讀，但不替它挑一個觀看數。
monthly=x[[k,'ym','offset']].drop_duplicates().merge(x.loc[~dup,[k,'ym']+metrics],how='left',on=[k,'ym'],validate='1:1')
monthly['conflict']=monthly.Rank.isna().astype(int)
save(monthly.sort_values([k,'ym']),'audit/listed_months.csv')


d=d.sort_index()
g=g.loc[d.index]
save(g.reset_index(),'reference/igdb.csv')
save(x,'reference/twitch_rows.csv')
save(pd.read_csv(raw/'twitch_global_monthly.csv'),'reference/twitch_global.csv')
m=pd.crosstab(monthly[k],monthly.offset).reindex(index=d.index,columns=range(10),fill_value=0)
m=m.loc[m.sum(axis=1)>0]
fields=['genres','themes','game_modes','player_perspectives']
lookup=g
cols={}
dictionary=[]
for field in fields:
    v=lookup[field]
    for label in sorted(set(v.dropna().str.split('|',regex=False).explode())):
        name=field+'_'+re.sub('[^A-Za-z0-9]+','_',label).strip('_')
        assert name not in cols
        cols[name]=v.str.split('|',regex=False).map(lambda a:'yes' if label in a else 'no',na_action='ignore')
        dictionary.append([name,field,label])
# 3. RQ2 另從初選遊戲開始。保留所有配對紀錄，另標示同年月且雙向唯一的子集。
s=pd.read_csv(raw/'steamcharts_first_12_months.csv',dtype={'AppID':str})
reviews=pd.read_csv(raw/'steam_reviews_monthly.csv',dtype={'AppID':str}).rename(columns={'Month':'ym'})
reviews['ym']=pd.PeriodIndex(reviews.ym,freq='M')
assert not reviews.duplicated(['AppID','ym']).any()
reviews['reviews_total']=reviews.Recommendations_Up+reviews.Recommendations_Down
links=g[['name','first_release_date','steam_appid']].rename(columns={'steam_appid':'AppID'}).reset_index()
links.AppID=links.AppID.str.split('|',regex=False)
links=links.explode('AppID').drop_duplicates()
links=links.merge(s[['AppID','Game_Name','Release_Date']],how='left',on='AppID',validate='m:1')
links['in_RQ1']=links[k].isin(m.index)
same=links.Release_Date.str[:7].eq(links.first_release_date.str[:7]).fillna(False)
links['status']='different_release_month'
links.loc[links.Release_Date.isna(),'status']='no_charts'
links.loc[links.AppID.isna(),'status']='no_appid'
links.loc[same,'status']='aligned'
u=links[same]
links.loc[u.index[u.duplicated(k,False)|u.duplicated('AppID',False)],'status']='ambiguous'
save(links,'audit/steam_links.csv')
aligned=links[links.status=='aligned'].copy()
# SteamCharts 首個完整月，發售日為 1 日才從當月算起。
dt=pd.to_datetime(aligned.Release_Date)
aligned['start']=dt.dt.to_period('M')+dt.dt.day.ne(1).astype(int)
parts=[]
for j in range(1,13):
    part=aligned.copy()
    part['chart_month']=j
    part['ym']=part.start+j-1
    for f in ['Avg','Peak']:
        part['steam_'+f]=part.AppID.map(s.set_index('AppID')[f'Month{j}_{f}'])
    parts.append(part)
panel=pd.concat(parts,ignore_index=True).merge(monthly,on=[k,'ym'],how='left',validate='1:1',indicator=True)
panel['twitch_status']=panel.pop('_merge').map({'both':'listed','left_only':'not_listed','right_only':'unused'}).astype(str)
panel.loc[~panel.ym.isin(pd.PeriodIndex(t.Year+'-'+t.Month,freq='M')),'twitch_status']='outside_window'
panel.loc[panel.conflict.eq(1),'twitch_status']='conflict'
panel=panel.merge(reviews,on=['AppID','ym'],how='left',validate='1:1').sort_values([k,'chart_month'])
save(panel,'reference/aligned_months.csv')
# 主表各組欄位按用途排列。缺值保留；不同分析選用的欄位稍後才決定。
pieces=[]
notes={}
def block(frame,group,detail):
    assert frame.index.is_unique
    for c in frame.columns:
        assert c not in notes
        notes[c]=(group,detail.get(c,c) if isinstance(detail,dict) else detail)
    pieces.append(frame.reindex(d.index))
date=pd.to_datetime(g.first_release_date)
baseinfo=pd.DataFrame(index=d.index)
baseinfo['igdb_id']=d.index
baseinfo['release_year']=date.dt.year
baseinfo['release_month']=date.dt.month
baseinfo['release_day']=date.dt.day
baseinfo['game_type']=g.game_type.str.replace(r'[^A-Za-z0-9]+','_',regex=True)
block(baseinfo,'識別與日期',{'igdb_id':'對照用，請勿當成特徵','release_year':'IGDB 首發年','release_month':'首發月','release_day':'首發日','game_type':'作品類別，與遊戲類型 genres 不同'})
# 分群用二元狀態。超出榜單觀察期時連狀態也留空。
calendar=pd.PeriodIndex(t.Year+'-'+t.Month,freq='M').unique()
assert t.groupby(['Year','Month']).size().eq(200).all()
status={}
for j in range(13):
    known=(date.dt.to_period('M')+j).isin(calendar)
    status['m'+str(j)]=pd.Series(d.index.isin(monthly.loc[monthly.offset.eq(j),k]).astype(int),index=d.index).where(known)
flags=pd.DataFrame(status)
block(flags,'Twitch 上榜','首發後第 N 月，m0 為當月。1 上榜，0 未上榜，? 未觀察')
agg=pd.DataFrame(index=d.index)
agg['listed_months_10']=flags.iloc[:,:10].sum(axis=1,min_count=10)
agg['observed_months_13']=flags.count(axis=1)
agg['listed_months_13']=flags.sum(axis=1,min_count=13)
block(agg,'觀察窗核對',{'listed_months_10':'m0～m9 上榜月數，至少 1 可重現先前樣本','observed_months_13':'m0～m12 可觀察月數','listed_months_13':'m0～m12 上榜月數，觀察不完整則留空'})
block(pd.DataFrame(cols),'IGDB 特徵',{c:f+' / '+v for c,f,v in dictionary})
score=['hypes','rating','rating_count','aggregated_rating','aggregated_rating_count','total_rating','total_rating_count']
block(g[score].apply(pd.to_numeric),'IGDB 快照','期待度或評分及筆數，無歷史截止時間')
# 多個 AppID 不任意取第一筆；另保留全部候選及完整商店欄位。
store=pd.read_csv(raw/'steam_games.csv',dtype={'appID':str}).rename(columns={'appID':'AppID'})
store=store[store.AppID.isin(links.AppID.dropna())]
save(store,'reference/steam_store.csv')
save(s[s.AppID.isin(links.AppID.dropna())],'reference/steam_charts.csv')
save(reviews[reviews.AppID.isin(links.AppID.dropna())],'reference/steam_reviews.csv')
chosen=links[~links.duplicated(k,False)|links.status.eq('aligned')].set_index(k).reindex(d.index)
chosen.loc[chosen.status.isna(),'status']='multiple_unresolved'
ids_out=chosen[['AppID','status']].rename(columns={'AppID':'steam_appid','status':'steam_status'})
ids_out['steam_appid']=pd.to_numeric(ids_out.steam_appid)
block(ids_out,'Steam 對照',{'steam_appid':'識別碼，請勿當成特徵','steam_status':'SteamCharts 配對狀態，見說明'})
# 第一完整月的同月資料並排，沒有先做完整案例篩選。
pick=panel[panel.chart_month==1].set_index(k)
first_month=pick[['Avg_viewers','steam_Avg','Peak_viewers','steam_Peak','Hours_watched','Recommendations_Up','Recommendations_Down','reviews_total']].add_prefix('full1_')
block(first_month,'同月配對','Steam 首個完整月。steam 為同時在線人數，Recommendations 與 reviews 為評論，其餘為 Twitch')
st=chosen[['AppID']].join(store.set_index('AppID'),on='AppID')
sn='price dlc_count achievements required_age peak_ccu positive negative recommendations user_score metacritic_score score_rank average_playtime_forever median_playtime_forever'.split()
block(st[sn].add_prefix('store_'),'Steam 商店快照','原始商店數值，未確認時間點。原始 0 原樣保留')
block(st[['windows','mac','linux']].apply(lambda a:a.map({True:'yes',False:'no'})).add_prefix('store_'),'Steam 平台','支援該平台')
def wide(table,time,items,months,prefix):
    a=table.pivot(index=k,columns=time,values=items).reindex(columns=pd.MultiIndex.from_product([items,months]))
    a.columns=[f'{c}_{prefix}{j}' for c,j in a.columns]
    return a
block(wide(monthly,'offset',metrics,range(13),'m'),'Twitch 各月','m0 為 IGDB 首發月。未上榜、超出觀察期或同月衝突均為 ?')
block(wide(panel,'chart_month',['steam_Avg','steam_Peak','Recommendations_Up','Recommendations_Down','reviews_total'],range(1,13),'full'),'Steam 各月','full1 為 Steam 首個完整月，只填入發售年月一致且配對明確的數值')
master=pd.concat(pieces,axis=1)
assert len(master)==len(d) and master.columns.is_unique
save(master,'Game_Master.csv')
key=g[['name','first_release_date','twitch_game_id','steam_appid']].copy()
key['twitch_name']=d.Game
key['selected_appid']=chosen.AppID
key['steam_name']=st.name
key['steam_release']=chosen.Release_Date
key['first_full_month']=pick.ym
key.insert(0,'row_no',range(1,len(key)+1))
save(key.reset_index(),'Game_Key.csv')
# 僅使用 ASCII 欄名與類別，避免 Windows 中文編碼與遊戲標點干擾 Weka。
meta=[]
with (base/'Game_Master.arff').open('w',encoding='ascii') as f:
    print('@relation Game_Master',file=f)
    for j,c in enumerate(master,1):
        a=master[c]
        typ='numeric'
        if not pd.api.types.is_numeric_dtype(a):
            vals=sorted(a.dropna().unique())
            assert all(re.fullmatch('[A-Za-z0-9_]+',v) for v in vals)
            typ='{'+','.join(vals)+'}'
        print('@attribute',c,typ,file=f)
        meta.append([j,c,*notes[c],typ,a.isna().sum()])
    print('@data',file=f)
    master.to_csv(f,index=False,header=False,na_rep='?',lineterminator='\n')
save(pd.DataFrame(meta,columns=['Weka欄號','欄位','分組','說明','型別','缺失筆數']),'Fields.csv')
print(master.shape,master.steam_status.value_counts(),master.store_price.count(),master.full1_Avg_viewers.count())
