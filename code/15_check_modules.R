# Independent double-precision reconstruction from accepted aggregate CSVs.
# Compare only after deriving the expected values. No models or individual data.
options(digits=16)
get_table=function(name,folder='results') {
    read.csv(file.path(folder,paste0(name,'.csv')),stringsAsFactors=FALSE,check.names=FALSE)
}
g=get_table('module_results')
p=subset(get_table('performance'),cohort=='primary')
k=get_table('contrasts')
ids=c('AAA','BBB','DDD','EEE','FFF','GGG')
mods=c('ridge_F1','ridge_F3','xgb_F3')
g=subset(g,model %in% mods)
g$module=factor(g$module,levels=ids)
g$model=factor(g$model,levels=mods)
stopifnot(nrow(g)==18,all(table(g$module,g$model)==1))
nmat=xtabs(n~module+model,g)
emat=xtabs(events~module+model,g)
n=as.numeric(nmat[,1]); e=as.numeric(emat[,1])
stopifnot(all(nmat==n),all(emat==e),sum(n)==6519,sum(e)==987)
b=as.matrix(xtabs(brier~module+model,g))
loss=unclass(nmat)*unclass(b)
# Difference of summed losses, with one column for each pair.
contrast=matrix(c(1,-1,0,0,1,-1),nrow=3)
change=loss%*%contrast
N=sum(n); tot=colSums(loss); pooled=drop(tot%*%contrast)/N
expected=data.frame(module=ids,n=n,events=e,ridge_F1=b[,1],ridge_F3=b[,2],xgb_F3=b[,3],
    behavior_gain=change[,1]/n,algorithm_gain=change[,2]/n,
    behavior_sse_reduction=change[,1],algorithm_sse_reduction=change[,2],
    enrollment_share=n/N,behavior_contribution=change[,1]/sum(change[,1]),
    behavior_brier_component=change[,1]/N,algorithm_brier_component=change[,2]/N)
# Subtract omitted totals from the complete test set. Use a separate arithmetic mean for equal weights.
omit=list(integer(0),integer(0),1,2,3,4,5,6,c(3,5))
agg=do.call(rbind,lapply(seq_along(omit),function(i){
    j=omit[[i]]
    nr=N-sum(n[j]); er=sum(e)-sum(e[j])
    y=if(i==2) colMeans(b) else (tot-colSums(loss[j,,drop=FALSE]))/nr
    pair=drop(y%*%contrast)
    data.frame(modules=6-length(j),n=nr,events=er,ridge_F1=y[1],ridge_F3=y[2],xgb_F3=y[3],
               behavior_gain=pair[1],algorithm_gain=pair[2])
}))
agg$scenario=c('pooled','equal_modules',paste0('omit_',ids),'post_result_omit_DDD_FFF')
agg$omitted=c('none','none',ids,'DDD+FFF')
agg$weighting=ifelse(seq_len(9)==2,'module','enrollment')
score=setNames(p$sse/p$n,p$model)
gain=function(a,b) {
    z=k$estimate[k$reference==a & k$candidate==b]
    stopifnot(length(z)==1); z
}
registered=gain('ridge_F1','ridge_F3')
algorithm=gain('ridge_F3','xgb_F3')
idx=which(ids %in% c('DDD','FFF'))
overview=data.frame(n=N,behavior_gain=pooled[1],accepted_gain=registered,
    behavior_sse_reduction=tot[1]-tot[2],algorithm_gain=pooled[2],algorithm_sse_reduction=tot[2]-tot[3],
    DDD_FFF_n=sum(n[idx]),DDD_FFF_share=sum(n[idx])/N,
    DDD_FFF_contribution=sum(change[idx,1])/sum(change[,1]),
    F2_fraction_of_gain=gain('ridge_F1','ridge_F2')/registered,behavior_to_algorithm_ratio=registered/algorithm,
    relative_to_F1=1-score[['ridge_F3']]/score[['ridge_F1']],
    relative_to_global=p$skill_global[p$model=='ridge_F3'])
tol=2e-12
check=function(tag,reference) {
    submitted=get_table(tag,'exploratory')
    stopifnot(setequal(names(submitted),names(reference)),nrow(submitted)==nrow(reference))
    errs=c()
    for(nm in names(reference)){
        x=reference[[nm]];y=submitted[[nm]]
        if(is.numeric(x)) errs=c(errs,abs(x-y)) else stopifnot(all(as.character(x)==y))
    }
    stopifnot(all(is.finite(errs)),max(errs)<tol)
    data.frame(table=tag,numeric_checks=length(errs),max_absolute_error=max(errs),tolerance=tol)
}
out=rbind(check('module_gains',expected),check('evaluation_mix',agg),check('reconciliation',overview))
residuals=c(pooled-c(registered,algorithm),tot/N-score[mods],sum(expected$behavior_contribution)-1)
stopifnot(all(abs(residuals)<tol))
print(out,row.names=FALSE)
cat('Weighted behavior gain',pooled[1],'Algorithm gain',pooled[2],'\n')
cat('Largest absolute discrepancy against original aggregates',max(abs(residuals)),'\n')
args=commandArgs(trailingOnly=TRUE)
if(length(args))write.csv(out,args[1],row.names=FALSE)
