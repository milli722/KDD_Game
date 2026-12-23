"""Reproduce RQ4 summaries from local Game_Master_v2.csv, Game_Key.csv and the actual Weka EM export.
Usage: python summarize.py MASTER.csv Game_Key.csv RQ4_EM_Clusters.arff OUTDIR
Requires pandas, numpy, scipy, matplotlib. No model retraining or row-level data publication.
"""
import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.io import arff
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

p=argparse.ArgumentParser()
p.add_argument("master"); p.add_argument("key"); p.add_argument("export"); p.add_argument("out")
args=p.parse_args()
out=Path(args.out); out.mkdir(parents=True, exist_ok=True)
m=pd.read_csv(args.master, low_memory=False)
key=pd.read_csv(args.key)
cols=[f"Avg_viewers_m{i}" for i in range(10)]
v=m[cols].apply(pd.to_numeric,errors="coerce")
keep=v.gt(0).all(axis=1)
s=m.loc[keep].copy().reset_index(drop=True)
x=np.log(v.loc[keep,cols[1:]].to_numpy()/v.loc[keep,[cols[0]]].to_numpy())
a=pd.DataFrame(arff.loadarff(args.export)[0]).sort_values("Instance_number").reset_index(drop=True)
assert len(a)==len(s)==68 and np.array_equal(a.Instance_number,np.arange(len(s)))
assert np.max(np.abs(a[cols[1:]].to_numpy()-x))<=5.1e-7, "Export and master do not align"
c=a.Cluster.str.decode("ascii").str.replace("cluster","",regex=False).astype(int).to_numpy()
assert np.array_equal(np.bincount(c),[12,29,19,8])
names=["後續成長型","緩慢衰退型","快速衰退型","劇烈衰退型"]
en=["Post-launch growth","Gradual decline","Rapid decline","Severe decline"]
# Weka EM fitted means and SDs, transcribed from actual model output, rounded to 4 decimal places.
mu=np.array([[.7189,-.0437,-.5763,-1.0996],[.5959,-.4575,-1.1546,-2.0514],[.3228,-.6448,-1.4379,-2.4235],[.4578,-.5745,-1.6078,-2.4173],[.3115,-.5594,-1.6991,-2.8164],[.3761,-.5933,-1.7552,-2.945],[.3434,-.6985,-1.7279,-2.9685],[.386,-.7188,-1.7145,-2.9522],[.2177,-.8264,-1.7558,-2.4804]]).T
sd=np.array([[.7314,.5277,.4398,.6019],[.2297,.3472,.3104,.5084],[.3489,.2992,.3335,.4504],[.5094,.3884,.389,.3634],[.4994,.4456,.3855,.553],[.5543,.3376,.4981,.394],[.4628,.4346,.5636,.4118],[.501,.4802,.4412,.531],[.4875,.5131,.4923,.7745]]).T
prior=[.18,.43,.27,.12]
params=[]
for g in range(4):
    for j in range(9):
        params.append([g,names[g],j+1,mu[g,j],sd[g,j],prior[g],int((c==g).sum())])
pd.DataFrame(params,columns=["cluster","label","month","em_log_mean","em_log_sd","rounded_prior","hard_count"]).to_csv(out/"em_parameters.csv",index=False)
# exp(EM mean) is geometric relative heat (not arithmetic viewer count).
heat=100*np.exp(np.column_stack([np.zeros(4),mu]))
pd.DataFrame(heat.T,columns=[f"cluster{g}" for g in range(4)]).assign(month=np.arange(10)).set_index("month").round(4).to_csv(out/"em_relative_heat.csv")
# Hard group statistics independently from original matched export.
hard=np.array([x[c==g].mean(axis=0) for g in range(4)])
pd.DataFrame(100*np.exp(np.column_stack([np.zeros(4),hard])).T,columns=[f"cluster{g}" for g in range(4)]).assign(month=np.arange(10)).set_index("month").round(4).to_csv(out/"hard_group_geometric_heat.csv")
C={
2:[[.1811,-.1487,-.359,-.2683,-.3012,-.3074,-.3904,-.3892,-.5138],[-.7299,-1.4163,-1.7285,-1.8457,-2.0267,-2.1027,-2.0931,-2.0838,-1.9738]],
3:[[.1811,-.1487,-.359,-.2683,-.3012,-.3074,-.3904,-.3892,-.5138],[-.7644,-1.4208,-1.7244,-1.8158,-2.0075,-2.0802,-2.1706,-2.1141,-1.966],[.1674,-1.3003,-1.8346,-2.6217,-2.5262,-2.6877,-.0766,-1.2959,-2.177]],
4:[[.2518,-.0283,-.2217,-.0474,-.0422,-.0931,-.159,-.1722,-.3513],[-.9637,-1.7929,-2.1526,-2.2185,-2.4768,-2.6224,-2.7182,-2.6477,-2.4423],[.1674,-1.3003,-1.8346,-2.6217,-2.5262,-2.6877,-.0766,-1.2959,-2.177],[-.3114,-.7867,-1.0382,-1.1646,-1.295,-1.2417,-1.3474,-1.3059,-1.2455]],
5:[[.6649,.547,.2683,.3902,.2647,.324,.3128,.3788,.2324],[-.6129,-1.1386,-1.4122,-1.5456,-1.6466,-1.6926,-1.8142,-1.7407,-1.7365],[.1674,-1.3003,-1.8346,-2.6217,-2.5262,-2.6877,-.0766,-1.2959,-2.177],[-.0434,-.4717,-.6502,-.5741,-.5639,-.6005,-.7169,-.7458,-.8603],[-1.1052,-2.0559,-2.4269,-2.4237,-2.8197,-2.9522,-2.9725,-2.9545,-2.4822]]}
expected={2:[41,27],3:[41,26,1],4:[30,13,1,24],5:[13,18,1,28,8]}
ks=[]; cent=[]
for k,centers in C.items():
    centers=np.array(centers); g=((x[:,None,:]-centers[None,:,:])**2).sum(axis=2).argmin(axis=1)
    counts=np.bincount(g,minlength=k)
    assert counts.tolist()==expected[k]
    full=np.array([x[g==i].mean(axis=0) for i in range(k)])
    assert np.max(np.abs(full-centers))<0.000051
    sse=((x-full[g])**2).sum()
    weka={2:251.10369770038324,3:244.09180089639818}.get(k,np.nan)
    if np.isfinite(weka): assert abs(sse-weka)<1e-7
    ks.append([k,sse,weka," / ".join(map(str,counts)),counts.min()])
    cent.extend([[k,i,*full[i]] for i in range(k)])
pd.DataFrame(ks,columns=["k","recomputed_sse","weka_sse_visible","cluster_counts","min_cluster_size"]).to_csv(out/"kmeans_results.csv",index=False)
pd.DataFrame(cent,columns=["k","cluster"]+cols[1:]).to_csv(out/"kmeans_centroids.csv",index=False)
# Per-feature prevalence on hard assigned groups; unknown values not considered no.
features=[f for f in m.columns if f.startswith(("genres_","themes_","game_modes_","player_perspectives_"))]
assert len(features)==56
records=[]
for g in range(4):
    mask=c==g; n=int(mask.sum())
    for f in features:
        z=s.loc[mask,f].astype(str).str.lower().str.strip()
        yes=int((z=="yes").sum()); no=int((z=="no").sum()); known=yes+no
        records.append([g,names[g],n,f,yes,no,n-known,known,100*yes/known if known else np.nan])
fd=pd.DataFrame(records,columns=["cluster","label","cluster_n","feature","yes","no","missing","known","percent_yes_among_known"])
fd.to_csv(out/"em_feature_distribution.csv",index=False,float_format="%.4f")
# Three closest examples to each fitted mean, within the exported assignment.
assert key.review_igdb_id.is_unique
game_names=s.igdb_id.map(key.set_index("review_igdb_id").name)
assert game_names.notna().all()
examples=[]
for g in range(4):
    idx=np.where(c==g)[0]
    distances=np.linalg.norm(x[idx]-mu[g],axis=1)
    for rank,j in enumerate(np.argsort(distances)[:3],1):
        i=idx[j]; examples.append([g,names[g],rank,game_names.iloc[i],distances[j]])
pd.DataFrame(examples,columns=["cluster","label","rank","game","distance_to_fitted_log_mean"]).to_csv(out/"em_representative_examples.csv",index=False,float_format="%.6f")
pd.DataFrame({"last_month":range(10),"complete_positive_n":[int(v[cols[:i+1]].gt(0).all(axis=1).sum()) for i in range(10)]}).to_csv(out/"sample_coverage.csv",index=False)
# Plots generated from verified results, not Weka screenshots.
colors=["#207C77","#526FAD","#D38338","#BB4851"]
plt.rcParams.update({"font.size":11,"axes.spines.top":False,"axes.spines.right":False,"figure.facecolor":"white","axes.labelcolor":"#243447","text.color":"#243447"})
fig,ax=plt.subplots(figsize=(10,5.5))
for g in range(4):
    ax.plot(range(10),heat[g],marker="o",lw=2.6,color=colors[g],label=f"C{g}: {en[g]} (n={(c==g).sum()})")
ax.axhline(100,color="#8B95A4",ls="--",lw=1.2,label="Release month baseline = 100")
ax.set(xticks=range(10),xticklabels=[f"M{i}" for i in range(10)],ylabel="Geometric relative viewership index",xlabel="Months since release",ylim=(0,225),title="EM: four post-release viewership trajectories")
ax.grid(axis="y",alpha=.2);ax.legend(frameon=False,ncol=2,loc="upper right",fontsize=9)
fig.tight_layout();fig.savefig(out/"em_trajectories.png",dpi=150);plt.close(fig)
fig,ax=plt.subplots(figsize=(7.5,4.6));ax.plot([k[0] for k in ks],[k[1] for k in ks],marker="o",color="#526FAD",lw=2.4)
for k,sse,_,counts,min_n in ks:
    ax.annotate(f"{sse:.1f}"+("\n1-game cluster" if min_n==1 else ""), (k,sse), xytext=(1,8),textcoords="offset points",ha="center",fontsize=9)
ax.set(xticks=[2,3,4,5],xlabel="Number of clusters (K)",ylabel="Within-cluster SSE",ylim=(90,285),title="K-means comparison: identical 68 log-ratio trajectories")
ax.grid(axis="y",alpha=.2);fig.tight_layout();fig.savefig(out/"kmeans_sse.png",dpi=150);plt.close(fig)
# Prevalence overview of selected interpretable and common features (fixed selection).
selected=["genres_Sport","genres_Shooter","genres_Role_playing_RPG","genres_Adventure","themes_Action","themes_Fantasy","game_modes_Multiplayer","game_modes_Single_player","game_modes_Co_operative","player_perspectives_Third_person","player_perspectives_First_person"]
labels=[f.replace("genres_","").replace("themes_","").replace("game_modes_","").replace("player_perspectives_","").replace("_"," ") for f in selected]
hm=fd.pivot(index="feature",columns="cluster",values="percent_yes_among_known").loc[selected].to_numpy()
fig,ax=plt.subplots(figsize=(8.1,6.4));im=ax.imshow(hm,cmap="Blues",vmin=0,vmax=100,aspect="auto")
ax.set_xticks(range(4),[f"C{g} (n={(c==g).sum()})" for g in range(4)]);ax.set_yticks(range(len(labels)),labels)
for i in range(len(labels)):
    for g in range(4):
        value=hm[i,g];ax.text(g,i,"NA" if np.isnan(value) else f"{value:.0f}%",ha="center",va="center",color="white" if value>55 else "#243447",fontsize=10)
ax.set_title("Selected game features by EM cluster\nShare among known values; descriptive only",pad=14)
fig.colorbar(im,ax=ax,label="% with feature");fig.tight_layout();fig.savefig(out/"em_feature_heatmap.png",dpi=150);plt.close(fig)
print("Verified ARFF matches all 68 rows; counts:",np.bincount(c))
print(pd.DataFrame(ks).to_string(index=False,header=False))
print(pd.DataFrame(examples).to_string(index=False,header=False))
print(fd[fd.feature.isin(selected)].pivot(index="feature",columns="cluster",values="percent_yes_among_known").round(1))
print("Missing features:",fd.missing.sum(), "max export error:",np.max(np.abs(a[cols[1:]].to_numpy()-x)))
