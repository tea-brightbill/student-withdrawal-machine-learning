# Independent calculations from private frozen predictions, without scikit-learn.
options(digits=16)
read=function(name) read.csv(paste0("results/",name,".csv"),stringsAsFactors=FALSE,encoding="UTF-8")
x=read.csv("private/for_R.csv",stringsAsFactors=FALSE,encoding="UTF-8")
p=subset(read("performance"),cohort=="primary")
C=read("capacity")
G=read("subgroups")
S=read("subgroup_capacity")
B=read("contrasts")
Y=x$y
logbook=list()
check=function(label,v,w,tol=1e-8){
  stopifnot(length(v)==length(w),length(w)>0,identical(as.vector(is.na(v)),as.vector(is.na(w))))
  delta=max(c(0,abs(as.numeric(v)-as.numeric(w))),na.rm=TRUE)
  if(!is.finite(delta)||delta>tol)stop(paste(label,delta,tol))
  logbook[[length(logbook)+1]]<<-data.frame(label=label,n=sum(!is.na(v)),delta=delta,tolerance=tol)
}
perf=function(y,r){
   pos=sum(y)
   auc=(sum(rank(r)[y==1])-pos*(pos+1)/2)/(pos*(length(y)-pos))
   o=order(-r); t=which(!duplicated(r[o],fromLast=TRUE))
   tp=cumsum(y[o])[t]
   ap=sum(diff(c(0,tp))*tp/t)/pos
   l=qlogis(pmax(1e-7,pmin(r,1-1e-7)))
   ab=if(length(unique(r))>1)coef(glm(y~l,family=binomial(),control=glm.control(epsilon=1e-12))) else c(NA_real_,NA_real_)
   c(length(y),sum(y),mean(y),mean((y-r)^2),-mean(dbinom(y,1,plogis(l),log=TRUE)),auc,ap,mean(r),ab)
}
fields=c("n","events","prevalence","brier","logloss","auc","ap","pred","intercept","slope")
flags=function(y,j){
   tp=sum(y*j);recall=tp/sum(y);ppv=if(sum(j)>0)tp/sum(j) else NA_real_
   c(sum(j),tp,mean(j),recall,1-recall,sum((1-y)*j)/sum(1-y),ppv,ppv/mean(y))
}
cols=c("selected","captured","selection","recall","fnr","fpr","precision","lift")
stopifnot(length(unique(x$id_student))==6517,nrow(x)==6519, sum(Y)==987)
for (k in p$model){
    prob=x[[k]]
    check("Primary performance",perf(Y,prob),unlist(p[p$model==k,fields]),1e-6)
    order0=order(-prob,x$tie)
    g=G[G$model==k & G$supported=="True",]
    for(i in seq_len(nrow(g))){
        use=x[[g$attribute[i]]]==g$level[i]
        check("Subgroup performance",perf(Y[use],prob[use]),unlist(g[i,fields]),1e-6)
    }
    for(rate in c(5,10,20,30)){
        z=seq_along(Y) %in% head(order0,floor(length(Y)*rate/100))
        a=C[C$model==k & C$capacity==rate,]
        check("Capacity",c(flags(Y,z),length(unique(x$id_student[z]))),unlist(a[c(cols,"people")]))
        s=S[S$model==k & S$capacity==rate,]
        for(i in seq_len(nrow(s))){
            use=x[[s$attribute[i]]]==s$level[i]
            check("Subgroup flags",flags(Y[use],z[use]),unlist(s[i,cols]))
        }
    }
}
for(i in seq_len(nrow(B))){
    a=x[[B$reference[i]]];b=x[[B$candidate[i]]]
    check("Paired gain",mean((b-a)*(2*Y-a-b)),B$estimate[i])
}
D=read("brier_draws")
for(i in seq_len(nrow(B))){
    v=D[[B$reference[i]]]-D[[B$candidate[i]]]
    check("Fixed intervals",c(mean(v),sd(v),quantile(v,c(.025,.975))),unlist(B[i,c("mean","sd","lo","hi")]))
}
if(file.exists("results/refit_interval.csv")){
  d=read("refit_draws");v=d$F1-d$F3
  check("Refit draws",v,d$gain)
  check("Refit interval",c(mean(v),sd(v),quantile(v,c(.025,.975))),unlist(read("refit_interval")[1,c("mean","sd","lo","hi")]))
}
t=do.call(rbind,logbook)
out=do.call(rbind,lapply(split(t,t$label),function(z)data.frame(test=z$label[1],comparisons=nrow(z),values=sum(z$n),max_error=max(z$delta),tolerance=min(z$tolerance))))
print(out)
write.csv(out,"evidence/independent_R.csv",row.names=FALSE)
