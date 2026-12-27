"""Scientific report for the pinned release. Narrative is specific to this analysis."""
from pathlib import Path
import csv,base64,html,json
from PIL import Image
from reportlab.pdfgen.canvas import Canvas
from reportlab.lib.colors import HexColor
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph
from reportlab.pdfbase.pdfmetrics import stringWidth
def read(n):return list(csv.DictReader(open('results/'+n+'.csv',encoding='utf8')))

E=html.escape
out=Path('report')
title='Predicting student withdrawal after four weeks of online learning'
pdf=Canvas(str(out/'Study.pdf'),pagesize=(612,792),pageCompression=1,invariant=1)
pdf.setTitle(title)
pdf.setAuthor('Research Portfolio | Study 06')
pdf.setSubject('Incremental information and temporal validation in OULAD')
navy='#162E42';deep='#006760';slate='#43596B';light='#E6F4F1';rule='#CAD8E0'
sections=['Abstract','Prior evidence','Source','Cohort','Time','Features','Development','Measures','Results','Gains','Calibration','Shift','Transport','Interpretation','Groups','Capacity','Sensitivity','Discussion','Module supplement','Verification','References']
web=['''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>'''+title+''' | Study 06</title>
<style>
*{box-sizing:border-box}body{margin:0;background:#f2f6f7;font:112%/1.55 system-ui,sans-serif;color:#162e42;border-top:9px solid #006760}main,nav{max-width:56rem;margin:auto}
nav{padding:1.3rem;display:flex;flex-wrap:wrap;gap:.4rem 1.1rem}a,summary{color:#00615b;text-underline-offset:3px}a:focus-visible,summary:focus-visible,[tabindex]:focus-visible{outline:3px solid #9b440d;outline-offset:3px}
section{margin:0 auto 1.5rem;background:white;border-top:4px solid #006760;padding:clamp(1rem,5vw,3.1rem);overflow-wrap:anywhere}
h1,h2{font:700 clamp(1.8rem,5vw,2.5rem)/1.14 Georgia,serif;margin:.6rem 0 1rem}h1{font-size:clamp(2rem,6vw,3rem)}
h3,#p1 h2{color:#006760;font:700 1.27rem/1.3 system-ui;margin:1.4rem 0 .5rem}small{letter-spacing:.08em;color:#006760;font-weight:700}
.lead{color:#43596b;font-size:1.15rem}.note,figcaption{color:#43596b;font-size:.95rem}aside{padding:1.2rem;border-left:4px solid #006760;background:#e6f4f1;color:#00544f;font-weight:650}
figure{margin:1rem 0}img{display:block;width:100%;height:auto}details{margin:.75rem auto 1.4rem}summary{cursor:pointer;text-decoration:underline}
.scroll{overflow-x:auto;margin:.8rem 0}table{border-collapse:collapse;font-size:.91rem;width:100%;font-variant-numeric:tabular-nums}td,th{padding:.48rem .55rem;white-space:nowrap;text-align:right}
th:first-child{text-align:left}thead{color:#fff;background:#162e42}tbody tr:nth-child(even){background:#edf5f5}caption{text-align:left;font-weight:bold}#p21 div{margin:.65rem 0}
@media print{body,section{background:white;border:none}nav{display:none}section{break-before:page;margin:0;padding:0}figure,table{break-inside:avoid}#p1{break-before:auto}}
</style></head><body><nav aria-label="Study sections">''']
web+=['<a href="#p%d">%s</a>'%(i+1,v) for i,v in enumerate(sections)]+['</nav><main>']
num=0;L=44;W=524
def rect(x,y,w,h,col):
    pdf.setFillColor(HexColor(col));pdf.rect(x,y,w,h,fill=1,stroke=0)
def text(x,y,t,size=10,c=navy,font='Helvetica',align='left'):
    pdf.setFillColor(HexColor(c));pdf.setFont(font,size)
    (pdf.drawString if align=='left' else pdf.drawRightString)(x,y,t)
def done():
    print('Page',num,'bottom',round(y))
    assert y>=43,('overflow',num,y)
    web.append('</section>')
    rect(L,39,W,.65,rule)
    text(L,22,'STUDY 06      /      OPEN UNIVERSITY                          LEARNING ANALYTICS',8,slate,'Helvetica-Bold')
    text(L+W,22,f'{num:02d}    /    {len(sections)}',8.5,deep,'Helvetica-Bold','right')
    pdf.showPage()
def start(k,header,lead):
    global y,num
    if num:done()
    num+=1
    pdf.bookmarkPage(f'p{num}')
    pdf.addOutlineEntry(header,f'p{num}')
    rect(0,781,612,11,deep)
    text(L,746,'RESEARCH   /   06      +      '+k.upper(),9,deep,'Helvetica-Bold')
    text(568,746,'2013–2014    /    DAY 28',9,slate,'Helvetica-Bold','right')
    y=723
    h='h1' if num==1 else 'h2'
    web.append(f'<section id="p{num}"><small>06 &nbsp; / &nbsp; '+E(k.upper())+' &nbsp; • &nbsp; OULAD</small><'+h+'>'+E(header)+'</'+h+'>')
    para(header,27 if num>1 else 25.5,30 if num>1 else 32,navy,'Times-Bold',7)
    para(lead,12.4,16.5,slate,'Helvetica',13)
    web.append('<p class="lead">'+E(lead)+'</p>')
def para(t,size=11,leading=14.5,col=navy,font='Helvetica',gap=9,offset=0):
    global y
    p=Paragraph(E(t),ParagraphStyle('Normal',fontName=font,fontSize=size,leading=leading,textColor=HexColor(col)))
    hh=p.wrap(W-2*offset,780)[1]
    p.drawOn(pdf,L+offset,y-hh)
    y-=hh+gap
def p(t):
    para(t);web.append('<p>'+E(t)+'</p>')
def sub(t):
    global y
    y-=3;para(t,13.5,16,deep,'Helvetica-Bold',5)
    tag='h2' if num==1 else 'h3'
    web.append('<'+tag+'>'+E(t)+'</'+tag+'>')
def note(t):
    para(t,9.5,12.3,slate,'Helvetica',9);web.append('<p class="note">'+E(t)+'</p>')
def call(t):
    global y
    z=Paragraph(E(t),ParagraphStyle('callout',fontName='Helvetica-Bold',fontSize=11.5,leading=15,textColor=HexColor(deep)))
    h=z.wrap(W-28,750)[1]+21
    rect(L,y-h,W,h,light);rect(L,y-h,3,h,deep);z.drawOn(pdf,L+14,y-h+11)
    y-=h+13
    web.append('<aside>'+E(t)+'</aside>')
def table(headers,rows,widths,h=21,sz=9.6):
    global y
    assert sum(widths)==524
    web.append('<div class="scroll" role="region" aria-label="Results table" tabindex="0"><table><thead><tr>'+''.join('<th scope="col">'+E(v)+'</th>' for v in headers)+'</tr></thead><tbody>')
    for i,r in enumerate([headers]+rows):
        x=L;y-=h
        rect(x,y,W,h,navy if not i else ('#EFF5F6' if i%2==0 else '#F9FBFC'))
        for j,(v,width) in enumerate(zip(r,widths)):
            font='Helvetica-Bold' if i*j==0 else 'Helvetica'
            assert stringWidth(v,font,sz)<width-8,(num,v,width)
            text(x+6 if not j else x+width-6,y+(h-sz)/2+1.7,v,sz,'#FFFFFF' if not i else navy,font,'left' if not j else 'r')
            x+=width
        if i:web.append('<tr><th scope="row">'+E(r[0])+'</th>'+''.join('<td>'+E(v)+'</td>' for v in r[1:])+'</tr>')
    y-=10;web.append('</tbody></table></div>')
def fig(k,cap,w=W):
    global y
    path=Path('figures/'+k+'.png');im=Image.open(path);height=im.height*w/im.width
    pdf.drawImage(str(path),L+(W-w)/2,y-height,w,height)
    y-=height+3
    para(cap,9.4,12,slate,'Helvetica',11)
    web.append('<figure><img alt="'+E(alt[int(k[:2])-1])+'" src="data:image/png;base64,'+base64.b64encode(path.read_bytes()).decode()+'"><figcaption>'+E(cap)+'</figcaption></figure>')

def ref(label,url):
    global y
    assert stringWidth(label,"Helvetica-Bold",10)<W,label
    text(L,y-10,label,10,deep,'Helvetica-Bold')
    pdf.linkURL(url,(L,y-14,L+W,y+2),relative=0,thickness=0)
    y-=17;web.append('<div><a href="'+E(url)+'">'+E(label)+'</a></div>')

alt=['Aggregate activity accounts for most of the ridge gain. Intervals for adding weekly features or switching to boosting at F3 span zero.',
'The primary test withdrawal rate ranges from 23.2% for 1–25 clicks to 11.0% for more than 300.',
'Both algorithms improve at F2 and F4. Their performance changes little at F3.',
'Weekly ridge greatly underpredicts withdrawals in its lowest bin. XGBoost with submissions tracks the diagonal more closely overall.',
'Ridge predicts far too few withdrawals in GGG and the new module CCC, and too many in DDD.',
'Total clicks have a positive conditional coefficient. Resource breadth and active fraction have negative coefficients.',
'Gender M and lower education show higher selection than gender F and higher education under a common rule.',
'At a 30% review budget even boosted trees with submissions capture fewer than half of later withdrawals.',
'DDD and FFF contribute the most behavior gain. Boosting at F3 adds positive contributions in EEE, FFF and GGG and negative contributions elsewhere.']
def fmt(x,s='.3f'):return format(float(x),s) if x else 'n/a'
def vals(r,fs):return [fmt(r[k],s) for k,s in fs]
def sel(n,**kw):return [r for r in read(n) if all(r[k]==v for k,v in kw.items())]
P={r['model']:r for r in sel('performance',cohort='primary')}
assert len(P)==30 and fmt(P['ridge_F3']['brier'],'.5f')=='0.12564'
labels={'overall':'Pooled rate','module':'Module rate','elastic_F3':'Elastic net F3'}
for family,name in [('ridge','Ridge'),('forest','Forest'),('xgb','XGBoost')]:
    for j in range(5):labels[family+'_F'+str(j)]=name+' F'+str(j)
start('Abstract',title,'How much does recorded activity add to enrollment information when predicting a later withdrawal in a new course offering?')
call('Adding digital behavior reduced mean squared probability error by 2.34% relative to the entry model. Most of that improvement was already available from simple engagement summaries.')
p('We used the Open University Learning Analytics Dataset (OULAD) to develop models on 11,792 enrollments from 2013. The primary test covered 6,519 enrollments of 6,517 previously unseen students in six returning modules in October 2014. Of these, 987 withdrew after day 28 (15.14%). Academic failure counted separately.')
fig('01_gains','Figure 1. Paired reductions in Brier score, scaled by 1,000 for readability. Bars show 95% student-bootstrap intervals with fixed predictions. All comparisons use ridge logistic regression except the switch to XGBoost. Positive favors the added information or method.',488)
sub('Results and interpretation')
p('The prespecified ridge comparison reduced Brier loss from 0.12865 to 0.12564. The gain was 0.00301 (95% refitting interval 0.00178 to 0.00359). AUROC rose from 0.569 to 0.621. Adding submission timing without grades helped further. Changing algorithms at the same information level usually made a smaller difference.')
p('Mean probabilities concealed large errors in some modules. At a 10% review budget the behavioral ridge model identified only 177 of 987 withdrawals. Predictions describe historical associations. The study cannot establish who benefits from outreach.')
note('Research portfolio   /   Study 06      /      Version 1.0      /      Retrospective academic research')

start('Background','What can a four-week warning tell us?','Many institutions can see course activity long before a final result. The meaning of that activity depends on what each course asks its students to do.')
p('A student may read offline, study intensively on a few days, switch modules or stop attending before formally withdrawing. The database records only some of that process. Even a useful prediction can be too late for help or can single out a student whose study plan is working. The choice of outcome and date therefore comes first.')
sub('What prior work establishes')
p('Kuzilek, Hlosta and Zdrahal documented the linked curriculum, enrollment and virtual learning environment records [1,2]. Their availability has supported many early-warning studies. The current Open University project also describes assignment-focused support [3]. Those use cases differ in timing and outcome.')
p('Sánchez Trujillo and colleagues studied subsequent withdrawal at multiple landmarks [4]. Their day-28 risk set contained 27,515 enrollments, with 18.55% withdrawing later. They reported logistic AUROC of 0.687 at day 28. The population, predictor windows and temporal split matter when comparing that result with ours.')
p('Lin, Zhang and Yuan examined 26 ordered presentation pairs, including 21 satisfying a source completion check. Their average day-28 AUROC gap in the latter set was approximately 0.027 [5]. Wu, Jia and Pham investigated four-week academic risk and the uncertainty surrounding early grade availability [6]. A composite of failure and withdrawal can reward different predictors from a withdrawal-only endpoint.')
sub('What this study adds')
p('We hold the later enrollments fixed while separately changing entry information, aggregate engagement, weekly patterns, participation and algorithm. A conservative allowance for completed outcomes and an explicit search for previous student records narrow the main claim. A separate evaluation examines transfer to a module absent from development.')
call('The primary question concerns incremental probability accuracy. Additional questions concern ranking, calibration, stability across offerings and who would be selected for limited support.')
note('This is a focused review of relevant methods and OULAD comparisons. It does not establish priority or compare results on a shared benchmark split.')

start('Data architecture','Seven linked tables, three time scales','The December 2015 UCI deposit covers seven anonymized modules and 22 presentations starting in 2013 or 2014 [1,2]. Dates within a presentation are relative to its start.')
table(['Source','Rows','Grain or join key'],[
['courses','22','Module and presentation'],
['studentInfo','32,593','Enrollment'],
['studentRegistration','32,593','Enrollment'],
['assessments','206','Assessment'],
['studentAssessment','173,912','Student and assessment'],
['vle','6,364','Presentation and resource'],
['studentVle','10,655,280','Enrollment, resource, day and fragment']],[169,88,267])
p('There are 28,785 distinct students. An enrollment combines student, module and presentation. Both enrollment tables match one to one. The source dictionary contains inconsistent enrollment counts. The actual files and outcome totals agree on 32,593.')
sub('Preserving the grain')
p('DuckDB linked each submission to a single assessment and each activity row to a single resource in its presentation. All nine parent checks matched every child row with no multiplication. Activity and submissions were summarized separately before joining enrollment predictors.')
p('The interaction table contains 39,605,099 clicks. There are 2,195,960 surplus rows on the student, presentation, site and day combination, including 787,170 exact repeats. Without session keys, identical fragments may be genuine. The main calculation sums them. A sensitivity collapses exact repeats.')
sub('Data quality and provenance')
p('The missing token is a question mark. Neighborhood deprivation is unknown for 1,111 enrollments. There are 11 missing assessment dates and 173 missing scores. Resource week labels are often absent. None of these dates, scores or labels define activity exposure.')
note('Acquired 27 December 2026 UTC over UCI HTTPS. Archive and member SHA-256 values, sizes and original timestamps are recorded in evidence/source.json. These identify the retrieved version without independently certifying the publisher. Source data are licensed CC BY 4.0 [1,7].')

start('Population','Which enrollments remain at risk?','At the close of course day 28, predict a recorded withdrawal on day 29 through the recorded duration, inclusive. Follow-up therefore varies by presentation.')
p('The raw file contains 10,156 Withdrawn, 7,052 Fail, 12,361 Pass and 3,024 Distinction records. An event requires both Withdrawn status and a valid later exit date. With no exit, Fail, Pass and Distinction are non-events. A Fail record with an exit date cannot resolve the discrepancy by itself.')
flow=read('flow')
table(['Sequential rule','2013B','2013J','2014B','2014J','Total'],[[name]+[fmt(r[k],',.0f') for r in flow]+[f"{sum(int(r[k]) for r in flow):,}"] for name,k in [
('Registration missing','missing_registration'),('Registration after day 28','late_registration'),('Exit through day 28','exit_through_28'),('Withdrawn, date absent','undated_exit'),('Exit beyond duration','outside_duration'),('Other dated conflict','discordant'),('Eligible','eligible')]],[185,64,64,64,64,83])
note('Each enrollment appears once. The order explains why counts of isolated inconsistencies can differ from exclusions. Fifteen recorded exits fall exactly on day 28. Nine Fail records have dates, eight by the cutoff. One reported exit on day 444 is outside its course.')
sub('The primary test')
p('We kept 2014J enrollments in modules AAA, BBB, DDD, EEE, FFF and GGG for students with no earlier record anywhere in the file. Earlier excluded enrollments and 2014B appearances count as history. Of 9,123 eligible enrollments, 7,133 were in returning modules. Removing 614 returning-student enrollments yielded the primary 6,519.')
p('We retained multiple eligible enrollments in the same wave and grouped resampling by student. Previously unseen means unseen here. Other institutional study history may exist. The primary estimate applies to this selected population and to students still registered at four weeks.')
call('The 93 undated withdrawals create uncertainty about both eligibility and outcome timing. A separate analysis tests the assumption that they all occurred later.')

start('Temporal validation','Could the training labels have existed?','Presentation codes identify start months. We bounded dates without assigning an exact start day. B means February and J means October [2].')
p('For each source presentation we added its full recorded length to the last day of its start month. For the test we added 28 days to the first possible start, giving 29 October 2014. The protocol required more than 60 days between those bounds for administrative processing.')
table(['Wave','Offerings','Length, days','Latest finish','Minimum gap','Use'],[
['2013B','3','240','26 Oct 2013','368 days','Develop'],
['2013J','6','261–268','26 Jul 2014','95 days','Develop'],
['2014B','6','234–241','27 Oct 2014','2 days','History'],
['2014J','7','262–269','27 Jul 2015','n/a','Test']],[77,70,86,110,98,83])
note('Latest finish is the most conservative bound across offerings in a wave. The 2014J prediction horizon covers 234 or 241 days after day 28. The test finish is shown only to describe follow-up.')
sub('Why the intervening wave matters')
p('A 2014B presentation could have finished just two to nine days before the earliest test landmark. The model used none of its outcomes for learning or calibration. Earlier enrollment identifiers were sufficient for history exclusions. The development set contains 11,792 enrollments, 11,672 students and 1,999 subsequent withdrawals (16.95%).')
p('The timing rule provides a margin for label maturity. OULAD does not record when results became visible to an analyst. Corrections, delayed administrative updates and enrollment fields revised later cannot be ruled out. This is a retrospective approximation to a historical forecast.')
sub('When choices were fixed')
p('Intake included overall outcomes, calendar checks, ambiguities and literature results. A locally timestamped protocol followed intake and preceded comparative fitting. Model choices and development outputs were frozen before comparative 2014J scoring. No performance on 2014J informed tuning, calibration or predictor selection.')
note('The protocol and two sets of fingerprints document the sequence locally. These records are neither external registration nor evidence of complete outcome blindness during intake.')

start('Measurement','What was visible by day 28?','The information sets are cumulative. Primary comparisons stop at F3. F4 asks separately whether recorded submission participation adds information.')
table(['Set','Added information','Interpretation'],[
['F0','Module and start season','Course context'],
['F1','Entry education, registration lead and exposure','Enrollment'],
['F2','Clicks, active fraction, resources, recency, absence','Aggregate VLE'],
['F3','Weekly rates, timing, gaps, concentration and mix','Longitudinal VLE'],
['F4','Submission count and recency','Participation']],[47,322,155],22)
p('The virtual learning environment (VLE) window starts on the later of registration and course day 1. Daily counts include day 28. A late registrant contributes only registered days to active fractions, weekly rates and inactivity measures. Counts use log(1 + x) where specified in the dictionary. Negative dates and day zero enter a separate sensitivity only.')
p('All 22 offerings have activity on each day from 0 through 28. No record means no recorded activity. It cannot distinguish access problems, missing traces and offline study. There are 29,440 activity records after a recorded exit in the full file. We use administrative fields to define the risk set and never use clicks to confirm a withdrawal.')
fig('02_clicks','Figure 2. Later withdrawal by first-month clicks. Bin counts in the primary test are 197, 518, 1,477, 2,245 and 2,082 in order. Course mix differs across waves. Clicks are daily resource counts and carry no reliable information on time spent per session.',461)
p('F4 counts only non-banked submissions recorded within the exposure window. It assumes timely availability of that participation record. Neither score-release timing nor historical versions of deadlines are known. We excluded grades and deadline features throughout.')

start('Model development','How were models selected?','The search compared 50 settings over 12 combinations of model family and information set. Each candidate was evaluated on the same four student-grouped development folds.')
p('We stratified approximately on the event while keeping each student in one fold. These internal folds mix 2013 waves. The independent time comparison comes later. Fold-specific transformations learned categories and, for linear models, numeric means and scales. Unknown categories have all-zero indicators. Model inputs were complete after explicit absence coding.')
table(['Family','Sets','Search','Selected'],[
['Ridge logistic','F0–F4','C from 0.001 to 10, powers of ten','1 for all'],
['Elastic net','F3','C of 0.01, 0.1, 1 with L1 share 0.5','1'],
['Random forest','F3, F4','Minimum leaf of 5, 20, 60','60, 20'],
['XGBoost','F1–F4','Depth 2 or 4 by 70 or 180 rounds','4 and 70']],[112,60,242,110])
p('Each forest used 220 trees and square-root feature sampling. Histogram boosting used learning rate 0.05, minimum child weight 10, row and feature fractions 0.85 and L2 penalty 2. All models fit unweighted probabilities. No class resampling or oversampling altered the training prevalence.')
sub('Selection and probability mapping')
p('The smallest pooled out-of-fold Brier score selected each specification. The grid order broke ties. Ridge F2 and F3 gave 0.13496 and 0.13506 in development. For XGBoost the corresponding values were 0.13482 and 0.13473. These small differences supply little internal evidence for weekly features beyond aggregates.')
p('We fit an intercept and slope to the log odds of the selected out-of-fold probabilities, then refit each base model on all 2013 observations. The learned logistic mapping gives a second prediction for each base model. Using the same development outcomes for selection and mapping can induce optimism. Only the later cohort evaluates the whole procedure.')
note('Benchmarks use pooled and module-specific 2013 rates. The module benchmark falls back to the pooled rate for an unknown module. The grid and every fold loss are in results/search.csv.')

start('Estimands','How much did prediction improve?','All main contrasts use the same eligible enrollments. The primary contrast compares raw forecasts from two ridge models, specified before fitting.')
call('Brier gain = mean squared error for F1 minus mean squared error for F3. Positive values favor the model using digital behavior.')
sub('Accuracy, ranking and calibration')
p('Each enrollment contributes (y – p) squared, where y is the binary outcome and p the probability. Brier skill is one minus loss divided by a reference loss. Log loss penalizes confident errors especially heavily. Logarithms use probabilities clipped at 0.0000001 and its upper complement.')
p('AUROC gives the probability that an event ranks above a non-event, with half credit for ties. Average precision weights precision at distinct thresholds by increments in recall. It depends on event prevalence [8]. We report both alongside the mean probability and observed event rate.')
p('For calibration we estimate logit Pr(Y = 1) = a + b logit(p) jointly on the evaluation sample [9]. Ideal values are zero and one. The joint intercept differs from an offset-based intercept. A constant has no identifiable joint slope. Diagnostic estimates never feed back into forecasts.')
sub('Two kinds of uncertainty')
p('We sampled students with replacement, carrying all their enrollments. In 1,000 replicates the fitted scores stay fixed and the same student draw applies to every model. For three focal models, 500 draws also assess ranking, log loss, average risk and calibration. Each reported interval spans the 2.5th and 97.5th percentiles.')
p('In a separate 200 draws we independently resampled development and test students. Both ridge models learned new preprocessing and coefficients on each shared development draw and scored the paired test draw. Selected penalties stayed fixed. The interval includes fitting variation conditional on those choices.')
note('Neither design resamples institutions, offerings or historical periods. Student clustering does not account for shocks shared by everyone on a module. We make no multiplicity-adjusted claims about secondary comparisons.')


start('Primary test','Recorded activity improves prediction','Among 6,519 first-observed enrollments in familiar modules, the event rate was 15.14%. All rows below use raw probabilities on exactly these enrollments.')
keys=['overall','module','ridge_F0','ridge_F1','ridge_F2','ridge_F3','elastic_F3','forest_F3','xgb_F3','ridge_F4','forest_F4','xgb_F4']
table(['Forecast','Brier','Skill','Log loss','AUROC','AP','Mean'],[[labels[k]]+vals(P[k],[('brier','.5f'),('skill_global','.2%'),('logloss','.4f'),('auc','.3f'),('ap','.3f'),('pred','.2%')]) for k in keys],[120,73,68,74,68,54,67],18)
note('AP is average precision. Skill uses the pooled 2013 rate. The constant forecast has AP equal to test prevalence. Full results, including both reference skills and development-calibrated versions, appear in results/performance.csv.')
sub('How much of the improvement comes early?')
p('Ridge with entry variables alone barely improved on the 2013 prevalence forecast under squared loss, and had worse log loss. Adding aggregate activity lowered Brier by 0.00284. Including the weekly features lowered it a further 0.00017. The relative reduction of 2.34% uses F1 as the reference (Brier 0.12865). Power BI reports 2.46% skill using the constant 2013 rate (Brier 0.12881) as the reference. Both compare the same F3 score of 0.12564. Skill against the module benchmark was 2.78%.')
p('Ridge AUROC rose from 0.569 (95% interval 0.546 to 0.586) to 0.621 (0.599 to 0.640). Average precision increased from 0.188 to 0.231 (F3 interval 0.209 to 0.254). Better ordering still leaves substantial overlap between students who will withdraw and those who will remain.')
call('Submission timing and participation improved prediction for both ridge and boosting. Because F4 adds another information source, its performance cannot isolate the value of the algorithm.')

start('Paired contrasts','Information versus algorithm','Expected errors differ very little between several models. We use paired differences to isolate the value of each change.')
fig('03_models','Figure 3. Primary test Brier score by cumulative information set. The vertical scale is expanded to show small differences. Lines connect models evaluated on the same enrollments. Lower is better.',461)
contrasts=read('contrasts')
table(['Reference','Alternative','Gain','95% low','95% high'],[[labels[r['reference']],labels[r['candidate']]]+vals(r,[(v,'.5f') for v in ['estimate','lo','hi']]) for r in [contrasts[i] for i in [0,1,2,3,6,7,9,12,13,14]]],[133,133,82,88,88],17.5,9.2)
note('Fixed-prediction student intervals. The primary F1 to F3 gain is 0.00301. Separately resampling both populations and refitting produced a mean gain of 0.00275 across draws with a percentile interval of 0.00178 to 0.00359.')
p('F2 supplied 94.51% of the observed F1 to F3 ridge difference along this specific path. The full behavior gain was 9.79 times the gain from replacing ridge with XGBoost at F3. These ratios describe point estimates for this cohort. The small algorithm gain makes the multiple sensitive to sampling variation. Weekly features slightly worsened the boosted score. Boosting had a small favorable interval at F2 but no clear advantage at F3 or F4. These secondary tests are exploratory. A near-zero estimate with an interval spanning zero does not prove equivalence.')

start('Probability calibration','A close average can hide large errors','Ridge F3 predicted 14.80% against 15.14% observed. The joint calibration slope was 0.630 (95% interval 0.493 to 0.751), consistent with excessive separation on the log-odds scale.')
fig('04_reliability','Figure 4. Observed versus mean predicted withdrawal in fixed risk bands. The dashed line indicates agreement. Larger circles reflect more enrollments. Adjacent sparse bands are pooled to at least 30 enrollments. The two panels use different features and estimators.',475)
table(['Forecast','Raw loss','Mapped loss','Raw intercept','Raw slope','Mapped slope'],[[labels[k],fmt(P[k]['brier'],'.5f'),fmt(P[k+'_cal']['brier'],'.5f'),fmt(P[k]['intercept']),fmt(P[k]['slope']),fmt(P[k+'_cal']['slope'])] for k in ['ridge_F1','ridge_F3','forest_F3','xgb_F3','xgb_F4']],[102,72,90,95,75,90],18,9.3)
note('Loss is Brier score. Mapped forecasts apply only the logistic transformation learned from 2013 folds. The raw F3 ridge intercept interval is -0.824 to -0.384. The global constant has no joint calibration fit.')
p('For the 585 enrollments with ridge probabilities below 5%, the mean estimate was 3.37% and 68 withdrew (11.62%). By contrast, the 10–15% band averaged 12.44% with 12.77% observed. The slope summarizes a relationship that varies across the range.')
p('The development mapping helped ridge modestly but worsened F3 forest and boosted Brier scores. For XGBoost F4, mapping lowered Brier while worsening log loss and moving the slope farther from one. The ranking stayed the same under increasing mappings.')

start('Distribution shift','Who changed between waves?','Development and test differ in season, module composition, registration patterns and prior study history. A change in pooled performance can reflect several mechanisms.')
table(['Characteristic','2013 development','2014J primary'],[
['Eligible enrollments','11,792','6,519'],['Observed withdrawal','16.95%','15.14%'],['Age band 0–35','69.73%','68.81%'],['Gender recorded F','48.22%','47.34%'],['Declared disability Y','9.49%','9.04%'],['Unknown area deprivation','3.54%','3.31%'],['Median registration lead, days','54','53'],['Registered after day 1','0.45%','1.56%'],['Median recorded clicks','185','168'],['Median distinct resources','25','20'],['No recorded activity','5.18%','3.02%'],['Any eligible submission','73.81%','70.03%']],[248,147,129],18.8)
sub('Separating module mix from within-module differences')
p('Weighting each 2013 module withdrawal rate by its primary test enrollment share gives 15.89%. The shift from 16.95% to 15.14% splits into -1.06 percentage points from the change in module weights and -0.75 points from the remaining within-module differences. This accounting depends on the choice of reference rates.')
p('For example, DDD had a 23.85% development withdrawal rate and fell from 23.61% to 19.16% of enrollments. But GGG moved in the opposite direction in risk, from 4.01% to 12.96%. Opposing changes can cancel in the overall mean.')
sub('Limits of the comparison')
p('Ridge F3 development out-of-fold AUROC was 0.656 and its diagnostic slope was 0.935. Both declined in the later test. Apparent differences can reflect selection optimism, changed students, module practices, availability of participation records or changes in the conditional relationship. These summaries cannot separate those mechanisms.')

start('Generalization','A new module can defeat calibration','CCC first appeared in 2014. Its module indicator was unseen in training. This is a different prediction problem from forecasting a new presentation of an established module.')
fig('05_transport','Figure 5. Mean raw ridge F3 estimates and observed withdrawals among students without prior records. The first six rows form the primary cohort. CCC is a separate evaluation. DDD is overestimated by 4.3 percentage points and GGG underestimated by 9.1.',453)
slices={'primary':'Common, unseen','unseen_CCC':'CCC, unseen','returning':'Common, returning','all_common':'All common','all_unseen':'All unseen','all_eligible':'All eligible'}
table(['Population','N','Events','Rate','Mean','Brier','AUROC'],[[slices[r['cohort']]]+vals(r,[('n',',.0f'),('events',',.0f'),('prevalence','.2%'),('pred','.2%'),('brier','.5f'),('auc','.3f')]) for r in sel('performance',model='ridge_F3')],[136,55,56,68,68,76,65],18)
note('All rows refer to 2014J and overlap across summaries. The returning common-module row includes 367 students represented in development. The all-eligible row also includes returning CCC students.')
p('CCC shows the distinction between order and level. Its AUROC was 0.663, yet the model predicted only 10.62% against 26.17% observed. Within the six primary modules, AUROC ranged from 0.513 in AAA (42 exits) to 0.688 in EEE (120 exits). Small module samples limit comparisons.')

start('Interpretation','Why a click coefficient can change sign','The strongest evidence for a feature family comes from adding it to an otherwise comparable prediction pipeline. A single coefficient answers a narrower question.')
fig('06_coefficients','Figure 6. Eight largest absolute standardized numeric coefficients of the fitted F3 ridge model. Counts and weekly rates are transformed with log(1 + x). Categorical indicators and the intercept are omitted. Coefficients refer to development fits.',474)
sub('Marginal and conditional patterns')
p('Higher click bands tended to have lower observed withdrawal in the primary test. Yet the adjusted total click coefficient was positive (+0.381) in a model also containing weekly rates, breadth, recency and active fraction. The conditional comparison holds related measurements fixed and can describe combinations that are rare or infeasible.')
p('The resource count coefficient was -0.219 and the active fraction coefficient was -0.167. These signals share information with total activity. Regularization distributes predictive weight among them. Correlated predictors can also obscure individual permutation measures [10].')
sub('What appears stable?')
p('Both ridge and boosting gained from aggregate activity and submission participation. They disagreed on the direction of the small weekly increment. Course-specific calibration errors caution against treating a familiar variable as a stable measure of learning across designs.')
call('Changing a click count, encouraging a forum visit or recording an extra submission cannot be assumed to cause the corresponding change in predicted withdrawal.')

start('Subgroup audit','Who is selected under one rule?','The same global 10% ridge F3 budget applies to every group. We require 150 enrollments and at least 25 events and 25 non-events per reported performance cell.')
fig('07_groups','Figure 7. Selection divides flags by group enrollments. Recall divides captured exits by all group exits. Dashed lines show primary-cohort values. Each attribute reuses the same enrollments. Area refers to historical deprivation bands. Some education and age groups lack support.',438)
p('The F and M categories had similar event rates (15.17% and 15.12%). Their mean forecasts were 13.14% and 16.29%, respectively. Selection was 6.77% versus 12.88%, recall 12.61% versus 22.74%, and false-positive rates 5.73% versus 11.12%. False-negative rates were 87.39% and 77.26%.')
p('Declared disability Y had 23.77% observed versus 15.08% predicted, compared with 14.28% versus 14.77% for N. Selection was 12.90% versus 9.70%. Similar AUROCs of 0.630 and 0.619 therefore coexist with quite different errors in level.')
p('The oldest group (49), no formal qualifications (51) and postgraduate group (43) have counts only for the performance audit. Unknown area has exactly 25 events. Its recall of 28% represents seven captured events. Point estimates near the support floor are unstable.')
note('Groups are historical administrative classifications. They are incomplete proxies for identity, circumstances and need. These overlapping descriptive comparisons do not establish causes or certify fairness [11,12].')

start('Support capacity','How many withdrawals would be flagged?','Rank eligible enrollments by descending probability. Allocate the whole number of slots below each budget and break ties with one seeded, outcome-independent ordering.')
fig('08_capacity','Figure 8. Recall at four hypothetical enrollment budgets. The dashed diagonal gives expected recall under random selection. Lines connect the evaluated budgets. The XGBoost model here also receives submission information.',424)
cap=read('capacity')
table(['Model','Budget','Slots','Exits found','Precision','Recall','Lift'],[[labels[r['model']],r['capacity']+'%']+vals(r,[('selected',',.0f'),('captured',',.0f'),('precision','.1%'),('recall','.1%'),('lift','.2f')]) for r in cap if r['model'] in ('ridge_F3','xgb_F4')],[115,65,61,76,78,70,59],17.7,9.3)
note('Primary test, 6,519 enrollments and 987 withdrawals. Precision is events per selected enrollment. Lift divides precision by 15.14% using unrounded prevalence. The full table includes all forecasts, unique students, cut ties and false-positive rates.')
p('With 651 slots, ridge F3 captured 177 exits and flagged 474 enrollments without the outcome. It missed 810 exits. XGBoost F4 captured 215 and missed 772. Even with 1,955 slots it missed 503. There is no measured intervention effect.')
p('The two 10% selections each covered 651 distinct people. Other selections can include multiple enrollments per person. A service with a person-level budget would need a separate allocation rule and evaluation.')

start('Robustness','How sensitive are the findings?','We changed one aspect of the F3 ridge analysis at a time. Each alternative used the same selected penalty. The outcome-timing checks changed the test set alone.')
table(['Feature change','Brier','AUROC','Gain','95% low','95% high'],[[name,fmt(P[r['candidate']]['brier'],'.5f'),fmt(P[r['candidate']]['auc'])]+vals(r,[(v,'.5f') for v in ['estimate','lo','hi']]) for name,r in zip(['Add pre-start and day 0','Collapse identical rows','Add demographics','Add attempts and credits'],contrasts[-4:])],[161,67,66,76,76,78],20)
note('Each gain is relative to raw F3 ridge on the same 6,519 enrollments. Intervals use fixed forecasts. All alternative feature sets were fitted using development records only.')
sub('Predictive information can pose other problems')
p('Entry education and registration timing have plausible entry meanings. The dictionary describes the number of prior attempts and the credit load being studied, but gives no audit trail for how simultaneous registrations, transfers or later changes enter those fields. We kept them out of the primary model despite a measurable gain.')
p('Adding recorded gender, age, disability and neighborhood band improved the average score. Under the same 10% budget, selection in F and M changed to 10.21% and 9.79%, and recall to 21.37% and 17.53%. The difference in recall reversed. No single direction of change in a group metric decides whether using these fields would be justified.')
sub('The unknown withdrawal dates')
p('Of the 93 undated withdrawals, 87 were in 2014J. Counting those otherwise meeting the primary restrictions as still registered and subsequently withdrawing adds 53 events. The resulting risk is 1,040 / 6,572 (15.82%). F1 and F3 Brier scores become 0.13300 and 0.12867. Their ordering holds under this assumption.')
p('Admitting a later conflicting exit under a date rule, or an unknown registration supported by early access and a consistent label, added no enrollments to this test. Neither addresses unknown reporting delays. The undated scenario is a deliberately strong alternative and does not identify the true dates.')

start('Discussion','What would be worth carrying forward?','The largest improvement in the primary comparison came from knowing how much activity had been recorded and how recently it occurred.')
sub('The scientific result')
p('For these students, early aggregate activity provided a modest but reproducible gain over entry information. Moving from the full behavioral ridge model to boosted trees reduced loss by about one tenth as much as moving from entry to behavioral ridge. The paired interval for that algorithm change included zero.')
p('The weekly feature set includes both timing and resource mix. Its small incremental gain cannot rule out better representations or benefits for particular modules. F2 already captures recency and the proportion of active days. A finding of little residual gain at F3 is consistent with timing being informative.')
p('At a 10% review budget, entry ridge captured 135 later withdrawals, behavioral ridge 177, boosting with identical behavior 186 and boosting with participation 215. Submission information may proxy course structure and opportunities to submit. Its value depends on logging and availability at the point of use.')
sub('Limits on action')
p('This historical dataset represents selected offerings at one distance university. Delayed withdrawal paperwork, unknown logging gaps and course-specific resources can change what the same recorded behavior means. Formal withdrawal is an administrative outcome. Students may leave for good reasons. Those needing help may also remain enrolled.')
p('The study excludes early withdrawals and has a single final origin. The protocol is local. We could not audit the original administrative system. Selection by remaining enrollment, incomplete historical identities and uneven subgroup support constrain interpretation. Intervals conditional on these courses cannot resolve those limitations.')
call('The evidence supports an incremental predictive signal. It does not support automated allocation, punitive decisions, individual risk disclosure or a claim that outreach would prevent withdrawal.')
note('Any separate service evaluation would need prospective data, student participation, privacy governance, a right to contest decisions, and evidence on benefits and harms of the actual support offered [11,12].')


# Exploratory supplement. This block reads reaggregated losses only.
def supp(name):
    with Path('exploratory',name+'.csv').open(encoding='ascii',newline='') as stream:
        return list(csv.DictReader(stream))
cells=supp('module_gains')
mix={r['scenario']:r for r in supp('evaluation_mix')}
[overview]=supp('reconciliation')
assert len(cells)==6 and len(mix)==9 and fmt(overview['DDD_FFF_contribution'],'.2%')=='72.55%'
start('Exploratory supplement','Where did the improvement occur?','This comparison followed the original analysis. DDD and FFF accounted for 44.27% of enrollments and 72.55% of the net reduction in squared error.')
table(['Module','N','N share','Behavior','Loss saved','Gain share','Algorithm'],
      [[r['module']]+vals(r,[('n',',.0f'),('enrollment_share','.2%'),('behavior_gain','+.6f'),('behavior_sse_reduction','+.3f'),('behavior_contribution','+.2%'),('algorithm_gain','+.6f')]) for r in cells],
      [62,48,68,88,85,82,91],18.5,9.3)
note('Table S1. Behavior compares raw ridge F1 minus F3 Brier. Algorithm compares ridge minus XGBoost at F3. Loss saved is N times the behavior gain. Gain share divides that amount by 19.6185, the total across 6,519 enrollments. AAA increased error.')
fig('09_module_contributions','Figure 9. Each bar is the gain times the module’s enrollment share, scaled by 1,000. Positive favors the second model. The small algorithm gain combines opposing contributions, so we show it in loss units.',449)
sub('What changes when the mix changes?')
p('The behavior gain was 0.003009 per enrollment and 0.002396 with equal module weights. DDD gained most per enrollment. FFF contributed more overall because it was larger. Single omissions left gains of 0.002432 (omit FFF) to 0.003590 (omit BBB).')
p('A post-result exclusion of DDD and FFF left 3,633 enrollments and a behavior gain of 0.001483. The algorithm gain was then 0.000543, versus 0.000307 pooled and 0.000418 with equal weights. Boosting improved three module scores and worsened three.')
note('Only evaluation weights changed. No model was refitted or selected. These point estimates cannot establish statistical heterogeneity. CCC remains the separate unseen-module test.')

start('Reproducibility','What was independently checked?','Separate implementations checked the same historical source. No independent trial or external validation was conducted.')
sub('Source and time controls')
p('An independent CSV pass rebuilt enrollment keys, eligibility, outcomes, the primary sample and exposure-aware behavioral features. It reread 10,655,280 interaction rows and 173,912 assessment records. Across 575,820 numeric feature checks for 27,420 eligible enrollments the largest discrepancy was below 0.000000000001. No student crossed development folds or appeared in both development and the primary test.')
p('Removing future interactions and submissions, then separately changing future click counts and banking flags, left the feature calculations invariant to numerical tolerance. Explicit model input lists exclude outcomes, grades, exit dates, student identifiers and future activity. Altering prohibited fields left the model matrices unchanged [13].')
sub('Scores and decisions')
p('We checked 273,690 probabilities across 30 forecasts and all 9,123 eligible test enrollments using prevalence counts, model coefficients, leaf proportions, native margins and calibration maps. The largest difference was below 0.00000005. These checks reuse fitted model objects and do not independently train the models.')
p('Separate R calculations reproduced the 30 primary metric sets, 31 paired differences, 120 capacity scenarios, 450 supported subgroup evaluations and 1,800 subgroup budget results. They also checked interval arithmetic against aggregate draws. No refit draws were recreated in R.')
p('For the post-protocol module supplement, Python used decimal arithmetic on module means and R separately differenced sums of losses. Both recovered the primary gain of 0.00300943. The supplement uses no additional model fitting or resampling.')
sub('How to inspect the evidence')
p('Start with the README and docs/Methods.md. Run the standard-library verifier in a clean extraction. Aggregate tables retain error sums, ranking components, calibration bands, paired draws and counts. Rebuilding orderings or refitting requires obtaining the source and executing the private workflow.')
note('The portfolio owner directed the research and is responsible for scientific interpretation and release decisions. Codex assisted with research, implementation, computation, verification, visualization and writing. ChatGPT assisted with planning and independently checked the reported aggregate calculations. That assessment did not involve refitting models from student records. No external peer review or prospective validation is claimed.')

start('Sources','References and data credit','Select a reference to open the source when connected. The main report and all nine figures work offline.')
sub('Learning analytics and provenance')
refs=[
('1   Kuzilek, Hlosta & Zdrahal (2015). OULAD. UCI Machine Learning Repository.','https://doi.org/10.24432/C5KK69'),
('2   Kuzilek, Hlosta & Zdrahal (2017). Open University Learning Analytics dataset.','https://doi.org/10.1038/sdata.2017.171'),
('3   The Open University. OU Analyse project and learning analytics context.','https://research.stem.open.ac.uk/ouanalyse/'),
('4   Sánchez Trujillo et al. (2026). Future withdrawal at multiple landmarks. Data 11, 281.','https://doi.org/10.3390/data11110281'),
('5   Lin, Zhang & Yuan (2026). Cross-presentation transfer. Applied Sciences 16, 12264.','https://doi.org/10.3390/app162412264'),
('6   Wu, Jia & Pham (2026). Four-week academic risk. Frontiers in Education.','https://doi.org/10.3389/feduc.2026.1917092'),
('7   Creative Commons. Attribution 4.0 International license.','https://creativecommons.org/licenses/by/4.0/'),
('8   Saito & Rehmsmeier (2015). Precision and recall on imbalanced data. PLOS ONE.','https://doi.org/10.1371/journal.pone.0118432'),
('9   Van Calster et al. (2019). Calibration and predictive analytics. BMC Medicine.','https://pmc.ncbi.nlm.nih.gov/articles/PMC6912996/'),
('10   Scikit-learn. Permutation importance with correlated features.','https://scikit-learn.org/stable/auto_examples/inspection/plot_permutation_importance_multicollinear.html'),
('11   Hardt, Price & Srebro (2016). Equality of opportunity in supervised learning.','https://proceedings.neurips.cc/paper_files/paper/2016/hash/6a9659feb1216f14f7384ba499518b38-Abstract.html'),
('12   Rets et al. (2023). Practical ethics in learning analytics. Journal of Learning Analytics.','https://doi.org/10.18608/jla.2023.7743'),
('13   Kapoor & Narayanan (2023). Leakage and reproducibility in ML-based science.','https://www.sciencedirect.com/science/article/pii/S2666389923001599')]
for j,(label,url) in enumerate(refs):
    if j==7:sub('Evaluation and governance')
    ref(label,url)
sub('Use and modifications')
p('This work uses OULAD under CC BY 4.0. We linked and filtered source records, derived behavior measures, fitted models and created new aggregate statistics, figures and dashboard tables. No endorsement by the data creators, UCI or The Open University is implied.')
ref('UCI 349    /    Dataset record, attribution and download','https://archive.ics.uci.edu/dataset/349/open+university+learning+analytics+dataset')
ref('Original dataset website    /    Legacy address','https://analyse.kmi.open.ac.uk/open_dataset')
note('Reference labels summarize topics. The linked records provide full bibliographic information. The repository excludes source records and fitted models.')
done()
assert num==len(sections)
pdf.save()
(out/'Study.html').write_text(''.join(web)+'</main></body></html>',encoding='utf8')

