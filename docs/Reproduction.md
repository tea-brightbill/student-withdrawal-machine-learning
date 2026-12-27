# Reproduce or audit the study

## Offline release check

Extract the entire project to a short, local path. From the folder containing README.md, before opening Power BI or generating new files, run the following with Python 3.11 or later and assertions enabled.

```powershell
python -B code/verify.py
```

The [verifier](../code/verify.py) checks exact membership other than Git metadata, file SHA-256, both local seals, counts, split checks, selection, performance arithmetic, intervals, budgets, group support, dashboard source and embedded report figures. Extra files, including local Power BI cache files, intentionally fail this check. A verified digest from the archive sender adds protection beyond a self-contained manifest. The release is unsigned.

Optionally run `python -B code/check_reports.py` in the [report environment](report-requirements.txt) to compare PDF pages, text, images and links. [Power BI inspection](PowerBI.md) needs a working copy. No network, student inputs or statistical refits are used by these release checks.

## Reproduce only the post-protocol supplement

From a clean repository, these commands check the published tables without writing any outputs. The first uses only the Python standard library. The second uses base R and its standard stats package. Both use the same three accepted CSVs. Neither requires source records, training, selection, resampling or an internet connection.

```powershell
python -B code/14_modules.py --check
Rscript --vanilla code/15_check_modules.R
```

To regenerate the extension in a separate working copy, omit `--check` on the Python command to write the three [exploratory tables](../exploratory/README.md). Run the R command after Python. Run `python -B code/16_module_figure.py` with the analytical dependencies to generate Figure 9. Use `python -B code/13_report.py` with the report dependencies to rebuild the two editions using these outputs and the original eight figures. The release checks require the original, unmodified file bytes.

## Private reconstruction from source

Use a new private directory outside any published repository. Do not commit data, caches, intermediate files or trained objects. The analysis used Python 3.13.17 with the [recorded analytical versions](analysis-requirements.txt), base R 4.3.3 with its standard stats package, and a separate Python 3.12.14 report environment. The environment files record versions used, without installing anything. DuckDB is embedded. No server is required. Allow several GB for source files, database, temporary storage and model checkpoints. The database uses two threads and a 750 MB buffer limit, which is not a process-wide memory cap. Run steps sequentially.

The following PowerShell example starts from the unmodified project root. Resolve `python` to the analytical interpreter, `Rscript` to R, and `python-report` to the interpreter with the rendering dependencies, or substitute executable paths. A single compatible Python environment can also run both parts. These are commands to run locally, with no execution policy changes.

```powershell
$work = Join-Path (Split-Path -Parent (Get-Location).Path) 'private-study06-rebuild'
if (Test-Path -LiteralPath $work) { throw 'Choose a new private working folder' }
New-Item -ItemType Directory -Path $work | Out-Null
Copy-Item -LiteralPath code -Destination $work -Recurse
foreach ($dir in 'docs','evidence','results','figures','report') {
    New-Item -ItemType Directory -Path (Join-Path $work $dir) | Out-Null
}
Copy-Item -LiteralPath docs/Protocol.md -Destination (Join-Path $work 'docs')
foreach ($name in 'source.json','registration.json','versions.json') {
    Copy-Item -LiteralPath (Join-Path 'evidence' $name) -Destination (Join-Path $work 'evidence')
}
Set-Location -LiteralPath $work
$env:PYTHONUTF8 = '1'
$env:MPLBACKEND = 'Agg'
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
$env:OMP_NUM_THREADS = '1'
$env:BLIS_NUM_THREADS = '1'
$env:NUMEXPR_NUM_THREADS = '1'
function Invoke-StudySixStep([string]$name) {
    python -B -u (Join-Path code $name)
    if ($LASTEXITCODE -ne 0) { throw "Stopped at $name" }
}
foreach ($step in '00_source.py','01_intake.py','02_features.py','03_train.py',
 '04_score.py','05_evaluate.py','05_pool.py','06_uncertainty.py','07_refit.py','08_recount.py') {
    Invoke-StudySixStep $step
}
Rscript --vanilla code/09_metrics.R
if ($LASTEXITCODE -ne 0) { throw 'R validation stopped' }
foreach ($step in '10_probabilities.py','11_powerbi.py','12_figures.py') {
    Invoke-StudySixStep $step
}
Invoke-StudySixStep '14_modules.py'
Rscript --vanilla code/15_check_modules.R
if ($LASTEXITCODE -ne 0) { throw 'Supplement arithmetic stopped' }
Invoke-StudySixStep '16_module_figure.py'
python-report -B code/13_report.py
if ($LASTEXITCODE -ne 0) { throw 'Report generation stopped' }
python-report -B code/check_reports.py
```

**Acquisition.** Step 00 downloads the [UCI archive](https://archive.ics.uci.edu/static/public/349/open+university+learning+analytics+dataset.zip) if absent. A manual alternative is to put those exact bytes at `private/source/uci349.zip` under the new working folder before running step 00. Source metadata in evidence describes the original acquisition. The run records actual Python versions under private. Archive and extracted files are made read-only. Do not rely on an incomplete download.

**Run order.** Step 01 rebuilds the private database and intake summaries. Step 02 checks the original registration fingerprints before feature generation. A mismatch calls for comparison of the relevant content, version, and line endings. Do not edit the original seal. Step 03 caches completed candidate predictions and writes a new development record once. Step 04 checks the new freeze and refuses to overwrite a scored test. Step 05 evaluates, then pools sparse calibration cells. Steps 06 and 07 compute fixed and refitted uncertainty, with one checkpoint per completed refit pair. Only reuse trusted checkpoints from the same execution and environment. Never load an untrusted pickle.

**Independent checks.** Steps 08–10 use raw CSV enumeration, R and alternative calculations on fitted objects. Step 11 regenerates the aggregate PBIP. It does not recreate the historical Desktop QA receipt. Step 12 generates the original eight plots. Steps 14–16 prepare and check the separate module supplement before step 13 renders the complete manuscript. The narrative and benchmark assertions are specific to this source snapshot. Changing the data or modeling choices requires a new study version and editorial review.

**Comparison.** Compare rebuilt tables with the original using model, cohort, feature or stratum keys. Exact fields include the 6,519 primary enrollments, 987 events, 12 selected settings, 31 paired contrasts and 200 refit pairs. The primary gain should be about 0.00300943. Investigate changes in cohorts, selected settings or differences larger than numerical precision. Some parallel tree reductions, solver implementations, rendering metadata and local timestamps can vary. The manifest tests the delivered release bytes only. See [verification scope](Verification.md).
