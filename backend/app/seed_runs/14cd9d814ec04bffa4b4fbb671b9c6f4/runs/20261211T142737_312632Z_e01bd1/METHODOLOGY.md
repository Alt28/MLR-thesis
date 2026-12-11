# Methodology as implemented

Run `20261211T142737_312632Z_e01bd1`, generated 2026-12-11T14:27:45.184378+00:00. Every value below describes this run only.
Use it to align the manuscript with the software; it is not evidence of real-world validity.

## 1. Dataset and provenance

- Source: `C:\Users\clarence\Downloads\MLR-thesis-main\MLR-thesis-main\backend\app\seed_runs\14cd9d814ec04bffa4b4fbb671b9c6f4\source.csv` (SHA-256 `d9e2b745271846a9…`)
- Observations: 10000; six predictors plus Actual Waiting Time in minutes.
- Vehicle Frequency: actual recorded operations in vehicles/hour; Passenger Volume: recorded count in the documented completed window.
- Predictor schema: station-calendar-v2; numerical: Passenger Volume, Vehicle Frequency; categorical: Station / Stop, Time of Day, Day of Week, Month of Year.
- Source status: recorded_declared — Recorded data declared by the researcher. Source authenticity, matching observations, and suitability still require verification.
- Researcher declaration — source_type: recorded

## 2. Partitioning before any learning

- Method: random holdout (random_holdout), test fraction 0.2, seed 42.
- Training observations: 8000 original, 8000 after review. Test observations: 2000.
- Observations were assigned independently; repeated stations or trips can appear in both partitions.
- IQR fences, categorical encoding, severity quartiles, and category means are fitted only on training rows.

## 3. IQR-based irregularity detection (training only)

- Screened variables: Passenger Volume, Vehicle Frequency, Actual Waiting Time; multiplier 1.5.
- IQR = Q3 − Q1; Lower Bound = Q1 − 1.5·IQR; Upper Bound = Q3 + 1.5·IQR.
- Flagged training observations: 974.
- Recorded decisions: cap = 974. `retain_unreviewed` means the observation was kept without an individual decision.
`cap` means the value was automatically capped at the training IQR fence (not a researcher decision).
- Flagged rows are never deleted automatically, and the held-out partition is never reviewed.

```text
             Factor        Q1       Q3       IQR  Lower Bound  Upper Bound
   Passenger Volume 101.00000 478.0000 377.00000  -464.500000  1043.500000
  Vehicle Frequency   3.00000   7.0000   4.00000    -3.000000    13.000000
Actual Waiting Time   8.01675  14.9065   6.88975    -2.317875    25.241125
```

## 4. Model specification and estimation

- Both models keep all six predictors as main effects and are estimated by Ordinary Least Squares with an intercept.
- Categorical predictors use training-only reference-category indicators:

```text
     Predictor            Category  Reference                        Encoded Column
Station / Stop MTA Bus Stop 100017       True       (reference; all contrasts zero)
Station / Stop MTA Bus Stop 100108      False Station / Stop["MTA Bus Stop 100108"]
Station / Stop MTA Bus Stop 100118      False Station / Stop["MTA Bus Stop 100118"]
Station / Stop MTA Bus Stop 100232      False Station / Stop["MTA Bus Stop 100232"]
Station / Stop MTA Bus Stop 100342      False Station / Stop["MTA Bus Stop 100342"]
Station / Stop MTA Bus Stop 100366      False Station / Stop["MTA Bus Stop 100366"]
Station / Stop MTA Bus Stop 100368      False Station / Stop["MTA Bus Stop 100368"]
Station / Stop MTA Bus Stop 100473      False Station / Stop["MTA Bus Stop 100473"]
Station / Stop MTA Bus Stop 100495      False Station / Stop["MTA Bus Stop 100495"]
Station / Stop MTA Bus Stop 100506      False Station / Stop["MTA Bus Stop 100506"]
Station / Stop MTA Bus Stop 100533      False Station / Stop["MTA Bus Stop 100533"]
Station / Stop MTA Bus Stop 100591      False Station / Stop["MTA Bus Stop 100591"]
Station / Stop MTA Bus Stop 100613      False Station / Stop["MTA Bus Stop 100613"]
Station / Stop MTA Bus Stop 100752      False Station / Stop["MTA Bus Stop 100752"]
Station / Stop MTA Bus Stop 100796      False Station / Stop["MTA Bus Stop 100796"]
Station / Stop MTA Bus Stop 101034      False Station / Stop["MTA Bus Stop 101034"]
Station / Stop MTA Bus Stop 101071      False Station / Stop["MTA Bus Stop 101071"]
Station / Stop MTA Bus Stop 101149      False Station / Stop["MTA Bus Stop 101149"]
Station / Stop MTA Bus Stop 101275      False Station / Stop["MTA Bus Stop 101275"]
Station / Stop MTA Bus Stop 101378      False Station / Stop["MTA Bus Stop 101378"]
Station / Stop MTA Bus Stop 101499      False Station / Stop["MTA Bus Stop 101499"]
Station / Stop MTA Bus Stop 101759      False Station / Stop["MTA Bus Stop 101759"]
Station / Stop MTA Bus Stop 101770      False Station / Stop["MTA Bus Stop 101770"]
Station / Stop MTA Bus Stop 101933      False Station / Stop["MTA Bus Stop 101933"]
Station / Stop MTA Bus Stop 102145      False Station / Stop["MTA Bus Stop 102145"]
Station / Stop MTA Bus Stop 102187      False Station / Stop["MTA Bus Stop 102187"]
Station / Stop MTA Bus Stop 102308      False Station / Stop["MTA Bus Stop 102308"]
Station / Stop MTA Bus Stop 102666      False Station / Stop["MTA Bus Stop 102666"]
Station / Stop MTA Bus Stop 102903      False Station / Stop["MTA Bus Stop 102903"]
Station / Stop MTA Bus Stop 102991      False Station / Stop["MTA Bus Stop 102991"]
Station / Stop MTA Bus Stop 103000      False Station / Stop["MTA Bus Stop 103000"]
Station / Stop MTA Bus Stop 103060      False Station / Stop["MTA Bus Stop 103060"]
Station / Stop MTA Bus Stop 103072      False Station / Stop["MTA Bus Stop 103072"]
Station / Stop MTA Bus Stop 103172      False Station / Stop["MTA Bus Stop 103172"]
Station / Stop MTA Bus Stop 103195      False Station / Stop["MTA Bus Stop 103195"]
Station / Stop MTA Bus Stop 103324      False Station / Stop["MTA Bus Stop 103324"]
Station / Stop MTA Bus Stop 103490      False Station / Stop["MTA Bus Stop 103490"]
Station / Stop MTA Bus Stop 103498      False Station / Stop["MTA Bus Stop 103498"]
Station / Stop MTA Bus Stop 103556      False Station / Stop["MTA Bus Stop 103556"]
Station / Stop MTA Bus Stop 103599      False Station / Stop["MTA Bus Stop 103599"]
Station / Stop MTA Bus Stop 103721      False Station / Stop["MTA Bus Stop 103721"]
Station / Stop MTA Bus Stop 103776      False Station / Stop["MTA Bus Stop 103776"]
Station / Stop MTA Bus Stop 103787      False Station / Stop["MTA Bus Stop 103787"]
Station / Stop MTA Bus Stop 104104      False Station / Stop["MTA Bus Stop 104104"]
Station / Stop MTA Bus Stop 104312      False Station / Stop["MTA Bus Stop 104312"]
Station / Stop MTA Bus Stop 104492      False Station / Stop["MTA Bus Stop 104492"]
Station / Stop MTA Bus Stop 104526      False Station / Stop["MTA Bus Stop 104526"]
Station / Stop MTA Bus Stop 104681      False Station / Stop["MTA Bus Stop 104681"]
Station / Stop MTA Bus Stop 200129      False Station / Stop["MTA Bus Stop 200129"]
Station / Stop MTA Bus Stop 200144      False Station / Stop["MTA Bus Stop 200144"]
Station / Stop MTA Bus Stop 200273      False Station / Stop["MTA Bus Stop 200273"]
Station / Stop MTA Bus Stop 200278      False Station / Stop["MTA Bus Stop 200278"]
Station / Stop MTA Bus Stop 200302      False Station / Stop["MTA Bus Stop 200302"]
Station / Stop MTA Bus Stop 200442      False Station / Stop["MTA Bus Stop 200442"]
Station / Stop MTA Bus Stop 200714      False Station / Stop["MTA Bus Stop 200714"]
Station / Stop MTA Bus Stop 200754      False Station / Stop["MTA Bus Stop 200754"]
Station / Stop MTA Bus Stop 200856      False Station / Stop["MTA Bus Stop 200856"]
Station / Stop MTA Bus Stop 201053      False Station / Stop["MTA Bus Stop 201053"]
Station / Stop MTA Bus Stop 201118      False Station / Stop["MTA Bus Stop 201118"]
Station / Stop MTA Bus Stop 201235      False Station / Stop["MTA Bus Stop 201235"]
Station / Stop MTA Bus Stop 201272      False Station / Stop["MTA Bus Stop 201272"]
Station / Stop MTA Bus Stop 201283      False Station / Stop["MTA Bus Stop 201283"]
Station / Stop MTA Bus Stop 201557      False Station / Stop["MTA Bus Stop 201557"]
Station / Stop MTA Bus Stop 201574      False Station / Stop["MTA Bus Stop 201574"]
Station / Stop MTA Bus Stop 201593      False Station / Stop["MTA Bus Stop 201593"]
Station / Stop MTA Bus Stop 201608      False Station / Stop["MTA Bus Stop 201608"]
Station / Stop MTA Bus Stop 201611      False Station / Stop["MTA Bus Stop 201611"]
Station / Stop MTA Bus Stop 201612      False Station / Stop["MTA Bus Stop 201612"]
Station / Stop MTA Bus Stop 201617      False Station / Stop["MTA Bus Stop 201617"]
Station / Stop MTA Bus Stop 202048      False Station / Stop["MTA Bus Stop 202048"]
Station / Stop MTA Bus Stop 202389      False Station / Stop["MTA Bus Stop 202389"]
Station / Stop MTA Bus Stop 202681      False Station / Stop["MTA Bus Stop 202681"]
Station / Stop MTA Bus Stop 203382      False Station / Stop["MTA Bus Stop 203382"]
Station / Stop MTA Bus Stop 203674      False Station / Stop["MTA Bus Stop 203674"]
Station / Stop MTA Bus Stop 203698      False Station / Stop["MTA Bus Stop 203698"]
Station / Stop MTA Bus Stop 204074      False Station / Stop["MTA Bus Stop 204074"]
Station / Stop MTA Bus Stop 300116      False Station / Stop["MTA Bus Stop 300116"]
Station / Stop MTA Bus Stop 300213      False Station / Stop["MTA Bus Stop 300213"]
Station / Stop MTA Bus Stop 300220      False Station / Stop["MTA Bus Stop 300220"]
Station / Stop MTA Bus Stop 300394      False Station / Stop["MTA Bus Stop 300394"]
Station / Stop MTA Bus Stop 300438      False Station / Stop["MTA Bus Stop 300438"]
Station / Stop MTA Bus Stop 300455      False Station / Stop["MTA Bus Stop 300455"]
Station / Stop MTA Bus Stop 300474      False Station / Stop["MTA Bus Stop 300474"]
Station / Stop MTA Bus Stop 300500      False Station / Stop["MTA Bus Stop 300500"]
Station / Stop MTA Bus Stop 300532      False Station / Stop["MTA Bus Stop 300532"]
Station / Stop MTA Bus Stop 300611      False Station / Stop["MTA Bus Stop 300611"]
Station / Stop MTA Bus Stop 300662      False Station / Stop["MTA Bus Stop 300662"]
Station / Stop MTA Bus Stop 300690      False Station / Stop["MTA Bus Stop 300690"]
Station / Stop MTA Bus Stop 300740      False Station / Stop["MTA Bus Stop 300740"]
Station / Stop MTA Bus Stop 300769      False Station / Stop["MTA Bus Stop 300769"]
Station / Stop MTA Bus Stop 300809      False Station / Stop["MTA Bus Stop 300809"]
Station / Stop MTA Bus Stop 300814      False Station / Stop["MTA Bus Stop 300814"]
Station / Stop MTA Bus Stop 300886      False Station / Stop["MTA Bus Stop 300886"]
Station / Stop MTA Bus Stop 300890      False Station / Stop["MTA Bus Stop 300890"]
Station / Stop MTA Bus Stop 300900      False Station / Stop["MTA Bus Stop 300900"]
Station / Stop MTA Bus Stop 300922      False Station / Stop["MTA Bus Stop 300922"]
Station / Stop MTA Bus Stop 300978      False Station / Stop["MTA Bus Stop 300978"]
Station / Stop MTA Bus Stop 300991      False Station / Stop["MTA Bus Stop 300991"]
Station / Stop MTA Bus Stop 301002      False Station / Stop["MTA Bus Stop 301002"]
Station / Stop MTA Bus Stop 301148      False Station / Stop["MTA Bus Stop 301148"]
Station / Stop MTA Bus Stop 301179      False Station / Stop["MTA Bus Stop 301179"]
Station / Stop MTA Bus Stop 301187      False Station / Stop["MTA Bus Stop 301187"]
Station / Stop MTA Bus Stop 301586      False Station / Stop["MTA Bus Stop 301586"]
Station / Stop MTA Bus Stop 301588      False Station / Stop["MTA Bus Stop 301588"]
Station / Stop MTA Bus Stop 301606      False Station / Stop["MTA Bus Stop 301606"]
Station / Stop MTA Bus Stop 301620      False Station / Stop["MTA Bus Stop 301620"]
Station / Stop MTA Bus Stop 301628      False Station / Stop["MTA Bus Stop 301628"]
Station / Stop MTA Bus Stop 301749      False Station / Stop["MTA Bus Stop 301749"]
Station / Stop MTA Bus Stop 301791      False Station / Stop["MTA Bus Stop 301791"]
Station / Stop MTA Bus Stop 301802      False Station / Stop["MTA Bus Stop 301802"]
Station / Stop MTA Bus Stop 301883      False Station / Stop["MTA Bus Stop 301883"]
Station / Stop MTA Bus Stop 301933      False Station / Stop["MTA Bus Stop 301933"]
Station / Stop MTA Bus Stop 302166      False Station / Stop["MTA Bus Stop 302166"]
Station / Stop MTA Bus Stop 302300      False Station / Stop["MTA Bus Stop 302300"]
Station / Stop MTA Bus Stop 302312      False Station / Stop["MTA Bus Stop 302312"]
Station / Stop MTA Bus Stop 302418      False Station / Stop["MTA Bus Stop 302418"]
Station / Stop MTA Bus Stop 302509      False Station / Stop["MTA Bus Stop 302509"]
Station / Stop MTA Bus Stop 302514      False Station / Stop["MTA Bus Stop 302514"]
Station / Stop MTA Bus Stop 302750      False Station / Stop["MTA Bus Stop 302750"]
Station / Stop MTA Bus Stop 302791      False Station / Stop["MTA Bus Stop 302791"]
Station / Stop MTA Bus Stop 302890      False Station / Stop["MTA Bus Stop 302890"]
Station / Stop MTA Bus Stop 303034      False Station / Stop["MTA Bus Stop 303034"]
Station / Stop MTA Bus Stop 303159      False Station / Stop["MTA Bus Stop 303159"]
Station / Stop MTA Bus Stop 303172      False Station / Stop["MTA Bus Stop 303172"]
Station / Stop MTA Bus Stop 303228      False Station / Stop["MTA Bus Stop 303228"]
Station / Stop MTA Bus Stop 303374      False Station / Stop["MTA Bus Stop 303374"]
Station / Stop MTA Bus Stop 303539      False Station / Stop["MTA Bus Stop 303539"]
Station / Stop MTA Bus Stop 303567      False Station / Stop["MTA Bus Stop 303567"]
Station / Stop MTA Bus Stop 303664      False Station / Stop["MTA Bus Stop 303664"]
Station / Stop MTA Bus Stop 303686      False Station / Stop["MTA Bus Stop 303686"]
Station / Stop MTA Bus Stop 303782      False Station / Stop["MTA Bus Stop 303782"]
Station / Stop MTA Bus Stop 303788      False Station / Stop["MTA Bus Stop 303788"]
Station / Stop MTA Bus Stop 303871      False Station / Stop["MTA Bus Stop 303871"]
Station / Stop MTA Bus Stop 303885      False Station / Stop["MTA Bus Stop 303885"]
Station / Stop MTA Bus Stop 303911      False Station / Stop["MTA Bus Stop 303911"]
Station / Stop MTA Bus Stop 303929      False Station / Stop["MTA Bus Stop 303929"]
Station / Stop MTA Bus Stop 303940      False Station / Stop["MTA Bus Stop 303940"]
Station / Stop MTA Bus Stop 303943      False Station / Stop["MTA Bus Stop 303943"]
Station / Stop MTA Bus Stop 303959      False Station / Stop["MTA Bus Stop 303959"]
Station / Stop MTA Bus Stop 303976      False Station / Stop["MTA Bus Stop 303976"]
Station / Stop MTA Bus Stop 303977      False Station / Stop["MTA Bus Stop 303977"]
Station / Stop MTA Bus Stop 304005      False Station / Stop["MTA Bus Stop 304005"]
Station / Stop MTA Bus Stop 304007      False Station / Stop["MTA Bus Stop 304007"]
Station / Stop MTA Bus Stop 304009      False Station / Stop["MTA Bus Stop 304009"]
Station / Stop MTA Bus Stop 304402      False Station / Stop["MTA Bus Stop 304402"]
Station / Stop MTA Bus Stop 304405      False Station / Stop["MTA Bus Stop 304405"]
Station / Stop MTA Bus Stop 304412      False Station / Stop["MTA Bus Stop 304412"]
Station / Stop MTA Bus Stop 304649      False Station / Stop["MTA Bus Stop 304649"]
Station / Stop MTA Bus Stop 304710      False Station / Stop["MTA Bus Stop 304710"]
Station / Stop MTA Bus Stop 304984      False Station / Stop["MTA Bus Stop 304984"]
Station / Stop MTA Bus Stop 305015      False Station / Stop["MTA Bus Stop 305015"]
Station / Stop MTA Bus Stop 305050      False Station / Stop["MTA Bus Stop 305050"]
Station / Stop MTA Bus Stop 305057      False Station / Stop["MTA Bus Stop 305057"]
Station / Stop MTA Bus Stop 305060      False Station / Stop["MTA Bus Stop 305060"]
Station / Stop MTA Bus Stop 305066      False Station / Stop["MTA Bus Stop 305066"]
Station / Stop MTA Bus Stop 305230      False Station / Stop["MTA Bus Stop 305230"]
Station / Stop MTA Bus Stop 305312      False Station / Stop["MTA Bus Stop 305312"]
Station / Stop MTA Bus Stop 305367      False Station / Stop["MTA Bus Stop 305367"]
Station / Stop MTA Bus Stop 305388      False Station / Stop["MTA Bus Stop 305388"]
Station / Stop MTA Bus Stop 305610      False Station / Stop["MTA Bus Stop 305610"]
Station / Stop MTA Bus Stop 305618      False Station / Stop["MTA Bus Stop 305618"]
Station / Stop MTA Bus Stop 305632      False Station / Stop["MTA Bus Stop 305632"]
Station / Stop MTA Bus Stop 305677      False Station / Stop["MTA Bus Stop 305677"]
Station / Stop MTA Bus Stop 305744      False Station / Stop["MTA Bus Stop 305744"]
Station / Stop MTA Bus Stop 305809      False Station / Stop["MTA Bus Stop 305809"]
Station / Stop MTA Bus Stop 305991      False Station / Stop["MTA Bus Stop 305991"]
Station / Stop MTA Bus Stop 306003      False Station / Stop["MTA Bus Stop 306003"]
Station / Stop MTA Bus Stop 306112      False Station / Stop["MTA Bus Stop 306112"]
Station / Stop MTA Bus Stop 306160      False Station / Stop["MTA Bus Stop 306160"]
Station / Stop MTA Bus Stop 306332      False Station / Stop["MTA Bus Stop 306332"]
Station / Stop MTA Bus Stop 306333      False Station / Stop["MTA Bus Stop 306333"]
Station / Stop MTA Bus Stop 306344      False Station / Stop["MTA Bus Stop 306344"]
Station / Stop MTA Bus Stop 306373      False Station / Stop["MTA Bus Stop 306373"]
Station / Stop MTA Bus Stop 306558      False Station / Stop["MTA Bus Stop 306558"]
Station / Stop MTA Bus Stop 306665      False Station / Stop["MTA Bus Stop 306665"]
Station / Stop MTA Bus Stop 306843      False Station / Stop["MTA Bus Stop 306843"]
Station / Stop MTA Bus Stop 307094      False Station / Stop["MTA Bus Stop 307094"]
Station / Stop MTA Bus Stop 307114      False Station / Stop["MTA Bus Stop 307114"]
Station / Stop MTA Bus Stop 307116      False Station / Stop["MTA Bus Stop 307116"]
Station / Stop MTA Bus Stop 307255      False Station / Stop["MTA Bus Stop 307255"]
Station / Stop MTA Bus Stop 307486      False Station / Stop["MTA Bus Stop 307486"]
Station / Stop MTA Bus Stop 307550      False Station / Stop["MTA Bus Stop 307550"]
Station / Stop MTA Bus Stop 307668      False Station / Stop["MTA Bus Stop 307668"]
Station / Stop MTA Bus Stop 307680      False Station / Stop["MTA Bus Stop 307680"]
Station / Stop MTA Bus Stop 307709      False Station / Stop["MTA Bus Stop 307709"]
Station / Stop MTA Bus Stop 307728      False Station / Stop["MTA Bus Stop 307728"]
Station / Stop MTA Bus Stop 307819      False Station / Stop["MTA Bus Stop 307819"]
Station / Stop MTA Bus Stop 307918      False Station / Stop["MTA Bus Stop 307918"]
Station / Stop MTA Bus Stop 307964      False Station / Stop["MTA Bus Stop 307964"]
Station / Stop MTA Bus Stop 307983      False Station / Stop["MTA Bus Stop 307983"]
Station / Stop MTA Bus Stop 308048      False Station / Stop["MTA Bus Stop 308048"]
Station / Stop MTA Bus Stop 308123      False Station / Stop["MTA Bus Stop 308123"]
Station / Stop MTA Bus Stop 308229      False Station / Stop["MTA Bus Stop 308229"]
Station / Stop MTA Bus Stop 308254      False Station / Stop["MTA Bus Stop 308254"]
Station / Stop MTA Bus Stop 308325      False Station / Stop["MTA Bus Stop 308325"]
Station / Stop MTA Bus Stop 308334      False Station / Stop["MTA Bus Stop 308334"]
Station / Stop MTA Bus Stop 308361      False Station / Stop["MTA Bus Stop 308361"]
Station / Stop MTA Bus Stop 308425      False Station / Stop["MTA Bus Stop 308425"]
Station / Stop MTA Bus Stop 308443      False Station / Stop["MTA Bus Stop 308443"]
Station / Stop MTA Bus Stop 308563      False Station / Stop["MTA Bus Stop 308563"]
Station / Stop MTA Bus Stop 308566      False Station / Stop["MTA Bus Stop 308566"]
Station / Stop MTA Bus Stop 400110      False Station / Stop["MTA Bus Stop 400110"]
Station / Stop MTA Bus Stop 400116      False Station / Stop["MTA Bus Stop 400116"]
Station / Stop MTA Bus Stop 400154      False Station / Stop["MTA Bus Stop 400154"]
Station / Stop MTA Bus Stop 400230      False Station / Stop["MTA Bus Stop 400230"]
Station / Stop MTA Bus Stop 400287      False Station / Stop["MTA Bus Stop 400287"]
Station / Stop MTA Bus Stop 400361      False Station / Stop["MTA Bus Stop 400361"]
Station / Stop MTA Bus Stop 400364      False Station / Stop["MTA Bus Stop 400364"]
Station / Stop MTA Bus Stop 400390      False Station / Stop["MTA Bus Stop 400390"]
Station / Stop MTA Bus Stop 400414      False Station / Stop["MTA Bus Stop 400414"]
Station / Stop MTA Bus Stop 400419      False Station / Stop["MTA Bus Stop 400419"]
Station / Stop MTA Bus Stop 400623      False Station / Stop["MTA Bus Stop 400623"]
Station / Stop MTA Bus Stop 400649      False Station / Stop["MTA Bus Stop 400649"]
Station / Stop MTA Bus Stop 400771      False Station / Stop["MTA Bus Stop 400771"]
Station / Stop MTA Bus Stop 400772      False Station / Stop["MTA Bus Stop 400772"]
Station / Stop MTA Bus Stop 400843      False Station / Stop["MTA Bus Stop 400843"]
Station / Stop MTA Bus Stop 401031      False Station / Stop["MTA Bus Stop 401031"]
Station / Stop MTA Bus Stop 401085      False Station / Stop["MTA Bus Stop 401085"]
Station / Stop MTA Bus Stop 401209      False Station / Stop["MTA Bus Stop 401209"]
Station / Stop MTA Bus Stop 401252      False Station / Stop["MTA Bus Stop 401252"]
Station / Stop MTA Bus Stop 401258      False Station / Stop["MTA Bus Stop 401258"]
Station / Stop MTA Bus Stop 401271      False Station / Stop["MTA Bus Stop 401271"]
Station / Stop MTA Bus Stop 401286      False Station / Stop["MTA Bus Stop 401286"]
Station / Stop MTA Bus Stop 401377      False Station / Stop["MTA Bus Stop 401377"]
Station / Stop MTA Bus Stop 401413      False Station / Stop["MTA Bus Stop 401413"]
Station / Stop MTA Bus Stop 401492      False Station / Stop["MTA Bus Stop 401492"]
Station / Stop MTA Bus Stop 401543      False Station / Stop["MTA Bus Stop 401543"]
Station / Stop MTA Bus Stop 401565      False Station / Stop["MTA Bus Stop 401565"]
Station / Stop MTA Bus Stop 401624      False Station / Stop["MTA Bus Stop 401624"]
Station / Stop MTA Bus Stop 401707      False Station / Stop["MTA Bus Stop 401707"]
Station / Stop MTA Bus Stop 401761      False Station / Stop["MTA Bus Stop 401761"]
Station / Stop MTA Bus Stop 401877      False Station / Stop["MTA Bus Stop 401877"]
Station / Stop MTA Bus Stop 402037      False Station / Stop["MTA Bus Stop 402037"]
Station / Stop MTA Bus Stop 402132      False Station / Stop["MTA Bus Stop 402132"]
Station / Stop MTA Bus Stop 402551      False Station / Stop["MTA Bus Stop 402551"]
Station / Stop MTA Bus Stop 402644      False Station / Stop["MTA Bus Stop 402644"]
Station / Stop MTA Bus Stop 402659      False Station / Stop["MTA Bus Stop 402659"]
Station / Stop MTA Bus Stop 402760      False Station / Stop["MTA Bus Stop 402760"]
Station / Stop MTA Bus Stop 402867      False Station / Stop["MTA Bus Stop 402867"]
Station / Stop MTA Bus Stop 403316      False Station / Stop["MTA Bus Stop 403316"]
Station / Stop MTA Bus Stop 403417      False Station / Stop["MTA Bus Stop 403417"]
Station / Stop MTA Bus Stop 403424      False Station / Stop["MTA Bus Stop 403424"]
Station / Stop MTA Bus Stop 403425      False Station / Stop["MTA Bus Stop 403425"]
Station / Stop MTA Bus Stop 403526      False Station / Stop["MTA Bus Stop 403526"]
Station / Stop MTA Bus Stop 403606      False Station / Stop["MTA Bus Stop 403606"]
Station / Stop MTA Bus Stop 403640      False Station / Stop["MTA Bus Stop 403640"]
Station / Stop MTA Bus Stop 403995      False Station / Stop["MTA Bus Stop 403995"]
Station / Stop MTA Bus Stop 404075      False Station / Stop["MTA Bus Stop 404075"]
Station / Stop MTA Bus Stop 404136      False Station / Stop["MTA Bus Stop 404136"]
Station / Stop MTA Bus Stop 404184      False Station / Stop["MTA Bus Stop 404184"]
Station / Stop MTA Bus Stop 404208      False Station / Stop["MTA Bus Stop 404208"]
Station / Stop MTA Bus Stop 404224      False Station / Stop["MTA Bus Stop 404224"]
Station / Stop MTA Bus Stop 404244      False Station / Stop["MTA Bus Stop 404244"]
Station / Stop MTA Bus Stop 404339      False Station / Stop["MTA Bus Stop 404339"]
Station / Stop MTA Bus Stop 405103      False Station / Stop["MTA Bus Stop 405103"]
Station / Stop MTA Bus Stop 405337      False Station / Stop["MTA Bus Stop 405337"]
Station / Stop MTA Bus Stop 405352      False Station / Stop["MTA Bus Stop 405352"]
Station / Stop MTA Bus Stop 405373      False Station / Stop["MTA Bus Stop 405373"]
Station / Stop MTA Bus Stop 405393      False Station / Stop["MTA Bus Stop 405393"]
Station / Stop MTA Bus Stop 405443      False Station / Stop["MTA Bus Stop 405443"]
Station / Stop MTA Bus Stop 405480      False Station / Stop["MTA Bus Stop 405480"]
Station / Stop MTA Bus Stop 405562      False Station / Stop["MTA Bus Stop 405562"]
Station / Stop MTA Bus Stop 405564      False Station / Stop["MTA Bus Stop 405564"]
Station / Stop MTA Bus Stop 450004      False Station / Stop["MTA Bus Stop 450004"]
Station / Stop MTA Bus Stop 500118      False Station / Stop["MTA Bus Stop 500118"]
Station / Stop MTA Bus Stop 500266      False Station / Stop["MTA Bus Stop 500266"]
Station / Stop MTA Bus Stop 500271      False Station / Stop["MTA Bus Stop 500271"]
Station / Stop MTA Bus Stop 500368      False Station / Stop["MTA Bus Stop 500368"]
Station / Stop MTA Bus Stop 500377      False Station / Stop["MTA Bus Stop 500377"]
Station / Stop MTA Bus Stop 500457      False Station / Stop["MTA Bus Stop 500457"]
Station / Stop MTA Bus Stop 500465      False Station / Stop["MTA Bus Stop 500465"]
Station / Stop MTA Bus Stop 500487      False Station / Stop["MTA Bus Stop 500487"]
Station / Stop MTA Bus Stop 500504      False Station / Stop["MTA Bus Stop 500504"]
Station / Stop MTA Bus Stop 500509      False Station / Stop["MTA Bus Stop 500509"]
Station / Stop MTA Bus Stop 500563      False Station / Stop["MTA Bus Stop 500563"]
Station / Stop MTA Bus Stop 500975      False Station / Stop["MTA Bus Stop 500975"]
Station / Stop MTA Bus Stop 501005      False Station / Stop["MTA Bus Stop 501005"]
Station / Stop MTA Bus Stop 501008      False Station / Stop["MTA Bus Stop 501008"]
Station / Stop MTA Bus Stop 501025      False Station / Stop["MTA Bus Stop 501025"]
Station / Stop MTA Bus Stop 501033      False Station / Stop["MTA Bus Stop 501033"]
Station / Stop MTA Bus Stop 501081      False Station / Stop["MTA Bus Stop 501081"]
Station / Stop MTA Bus Stop 501095      False Station / Stop["MTA Bus Stop 501095"]
Station / Stop MTA Bus Stop 501154      False Station / Stop["MTA Bus Stop 501154"]
Station / Stop MTA Bus Stop 501286      False Station / Stop["MTA Bus Stop 501286"]
Station / Stop MTA Bus Stop 501324      False Station / Stop["MTA Bus Stop 501324"]
Station / Stop MTA Bus Stop 501335      False Station / Stop["MTA Bus Stop 501335"]
Station / Stop MTA Bus Stop 501343      False Station / Stop["MTA Bus Stop 501343"]
Station / Stop MTA Bus Stop 501361      False Station / Stop["MTA Bus Stop 501361"]
Station / Stop MTA Bus Stop 501364      False Station / Stop["MTA Bus Stop 501364"]
Station / Stop MTA Bus Stop 501373      False Station / Stop["MTA Bus Stop 501373"]
Station / Stop MTA Bus Stop 501389      False Station / Stop["MTA Bus Stop 501389"]
Station / Stop MTA Bus Stop 501427      False Station / Stop["MTA Bus Stop 501427"]
Station / Stop MTA Bus Stop 501475      False Station / Stop["MTA Bus Stop 501475"]
Station / Stop MTA Bus Stop 501610      False Station / Stop["MTA Bus Stop 501610"]
Station / Stop MTA Bus Stop 501655      False Station / Stop["MTA Bus Stop 501655"]
Station / Stop MTA Bus Stop 501661      False Station / Stop["MTA Bus Stop 501661"]
Station / Stop MTA Bus Stop 501739      False Station / Stop["MTA Bus Stop 501739"]
Station / Stop MTA Bus Stop 501929      False Station / Stop["MTA Bus Stop 501929"]
Station / Stop MTA Bus Stop 502045      False Station / Stop["MTA Bus Stop 502045"]
Station / Stop MTA Bus Stop 502072      False Station / Stop["MTA Bus Stop 502072"]
Station / Stop MTA Bus Stop 502145      False Station / Stop["MTA Bus Stop 502145"]
Station / Stop MTA Bus Stop 502165      False Station / Stop["MTA Bus Stop 502165"]
Station / Stop MTA Bus Stop 502168      False Station / Stop["MTA Bus Stop 502168"]
Station / Stop MTA Bus Stop 502261      False Station / Stop["MTA Bus Stop 502261"]
Station / Stop MTA Bus Stop 502367      False Station / Stop["MTA Bus Stop 502367"]
Station / Stop MTA Bus Stop 502395      False Station / Stop["MTA Bus Stop 502395"]
Station / Stop MTA Bus Stop 502559      False Station / Stop["MTA Bus Stop 502559"]
Station / Stop MTA Bus Stop 502632      False Station / Stop["MTA Bus Stop 502632"]
Station / Stop MTA Bus Stop 503268      False Station / Stop["MTA Bus Stop 503268"]
Station / Stop MTA Bus Stop 503310      False Station / Stop["MTA Bus Stop 503310"]
Station / Stop MTA Bus Stop 503391      False Station / Stop["MTA Bus Stop 503391"]
Station / Stop MTA Bus Stop 503402      False Station / Stop["MTA Bus Stop 503402"]
Station / Stop MTA Bus Stop 503490      False Station / Stop["MTA Bus Stop 503490"]
Station / Stop MTA Bus Stop 503533      False Station / Stop["MTA Bus Stop 503533"]
Station / Stop MTA Bus Stop 503539      False Station / Stop["MTA Bus Stop 503539"]
Station / Stop MTA Bus Stop 503543      False Station / Stop["MTA Bus Stop 503543"]
Station / Stop MTA Bus Stop 503646      False Station / Stop["MTA Bus Stop 503646"]
Station / Stop MTA Bus Stop 503658      False Station / Stop["MTA Bus Stop 503658"]
Station / Stop MTA Bus Stop 503734      False Station / Stop["MTA Bus Stop 503734"]
Station / Stop MTA Bus Stop 503890      False Station / Stop["MTA Bus Stop 503890"]
Station / Stop MTA Bus Stop 503902      False Station / Stop["MTA Bus Stop 503902"]
Station / Stop MTA Bus Stop 503911      False Station / Stop["MTA Bus Stop 503911"]
Station / Stop MTA Bus Stop 504246      False Station / Stop["MTA Bus Stop 504246"]
Station / Stop MTA Bus Stop 504253      False Station / Stop["MTA Bus Stop 504253"]
Station / Stop MTA Bus Stop 504298      False Station / Stop["MTA Bus Stop 504298"]
Station / Stop MTA Bus Stop 504337      False Station / Stop["MTA Bus Stop 504337"]
Station / Stop MTA Bus Stop 504400      False Station / Stop["MTA Bus Stop 504400"]
Station / Stop MTA Bus Stop 504401      False Station / Stop["MTA Bus Stop 504401"]
Station / Stop MTA Bus Stop 504452      False Station / Stop["MTA Bus Stop 504452"]
Station / Stop MTA Bus Stop 504457      False Station / Stop["MTA Bus Stop 504457"]
Station / Stop MTA Bus Stop 504500      False Station / Stop["MTA Bus Stop 504500"]
Station / Stop MTA Bus Stop 504544      False Station / Stop["MTA Bus Stop 504544"]
Station / Stop MTA Bus Stop 505077      False Station / Stop["MTA Bus Stop 505077"]
Station / Stop MTA Bus Stop 505085      False Station / Stop["MTA Bus Stop 505085"]
Station / Stop MTA Bus Stop 505173      False Station / Stop["MTA Bus Stop 505173"]
Station / Stop MTA Bus Stop 550047      False Station / Stop["MTA Bus Stop 550047"]
Station / Stop MTA Bus Stop 550074      False Station / Stop["MTA Bus Stop 550074"]
Station / Stop MTA Bus Stop 550112      False Station / Stop["MTA Bus Stop 550112"]
Station / Stop MTA Bus Stop 550140      False Station / Stop["MTA Bus Stop 550140"]
Station / Stop MTA Bus Stop 550178      False Station / Stop["MTA Bus Stop 550178"]
Station / Stop MTA Bus Stop 550182      False Station / Stop["MTA Bus Stop 550182"]
Station / Stop MTA Bus Stop 550192      False Station / Stop["MTA Bus Stop 550192"]
Station / Stop MTA Bus Stop 550194      False Station / Stop["MTA Bus Stop 550194"]
Station / Stop MTA Bus Stop 550235      False Station / Stop["MTA Bus Stop 550235"]
Station / Stop MTA Bus Stop 550321      False Station / Stop["MTA Bus Stop 550321"]
Station / Stop MTA Bus Stop 550431      False Station / Stop["MTA Bus Stop 550431"]
Station / Stop MTA Bus Stop 550467      False Station / Stop["MTA Bus Stop 550467"]
Station / Stop MTA Bus Stop 550503      False Station / Stop["MTA Bus Stop 550503"]
Station / Stop MTA Bus Stop 550522      False Station / Stop["MTA Bus Stop 550522"]
Station / Stop MTA Bus Stop 550537      False Station / Stop["MTA Bus Stop 550537"]
Station / Stop MTA Bus Stop 550672      False Station / Stop["MTA Bus Stop 550672"]
Station / Stop MTA Bus Stop 550943      False Station / Stop["MTA Bus Stop 550943"]
Station / Stop MTA Bus Stop 550980      False Station / Stop["MTA Bus Stop 550980"]
Station / Stop MTA Bus Stop 551021      False Station / Stop["MTA Bus Stop 551021"]
Station / Stop MTA Bus Stop 551023      False Station / Stop["MTA Bus Stop 551023"]
Station / Stop MTA Bus Stop 551024      False Station / Stop["MTA Bus Stop 551024"]
Station / Stop MTA Bus Stop 551044      False Station / Stop["MTA Bus Stop 551044"]
Station / Stop MTA Bus Stop 551073      False Station / Stop["MTA Bus Stop 551073"]
Station / Stop MTA Bus Stop 551088      False Station / Stop["MTA Bus Stop 551088"]
Station / Stop MTA Bus Stop 551112      False Station / Stop["MTA Bus Stop 551112"]
Station / Stop MTA Bus Stop 551212      False Station / Stop["MTA Bus Stop 551212"]
Station / Stop MTA Bus Stop 551310      False Station / Stop["MTA Bus Stop 551310"]
Station / Stop MTA Bus Stop 551354      False Station / Stop["MTA Bus Stop 551354"]
Station / Stop MTA Bus Stop 551548      False Station / Stop["MTA Bus Stop 551548"]
Station / Stop MTA Bus Stop 551590      False Station / Stop["MTA Bus Stop 551590"]
Station / Stop MTA Bus Stop 551661      False Station / Stop["MTA Bus Stop 551661"]
Station / Stop MTA Bus Stop 551692      False Station / Stop["MTA Bus Stop 551692"]
Station / Stop MTA Bus Stop 551800      False Station / Stop["MTA Bus Stop 551800"]
Station / Stop MTA Bus Stop 551825      False Station / Stop["MTA Bus Stop 551825"]
Station / Stop MTA Bus Stop 551916      False Station / Stop["MTA Bus Stop 551916"]
Station / Stop MTA Bus Stop 552029      False Station / Stop["MTA Bus Stop 552029"]
Station / Stop MTA Bus Stop 552131      False Station / Stop["MTA Bus Stop 552131"]
Station / Stop MTA Bus Stop 552190      False Station / Stop["MTA Bus Stop 552190"]
Station / Stop MTA Bus Stop 552214      False Station / Stop["MTA Bus Stop 552214"]
Station / Stop MTA Bus Stop 552216      False Station / Stop["MTA Bus Stop 552216"]
Station / Stop MTA Bus Stop 552231      False Station / Stop["MTA Bus Stop 552231"]
Station / Stop MTA Bus Stop 552249      False Station / Stop["MTA Bus Stop 552249"]
Station / Stop MTA Bus Stop 552315      False Station / Stop["MTA Bus Stop 552315"]
Station / Stop MTA Bus Stop 552326      False Station / Stop["MTA Bus Stop 552326"]
Station / Stop MTA Bus Stop 552356      False Station / Stop["MTA Bus Stop 552356"]
Station / Stop MTA Bus Stop 552378      False Station / Stop["MTA Bus Stop 552378"]
Station / Stop MTA Bus Stop 552380      False Station / Stop["MTA Bus Stop 552380"]
Station / Stop MTA Bus Stop 552381      False Station / Stop["MTA Bus Stop 552381"]
Station / Stop MTA Bus Stop 552393      False Station / Stop["MTA Bus Stop 552393"]
Station / Stop MTA Bus Stop 552484      False Station / Stop["MTA Bus Stop 552484"]
Station / Stop MTA Bus Stop 552960      False Station / Stop["MTA Bus Stop 552960"]
Station / Stop MTA Bus Stop 552994      False Station / Stop["MTA Bus Stop 552994"]
Station / Stop MTA Bus Stop 552995      False Station / Stop["MTA Bus Stop 552995"]
Station / Stop MTA Bus Stop 553025      False Station / Stop["MTA Bus Stop 553025"]
Station / Stop MTA Bus Stop 553058      False Station / Stop["MTA Bus Stop 553058"]
Station / Stop MTA Bus Stop 553218      False Station / Stop["MTA Bus Stop 553218"]
Station / Stop MTA Bus Stop 553262      False Station / Stop["MTA Bus Stop 553262"]
Station / Stop MTA Bus Stop 553264      False Station / Stop["MTA Bus Stop 553264"]
Station / Stop MTA Bus Stop 553295      False Station / Stop["MTA Bus Stop 553295"]
Station / Stop MTA Bus Stop 553349      False Station / Stop["MTA Bus Stop 553349"]
Station / Stop MTA Bus Stop 553359      False Station / Stop["MTA Bus Stop 553359"]
Station / Stop MTA Bus Stop 802104      False Station / Stop["MTA Bus Stop 802104"]
Station / Stop MTA Bus Stop 903235      False Station / Stop["MTA Bus Stop 903235"]
Station / Stop MTA Bus Stop 905196      False Station / Stop["MTA Bus Stop 905196"]
Station / Stop MTA Bus Stop 930032      False Station / Stop["MTA Bus Stop 930032"]
   Time of Day           Afternoon       True       (reference; all contrasts zero)
   Time of Day             Evening      False                Time of Day["Evening"]
   Time of Day              Midday      False                 Time of Day["Midday"]
   Time of Day             Morning      False                Time of Day["Morning"]
   Time of Day               Night      False                  Time of Day["Night"]
   Day of Week              Friday       True       (reference; all contrasts zero)
   Day of Week              Monday      False                 Day of Week["Monday"]
   Day of Week            Saturday      False               Day of Week["Saturday"]
   Day of Week              Sunday      False                 Day of Week["Sunday"]
   Day of Week            Thursday      False               Day of Week["Thursday"]
   Day of Week             Tuesday      False                Day of Week["Tuesday"]
   Day of Week           Wednesday      False              Day of Week["Wednesday"]
 Month of Year                July       True       (reference; all contrasts zero)
 Month of Year               March      False                Month of Year["March"]
 Month of Year             October      False              Month of Year["October"]
```

- Enhanced-model interaction terms (2): Passenger Volume × Vehicle Frequency (pairwise); Passenger Volume × Vehicle Frequency × Time of Day (higher-order)
- Hierarchy principle: lower-order components of each higher-order term are included automatically (Passenger Volume × Time of Day; Vehicle Frequency × Time of Day). With every lower-order term present, centering only reparametrizes the model, so predictions do not depend on where each variable's zero lies.
- Numerical factors are centered at their training means before interaction products are formed (main effects stay in original units). Main-effect coefficients of the enhanced model therefore describe the effect at the training mean of the interacting predictors.

```text
        Predictor  Training Mean Used for Centering
 Passenger Volume                        333.056938
Vehicle Frequency                          5.362125
```

- Fitted design diagnostics:

```text
       Model  Training Rows  Feature Count  Centered Design Rank  Residual Degrees of Freedom  Condition Number  Interaction Factors Centered  Maximum VIF
Baseline MLR           8000            413                   413                         7586     117070.694812                         False     5.466046
Enhanced MLR           8000            426                   426                         7573     590105.825614                          True    22.234979
```

- Variance inflation factors (VIF = 1 / (1 − R²) of each term regressed on the others; above 10 indicates strong multicollinearity):

```text
       Model                                                          Term       VIF            Note
Baseline MLR                                              Passenger Volume  5.466046 Moderate (5–10)
Baseline MLR                                             Vehicle Frequency  4.175406                
Baseline MLR                         Station / Stop["MTA Bus Stop 100108"]  2.288299                
Baseline MLR                         Station / Stop["MTA Bus Stop 100118"]  1.667772                
Baseline MLR                         Station / Stop["MTA Bus Stop 100232"]  1.728774                
Baseline MLR                         Station / Stop["MTA Bus Stop 100342"]  2.011911                
Baseline MLR                         Station / Stop["MTA Bus Stop 100366"]  1.861890                
Baseline MLR                         Station / Stop["MTA Bus Stop 100368"]  2.332766                
Baseline MLR                         Station / Stop["MTA Bus Stop 100473"]  1.813291                
Baseline MLR                         Station / Stop["MTA Bus Stop 100495"]  1.776417                
Baseline MLR                         Station / Stop["MTA Bus Stop 100506"]  1.827597                
Baseline MLR                         Station / Stop["MTA Bus Stop 100533"]  1.581190                
Baseline MLR                         Station / Stop["MTA Bus Stop 100591"]  1.765525                
Baseline MLR                         Station / Stop["MTA Bus Stop 100613"]  1.621541                
Baseline MLR                         Station / Stop["MTA Bus Stop 100752"]  2.299635                
Baseline MLR                         Station / Stop["MTA Bus Stop 100796"]  2.385789                
Baseline MLR                         Station / Stop["MTA Bus Stop 101034"]  2.489489                
Baseline MLR                         Station / Stop["MTA Bus Stop 101071"]  1.913399                
Baseline MLR                         Station / Stop["MTA Bus Stop 101149"]  2.003018                
Baseline MLR                         Station / Stop["MTA Bus Stop 101275"]  1.546838                
Baseline MLR                         Station / Stop["MTA Bus Stop 101378"]  2.239835                
Baseline MLR                         Station / Stop["MTA Bus Stop 101499"]  1.672781                
Baseline MLR                         Station / Stop["MTA Bus Stop 101759"]  1.819466                
Baseline MLR                         Station / Stop["MTA Bus Stop 101770"]  2.013589                
Baseline MLR                         Station / Stop["MTA Bus Stop 101933"]  2.340238                
Baseline MLR                         Station / Stop["MTA Bus Stop 102145"]  1.684355                
Baseline MLR                         Station / Stop["MTA Bus Stop 102187"]  1.786338                
Baseline MLR                         Station / Stop["MTA Bus Stop 102308"]  2.487230                
Baseline MLR                         Station / Stop["MTA Bus Stop 102666"]  1.814198                
Baseline MLR                         Station / Stop["MTA Bus Stop 102903"]  2.215871                
Baseline MLR                         Station / Stop["MTA Bus Stop 102991"]  1.963094                
Baseline MLR                         Station / Stop["MTA Bus Stop 103000"]  1.632568                
Baseline MLR                         Station / Stop["MTA Bus Stop 103060"]  2.054205                
Baseline MLR                         Station / Stop["MTA Bus Stop 103072"]  1.874306                
Baseline MLR                         Station / Stop["MTA Bus Stop 103172"]  1.582344                
Baseline MLR                         Station / Stop["MTA Bus Stop 103195"]  1.972134                
Baseline MLR                         Station / Stop["MTA Bus Stop 103324"]  1.628223                
Baseline MLR                         Station / Stop["MTA Bus Stop 103490"]  2.158190                
Baseline MLR                         Station / Stop["MTA Bus Stop 103498"]  1.389362                
Baseline MLR                         Station / Stop["MTA Bus Stop 103556"]  1.683266                
Baseline MLR                         Station / Stop["MTA Bus Stop 103599"]  1.775941                
Baseline MLR                         Station / Stop["MTA Bus Stop 103721"]  2.290277                
Baseline MLR                         Station / Stop["MTA Bus Stop 103776"]  1.819545                
Baseline MLR                         Station / Stop["MTA Bus Stop 103787"]  2.101839                
Baseline MLR                         Station / Stop["MTA Bus Stop 104104"]  2.098826                
Baseline MLR                         Station / Stop["MTA Bus Stop 104312"]  1.968982                
Baseline MLR                         Station / Stop["MTA Bus Stop 104492"]  1.591737                
Baseline MLR                         Station / Stop["MTA Bus Stop 104526"]  2.059177                
Baseline MLR                         Station / Stop["MTA Bus Stop 104681"]  1.918687                
Baseline MLR                         Station / Stop["MTA Bus Stop 200129"]  1.965554                
Baseline MLR                         Station / Stop["MTA Bus Stop 200144"]  1.779126                
Baseline MLR                         Station / Stop["MTA Bus Stop 200273"]  1.924454                
Baseline MLR                         Station / Stop["MTA Bus Stop 200278"]  1.493822                
Baseline MLR                         Station / Stop["MTA Bus Stop 200302"]  2.314011                
Baseline MLR                         Station / Stop["MTA Bus Stop 200442"]  1.818802                
Baseline MLR                         Station / Stop["MTA Bus Stop 200714"]  2.250597                
Baseline MLR                         Station / Stop["MTA Bus Stop 200754"]  1.489542                
Baseline MLR                         Station / Stop["MTA Bus Stop 200856"]  1.198158                
Baseline MLR                         Station / Stop["MTA Bus Stop 201053"]  1.679944                
Baseline MLR                         Station / Stop["MTA Bus Stop 201118"]  2.207534                
Baseline MLR                         Station / Stop["MTA Bus Stop 201235"]  1.787319                
Baseline MLR                         Station / Stop["MTA Bus Stop 201272"]  1.638020                
Baseline MLR                         Station / Stop["MTA Bus Stop 201283"]  1.786925                
Baseline MLR                         Station / Stop["MTA Bus Stop 201557"]  1.728503                
Baseline MLR                         Station / Stop["MTA Bus Stop 201574"]  1.631158                
Baseline MLR                         Station / Stop["MTA Bus Stop 201593"]  2.296117                
Baseline MLR                         Station / Stop["MTA Bus Stop 201608"]  1.864242                
Baseline MLR                         Station / Stop["MTA Bus Stop 201611"]  2.010730                
Baseline MLR                         Station / Stop["MTA Bus Stop 201612"]  2.012236                
Baseline MLR                         Station / Stop["MTA Bus Stop 201617"]  1.392875                
Baseline MLR                         Station / Stop["MTA Bus Stop 202048"]  1.822285                
Baseline MLR                         Station / Stop["MTA Bus Stop 202389"]  1.587190                
Baseline MLR                         Station / Stop["MTA Bus Stop 202681"]  2.001797                
Baseline MLR                         Station / Stop["MTA Bus Stop 203382"]  2.125094                
Baseline MLR                         Station / Stop["MTA Bus Stop 203674"]  1.866030                
Baseline MLR                         Station / Stop["MTA Bus Stop 203698"]  2.141803                
Baseline MLR                         Station / Stop["MTA Bus Stop 204074"]  1.726406                
Baseline MLR                         Station / Stop["MTA Bus Stop 300116"]  1.729638                
Baseline MLR                         Station / Stop["MTA Bus Stop 300213"]  1.811849                
Baseline MLR                         Station / Stop["MTA Bus Stop 300220"]  2.474594                
Baseline MLR                         Station / Stop["MTA Bus Stop 300394"]  1.776053                
Baseline MLR                         Station / Stop["MTA Bus Stop 300438"]  2.098277                
Baseline MLR                         Station / Stop["MTA Bus Stop 300455"]  1.904035                
Baseline MLR                         Station / Stop["MTA Bus Stop 300474"]  1.857719                
Baseline MLR                         Station / Stop["MTA Bus Stop 300500"]  1.814965                
Baseline MLR                         Station / Stop["MTA Bus Stop 300532"]  2.103406                
Baseline MLR                         Station / Stop["MTA Bus Stop 300611"]  2.250534                
Baseline MLR                         Station / Stop["MTA Bus Stop 300662"]  2.189771                
Baseline MLR                         Station / Stop["MTA Bus Stop 300690"]  1.874463                
Baseline MLR                         Station / Stop["MTA Bus Stop 300740"]  1.926411                
Baseline MLR                         Station / Stop["MTA Bus Stop 300769"]  1.630778                
Baseline MLR                         Station / Stop["MTA Bus Stop 300809"]  1.907587                
Baseline MLR                         Station / Stop["MTA Bus Stop 300814"]  2.243696                
Baseline MLR                         Station / Stop["MTA Bus Stop 300886"]  1.382364                
Baseline MLR                         Station / Stop["MTA Bus Stop 300890"]  2.103175                
Baseline MLR                         Station / Stop["MTA Bus Stop 300900"]  1.865682                
Baseline MLR                         Station / Stop["MTA Bus Stop 300922"]  1.441083                
Baseline MLR                         Station / Stop["MTA Bus Stop 300978"]  2.147749                
Baseline MLR                         Station / Stop["MTA Bus Stop 300991"]  1.908442                
Baseline MLR                         Station / Stop["MTA Bus Stop 301002"]  2.337562                
Baseline MLR                         Station / Stop["MTA Bus Stop 301148"]  2.001125                
Baseline MLR                         Station / Stop["MTA Bus Stop 301179"]  2.053646                
Baseline MLR                         Station / Stop["MTA Bus Stop 301187"]  2.241662                
Baseline MLR                         Station / Stop["MTA Bus Stop 301586"]  1.532620                
Baseline MLR                         Station / Stop["MTA Bus Stop 301588"]  1.971773                
Baseline MLR                         Station / Stop["MTA Bus Stop 301606"]  1.958691                
Baseline MLR                         Station / Stop["MTA Bus Stop 301620"]  1.951671                
Baseline MLR                         Station / Stop["MTA Bus Stop 301628"]  1.868257                
Baseline MLR                         Station / Stop["MTA Bus Stop 301749"]  1.817970                
Baseline MLR                         Station / Stop["MTA Bus Stop 301791"]  2.439193                
Baseline MLR                         Station / Stop["MTA Bus Stop 301802"]  2.012846                
Baseline MLR                         Station / Stop["MTA Bus Stop 301883"]  2.067794                
Baseline MLR                         Station / Stop["MTA Bus Stop 301933"]  2.142006                
Baseline MLR                         Station / Stop["MTA Bus Stop 302166"]  1.916341                
Baseline MLR                         Station / Stop["MTA Bus Stop 302300"]  1.961828                
Baseline MLR                         Station / Stop["MTA Bus Stop 302312"]  1.577982                
Baseline MLR                         Station / Stop["MTA Bus Stop 302418"]  1.870597                
Baseline MLR                         Station / Stop["MTA Bus Stop 302509"]  2.104811                
Baseline MLR                         Station / Stop["MTA Bus Stop 302514"]  1.957786                
Baseline MLR                         Station / Stop["MTA Bus Stop 302750"]  1.949006                
Baseline MLR                         Station / Stop["MTA Bus Stop 302791"]  2.049797                
Baseline MLR                         Station / Stop["MTA Bus Stop 302890"]  1.782023                
Baseline MLR                         Station / Stop["MTA Bus Stop 303034"]  2.188142                
Baseline MLR                         Station / Stop["MTA Bus Stop 303159"]  1.670224                
Baseline MLR                         Station / Stop["MTA Bus Stop 303172"]  2.333290                
Baseline MLR                         Station / Stop["MTA Bus Stop 303228"]  1.952201                
Baseline MLR                         Station / Stop["MTA Bus Stop 303374"]  2.337142                
Baseline MLR                         Station / Stop["MTA Bus Stop 303539"]  1.775930                
Baseline MLR                         Station / Stop["MTA Bus Stop 303567"]  1.774262                
Baseline MLR                         Station / Stop["MTA Bus Stop 303664"]  1.859211                
Baseline MLR                         Station / Stop["MTA Bus Stop 303686"]  1.954111                
Baseline MLR                         Station / Stop["MTA Bus Stop 303782"]  2.008723                
Baseline MLR                         Station / Stop["MTA Bus Stop 303788"]  1.629168                
Baseline MLR                         Station / Stop["MTA Bus Stop 303871"]  1.827228                
Baseline MLR                         Station / Stop["MTA Bus Stop 303885"]  2.166026                
Baseline MLR                         Station / Stop["MTA Bus Stop 303911"]  1.678155                
Baseline MLR                         Station / Stop["MTA Bus Stop 303929"]  2.248068                
Baseline MLR                         Station / Stop["MTA Bus Stop 303940"]  1.722751                
Baseline MLR                         Station / Stop["MTA Bus Stop 303943"]  1.864421                
Baseline MLR                         Station / Stop["MTA Bus Stop 303959"]  1.720256                
Baseline MLR                         Station / Stop["MTA Bus Stop 303976"]  1.864503                
Baseline MLR                         Station / Stop["MTA Bus Stop 303977"]  2.243384                
Baseline MLR                         Station / Stop["MTA Bus Stop 304005"]  2.193663                
Baseline MLR                         Station / Stop["MTA Bus Stop 304007"]  2.240031                
Baseline MLR                         Station / Stop["MTA Bus Stop 304009"]  2.198248                
Baseline MLR                         Station / Stop["MTA Bus Stop 304402"]  1.817036                
Baseline MLR                         Station / Stop["MTA Bus Stop 304405"]  2.150718                
Baseline MLR                         Station / Stop["MTA Bus Stop 304412"]  1.673962                
Baseline MLR                         Station / Stop["MTA Bus Stop 304649"]  1.859695                
Baseline MLR                         Station / Stop["MTA Bus Stop 304710"]  1.774187                
Baseline MLR                         Station / Stop["MTA Bus Stop 304984"]  1.735850                
Baseline MLR                         Station / Stop["MTA Bus Stop 305015"]  1.924684                
Baseline MLR                         Station / Stop["MTA Bus Stop 305050"]  1.876006                
Baseline MLR                         Station / Stop["MTA Bus Stop 305057"]  1.975228                
Baseline MLR                         Station / Stop["MTA Bus Stop 305060"]  1.773910                
Baseline MLR                         Station / Stop["MTA Bus Stop 305066"]  1.877846                
Baseline MLR                         Station / Stop["MTA Bus Stop 305230"]  2.010072                
Baseline MLR                         Station / Stop["MTA Bus Stop 305312"]  1.769616                
Baseline MLR                         Station / Stop["MTA Bus Stop 305367"]  1.815426                
Baseline MLR                         Station / Stop["MTA Bus Stop 305388"]  1.815031                
Baseline MLR                         Station / Stop["MTA Bus Stop 305610"]  2.021336                
Baseline MLR                         Station / Stop["MTA Bus Stop 305618"]  1.821962                
Baseline MLR                         Station / Stop["MTA Bus Stop 305632"]  1.911095                
Baseline MLR                         Station / Stop["MTA Bus Stop 305677"]  1.905909                
Baseline MLR                         Station / Stop["MTA Bus Stop 305744"]  1.811858                
Baseline MLR                         Station / Stop["MTA Bus Stop 305809"]  1.632193                
Baseline MLR                         Station / Stop["MTA Bus Stop 305991"]  1.680891                
Baseline MLR                         Station / Stop["MTA Bus Stop 306003"]  1.972379                
Baseline MLR                         Station / Stop["MTA Bus Stop 306112"]  1.905313                
Baseline MLR                         Station / Stop["MTA Bus Stop 306160"]  1.963915                
Baseline MLR                         Station / Stop["MTA Bus Stop 306332"]  2.056450                
Baseline MLR                         Station / Stop["MTA Bus Stop 306333"]  2.061494                
Baseline MLR                         Station / Stop["MTA Bus Stop 306344"]  1.815598                
Baseline MLR                         Station / Stop["MTA Bus Stop 306373"]  1.197476                
Baseline MLR                         Station / Stop["MTA Bus Stop 306558"]  1.953842                
Baseline MLR                         Station / Stop["MTA Bus Stop 306665"]  1.826238                
Baseline MLR                         Station / Stop["MTA Bus Stop 306843"]  1.961706                
Baseline MLR                         Station / Stop["MTA Bus Stop 307094"]  2.334325                
Baseline MLR                         Station / Stop["MTA Bus Stop 307114"]  2.058720                
Baseline MLR                         Station / Stop["MTA Bus Stop 307116"]  2.144854                
Baseline MLR                         Station / Stop["MTA Bus Stop 307255"]  2.153553                
Baseline MLR                         Station / Stop["MTA Bus Stop 307486"]  1.966429                
Baseline MLR                         Station / Stop["MTA Bus Stop 307550"]  1.718576                
Baseline MLR                         Station / Stop["MTA Bus Stop 307668"]  1.869071                
Baseline MLR                         Station / Stop["MTA Bus Stop 307680"]  1.719749                
Baseline MLR                         Station / Stop["MTA Bus Stop 307709"]  1.244021                
Baseline MLR                         Station / Stop["MTA Bus Stop 307728"]  2.204673                
Baseline MLR                         Station / Stop["MTA Bus Stop 307819"]  2.066370                
Baseline MLR                         Station / Stop["MTA Bus Stop 307918"]  1.910464                
Baseline MLR                         Station / Stop["MTA Bus Stop 307964"]  1.871210                
Baseline MLR                         Station / Stop["MTA Bus Stop 307983"]  1.998145                
Baseline MLR                         Station / Stop["MTA Bus Stop 308048"]  1.914916                
Baseline MLR                         Station / Stop["MTA Bus Stop 308123"]  2.241932                
Baseline MLR                         Station / Stop["MTA Bus Stop 308229"]  2.284712                
Baseline MLR                         Station / Stop["MTA Bus Stop 308254"]  1.540919                
Baseline MLR                         Station / Stop["MTA Bus Stop 308325"]  1.912728                
Baseline MLR                         Station / Stop["MTA Bus Stop 308334"]  2.487247                
Baseline MLR                         Station / Stop["MTA Bus Stop 308361"]  1.583527                
Baseline MLR                         Station / Stop["MTA Bus Stop 308425"]  2.352080                
Baseline MLR                         Station / Stop["MTA Bus Stop 308443"]  2.050330                
Baseline MLR                         Station / Stop["MTA Bus Stop 308563"]  1.910949                
Baseline MLR                         Station / Stop["MTA Bus Stop 308566"]  1.957454                
Baseline MLR                         Station / Stop["MTA Bus Stop 400110"]  2.295402                
Baseline MLR                         Station / Stop["MTA Bus Stop 400116"]  2.061222                
Baseline MLR                         Station / Stop["MTA Bus Stop 400154"]  2.146004                
Baseline MLR                         Station / Stop["MTA Bus Stop 400230"]  2.051550                
Baseline MLR                         Station / Stop["MTA Bus Stop 400287"]  2.243787                
Baseline MLR                         Station / Stop["MTA Bus Stop 400361"]  2.207703                
Baseline MLR                         Station / Stop["MTA Bus Stop 400364"]  1.530098                
Baseline MLR                         Station / Stop["MTA Bus Stop 400390"]  1.721482                
Baseline MLR                         Station / Stop["MTA Bus Stop 400414"]  2.003563                
Baseline MLR                         Station / Stop["MTA Bus Stop 400419"]  2.006767                
Baseline MLR                         Station / Stop["MTA Bus Stop 400623"]  2.055136                
Baseline MLR                         Station / Stop["MTA Bus Stop 400649"]  1.908651                
Baseline MLR                         Station / Stop["MTA Bus Stop 400771"]  2.197967                
Baseline MLR                         Station / Stop["MTA Bus Stop 400772"]  2.102408                
Baseline MLR                         Station / Stop["MTA Bus Stop 400843"]  1.774114                
Baseline MLR                         Station / Stop["MTA Bus Stop 401031"]  2.052328                
Baseline MLR                         Station / Stop["MTA Bus Stop 401085"]  2.377230                
Baseline MLR                         Station / Stop["MTA Bus Stop 401209"]  2.103262                
Baseline MLR                         Station / Stop["MTA Bus Stop 401252"]  2.262410                
Baseline MLR                         Station / Stop["MTA Bus Stop 401258"]  1.870052                
Baseline MLR                         Station / Stop["MTA Bus Stop 401271"]  2.017725                
Baseline MLR                         Station / Stop["MTA Bus Stop 401286"]  2.010908                
Baseline MLR                         Station / Stop["MTA Bus Stop 401377"]  1.832098                
Baseline MLR                         Station / Stop["MTA Bus Stop 401413"]  2.436095                
Baseline MLR                         Station / Stop["MTA Bus Stop 401492"]  2.005617                
Baseline MLR                         Station / Stop["MTA Bus Stop 401543"]  1.930640                
Baseline MLR                         Station / Stop["MTA Bus Stop 401565"]  1.928714                
Baseline MLR                         Station / Stop["MTA Bus Stop 401624"]  1.857869                
Baseline MLR                         Station / Stop["MTA Bus Stop 401707"]  2.348242                
Baseline MLR                         Station / Stop["MTA Bus Stop 401761"]  2.147223                
Baseline MLR                         Station / Stop["MTA Bus Stop 401877"]  2.049593                
Baseline MLR                         Station / Stop["MTA Bus Stop 402037"]  1.966459                
Baseline MLR                         Station / Stop["MTA Bus Stop 402132"]  2.142468                
Baseline MLR                         Station / Stop["MTA Bus Stop 402551"]  1.713876                
Baseline MLR                         Station / Stop["MTA Bus Stop 402644"]  2.148161                
Baseline MLR                         Station / Stop["MTA Bus Stop 402659"]  2.156944                
Baseline MLR                         Station / Stop["MTA Bus Stop 402760"]  1.673646                
Baseline MLR                         Station / Stop["MTA Bus Stop 402867"]  1.867283                
Baseline MLR                         Station / Stop["MTA Bus Stop 403316"]  1.626352                
Baseline MLR                         Station / Stop["MTA Bus Stop 403417"]  2.014421                
Baseline MLR                         Station / Stop["MTA Bus Stop 403424"]  2.200147                
Baseline MLR                         Station / Stop["MTA Bus Stop 403425"]  2.300458                
Baseline MLR                         Station / Stop["MTA Bus Stop 403526"]  2.008757                
Baseline MLR                         Station / Stop["MTA Bus Stop 403606"]  2.011601                
Baseline MLR                         Station / Stop["MTA Bus Stop 403640"]  1.105331                
Baseline MLR                         Station / Stop["MTA Bus Stop 403995"]  2.148190                
Baseline MLR                         Station / Stop["MTA Bus Stop 404075"]  2.331249                
Baseline MLR                         Station / Stop["MTA Bus Stop 404136"]  2.203925                
Baseline MLR                         Station / Stop["MTA Bus Stop 404184"]  1.814906                
Baseline MLR                         Station / Stop["MTA Bus Stop 404208"]  1.953695                
Baseline MLR                         Station / Stop["MTA Bus Stop 404224"]  2.107897                
Baseline MLR                         Station / Stop["MTA Bus Stop 404244"]  2.332592                
Baseline MLR                         Station / Stop["MTA Bus Stop 404339"]  1.865138                
Baseline MLR                         Station / Stop["MTA Bus Stop 405103"]  2.720564                
Baseline MLR                         Station / Stop["MTA Bus Stop 405337"]  2.152649                
Baseline MLR                         Station / Stop["MTA Bus Stop 405352"]  1.349214                
Baseline MLR                         Station / Stop["MTA Bus Stop 405373"]  1.864688                
Baseline MLR                         Station / Stop["MTA Bus Stop 405393"]  2.427052                
Baseline MLR                         Station / Stop["MTA Bus Stop 405443"]  1.637734                
Baseline MLR                         Station / Stop["MTA Bus Stop 405480"]  1.916340                
Baseline MLR                         Station / Stop["MTA Bus Stop 405562"]  1.627304                
Baseline MLR                         Station / Stop["MTA Bus Stop 405564"]  2.027444                
Baseline MLR                         Station / Stop["MTA Bus Stop 450004"]  1.101486                
Baseline MLR                         Station / Stop["MTA Bus Stop 500118"]  2.205526                
Baseline MLR                         Station / Stop["MTA Bus Stop 500266"]  2.343141                
Baseline MLR                         Station / Stop["MTA Bus Stop 500271"]  2.339929                
Baseline MLR                         Station / Stop["MTA Bus Stop 500368"]  1.872018                
Baseline MLR                         Station / Stop["MTA Bus Stop 500377"]  2.304459                
Baseline MLR                         Station / Stop["MTA Bus Stop 500457"]  1.820445                
Baseline MLR                         Station / Stop["MTA Bus Stop 500465"]  1.971206                
Baseline MLR                         Station / Stop["MTA Bus Stop 500487"]  2.016143                
Baseline MLR                         Station / Stop["MTA Bus Stop 500504"]  2.016001                
Baseline MLR                         Station / Stop["MTA Bus Stop 500509"]  2.824710                
Baseline MLR                         Station / Stop["MTA Bus Stop 500563"]  2.195046                
Baseline MLR                         Station / Stop["MTA Bus Stop 500975"]  1.723977                
Baseline MLR                         Station / Stop["MTA Bus Stop 501005"]  1.998670                
Baseline MLR                         Station / Stop["MTA Bus Stop 501008"]  2.342787                
Baseline MLR                         Station / Stop["MTA Bus Stop 501025"]  2.188448                
Baseline MLR                         Station / Stop["MTA Bus Stop 501033"]  1.911878                
Baseline MLR                         Station / Stop["MTA Bus Stop 501081"]  2.095665                
Baseline MLR                         Station / Stop["MTA Bus Stop 501095"]  2.398962                
Baseline MLR                         Station / Stop["MTA Bus Stop 501154"]  2.056527                
Baseline MLR                         Station / Stop["MTA Bus Stop 501286"]  1.975816                
Baseline MLR                         Station / Stop["MTA Bus Stop 501324"]  1.714020                
Baseline MLR                         Station / Stop["MTA Bus Stop 501335"]  2.048346                
Baseline MLR                         Station / Stop["MTA Bus Stop 501343"]  1.816423                
Baseline MLR                         Station / Stop["MTA Bus Stop 501361"]  2.268565                
Baseline MLR                         Station / Stop["MTA Bus Stop 501364"]  2.356206                
Baseline MLR                         Station / Stop["MTA Bus Stop 501373"]  1.819960                
Baseline MLR                         Station / Stop["MTA Bus Stop 501389"]  2.576040                
Baseline MLR                         Station / Stop["MTA Bus Stop 501427"]  1.621435                
Baseline MLR                         Station / Stop["MTA Bus Stop 501475"]  1.669326                
Baseline MLR                         Station / Stop["MTA Bus Stop 501610"]  1.953192                
Baseline MLR                         Station / Stop["MTA Bus Stop 501655"]  2.197725                
Baseline MLR                         Station / Stop["MTA Bus Stop 501661"]  2.143356                
Baseline MLR                         Station / Stop["MTA Bus Stop 501739"]  2.055004                
Baseline MLR                         Station / Stop["MTA Bus Stop 501929"]  1.583544                
Baseline MLR                         Station / Stop["MTA Bus Stop 502045"]  1.821940                
Baseline MLR                         Station / Stop["MTA Bus Stop 502072"]  2.381299                
Baseline MLR                         Station / Stop["MTA Bus Stop 502145"]  1.959052                
Baseline MLR                         Station / Stop["MTA Bus Stop 502165"]  1.764931                
Baseline MLR                         Station / Stop["MTA Bus Stop 502168"]  1.764420                
Baseline MLR                         Station / Stop["MTA Bus Stop 502261"]  2.483779                
Baseline MLR                         Station / Stop["MTA Bus Stop 502367"]  2.129422                
Baseline MLR                         Station / Stop["MTA Bus Stop 502395"]  2.424497                
Baseline MLR                         Station / Stop["MTA Bus Stop 502559"]  2.162525                
Baseline MLR                         Station / Stop["MTA Bus Stop 502632"]  1.767125                
Baseline MLR                         Station / Stop["MTA Bus Stop 503268"]  1.485707                
Baseline MLR                         Station / Stop["MTA Bus Stop 503310"]  1.812386                
Baseline MLR                         Station / Stop["MTA Bus Stop 503391"]  1.772571                
Baseline MLR                         Station / Stop["MTA Bus Stop 503402"]  2.187246                
Baseline MLR                         Station / Stop["MTA Bus Stop 503490"]  2.068351                
Baseline MLR                         Station / Stop["MTA Bus Stop 503533"]  2.059226                
Baseline MLR                         Station / Stop["MTA Bus Stop 503539"]  1.962612                
Baseline MLR                         Station / Stop["MTA Bus Stop 503543"]  1.817451                
Baseline MLR                         Station / Stop["MTA Bus Stop 503646"]  2.013682                
Baseline MLR                         Station / Stop["MTA Bus Stop 503658"]  1.868561                
Baseline MLR                         Station / Stop["MTA Bus Stop 503734"]  2.400460                
Baseline MLR                         Station / Stop["MTA Bus Stop 503890"]  2.244854                
Baseline MLR                         Station / Stop["MTA Bus Stop 503902"]  1.779110                
Baseline MLR                         Station / Stop["MTA Bus Stop 503911"]  2.149161                
Baseline MLR                         Station / Stop["MTA Bus Stop 504246"]  1.921177                
Baseline MLR                         Station / Stop["MTA Bus Stop 504253"]  1.864043                
Baseline MLR                         Station / Stop["MTA Bus Stop 504298"]  1.959204                
Baseline MLR                         Station / Stop["MTA Bus Stop 504337"]  2.102842                
Baseline MLR                         Station / Stop["MTA Bus Stop 504400"]  2.096614                
Baseline MLR                         Station / Stop["MTA Bus Stop 504401"]  2.290663                
Baseline MLR                         Station / Stop["MTA Bus Stop 504452"]  2.197633                
Baseline MLR                         Station / Stop["MTA Bus Stop 504457"]  1.912880                
Baseline MLR                         Station / Stop["MTA Bus Stop 504500"]  2.051673                
Baseline MLR                         Station / Stop["MTA Bus Stop 504544"]  1.583372                
Baseline MLR                         Station / Stop["MTA Bus Stop 505077"]  1.913690                
Baseline MLR                         Station / Stop["MTA Bus Stop 505085"]  1.675849                
Baseline MLR                         Station / Stop["MTA Bus Stop 505173"]  1.860781                
Baseline MLR                         Station / Stop["MTA Bus Stop 550047"]  2.343936                
Baseline MLR                         Station / Stop["MTA Bus Stop 550074"]  2.194323                
Baseline MLR                         Station / Stop["MTA Bus Stop 550112"]  1.731784                
Baseline MLR                         Station / Stop["MTA Bus Stop 550140"]  2.168806                
Baseline MLR                         Station / Stop["MTA Bus Stop 550178"]  1.861756                
Baseline MLR                         Station / Stop["MTA Bus Stop 550182"]  1.999034                
Baseline MLR                         Station / Stop["MTA Bus Stop 550192"]  1.815440                
Baseline MLR                         Station / Stop["MTA Bus Stop 550194"]  1.675044                
Baseline MLR                         Station / Stop["MTA Bus Stop 550235"]  2.192406                
Baseline MLR                         Station / Stop["MTA Bus Stop 550321"]  2.659706                
Baseline MLR                         Station / Stop["MTA Bus Stop 550431"]  1.907707                
Baseline MLR                         Station / Stop["MTA Bus Stop 550467"]  2.046989                
Baseline MLR                         Station / Stop["MTA Bus Stop 550503"]  1.196925                
Baseline MLR                         Station / Stop["MTA Bus Stop 550522"]  2.000212                
Baseline MLR                         Station / Stop["MTA Bus Stop 550537"]  1.818605                
Baseline MLR                         Station / Stop["MTA Bus Stop 550672"]  1.860776                
Baseline MLR                         Station / Stop["MTA Bus Stop 550943"]  1.911355                
Baseline MLR                         Station / Stop["MTA Bus Stop 550980"]  2.146257                
Baseline MLR                         Station / Stop["MTA Bus Stop 551021"]  1.727458                
Baseline MLR                         Station / Stop["MTA Bus Stop 551023"]  1.919131                
Baseline MLR                         Station / Stop["MTA Bus Stop 551024"]  2.050107                
Baseline MLR                         Station / Stop["MTA Bus Stop 551044"]  1.201014                
Baseline MLR                         Station / Stop["MTA Bus Stop 551073"]  2.015214                
Baseline MLR                         Station / Stop["MTA Bus Stop 551088"]  1.582105                
Baseline MLR                         Station / Stop["MTA Bus Stop 551112"]  1.918783                
Baseline MLR                         Station / Stop["MTA Bus Stop 551212"]  2.298146                
Baseline MLR                         Station / Stop["MTA Bus Stop 551310"]  1.678003                
Baseline MLR                         Station / Stop["MTA Bus Stop 551354"]  1.818020                
Baseline MLR                         Station / Stop["MTA Bus Stop 551548"]  1.528273                
Baseline MLR                         Station / Stop["MTA Bus Stop 551590"]  1.866369                
Baseline MLR                         Station / Stop["MTA Bus Stop 551661"]  1.954891                
Baseline MLR                         Station / Stop["MTA Bus Stop 551692"]  2.339814                
Baseline MLR                         Station / Stop["MTA Bus Stop 551800"]  1.867615                
Baseline MLR                         Station / Stop["MTA Bus Stop 551825"]  1.911522                
Baseline MLR                         Station / Stop["MTA Bus Stop 551916"]  2.244175                
Baseline MLR                         Station / Stop["MTA Bus Stop 552029"]  2.103102                
Baseline MLR                         Station / Stop["MTA Bus Stop 552131"]  1.640197                
Baseline MLR                         Station / Stop["MTA Bus Stop 552190"]  1.733403                
Baseline MLR                         Station / Stop["MTA Bus Stop 552214"]  1.964020                
Baseline MLR                         Station / Stop["MTA Bus Stop 552216"]  2.062911                
Baseline MLR                         Station / Stop["MTA Bus Stop 552231"]  2.489665                
Baseline MLR                         Station / Stop["MTA Bus Stop 552249"]  2.058430                
Baseline MLR                         Station / Stop["MTA Bus Stop 552315"]  2.518845                
Baseline MLR                         Station / Stop["MTA Bus Stop 552326"]  1.810237                
Baseline MLR                         Station / Stop["MTA Bus Stop 552356"]  2.016910                
Baseline MLR                         Station / Stop["MTA Bus Stop 552378"]  1.966294                
Baseline MLR                         Station / Stop["MTA Bus Stop 552380"]  1.829249                
Baseline MLR                         Station / Stop["MTA Bus Stop 552381"]  2.162842                
Baseline MLR                         Station / Stop["MTA Bus Stop 552393"]  2.111302                
Baseline MLR                         Station / Stop["MTA Bus Stop 552484"]  2.062523                
Baseline MLR                         Station / Stop["MTA Bus Stop 552960"]  2.351981                
Baseline MLR                         Station / Stop["MTA Bus Stop 552994"]  1.858488                
Baseline MLR                         Station / Stop["MTA Bus Stop 552995"]  1.676846                
Baseline MLR                         Station / Stop["MTA Bus Stop 553025"]  2.481755                
Baseline MLR                         Station / Stop["MTA Bus Stop 553058"]  2.291898                
Baseline MLR                         Station / Stop["MTA Bus Stop 553218"]  2.529161                
Baseline MLR                         Station / Stop["MTA Bus Stop 553262"]  1.485213                
Baseline MLR                         Station / Stop["MTA Bus Stop 553264"]  1.726274                
Baseline MLR                         Station / Stop["MTA Bus Stop 553295"]  2.695295                
Baseline MLR                         Station / Stop["MTA Bus Stop 553349"]  1.913543                
Baseline MLR                         Station / Stop["MTA Bus Stop 553359"]  1.906231                
Baseline MLR                         Station / Stop["MTA Bus Stop 802104"]  1.680055                
Baseline MLR                         Station / Stop["MTA Bus Stop 903235"]  2.242787                
Baseline MLR                         Station / Stop["MTA Bus Stop 905196"]  1.051460                
Baseline MLR                         Station / Stop["MTA Bus Stop 930032"]  2.292681                
Baseline MLR                                        Time of Day["Evening"]  2.037273                
Baseline MLR                                         Time of Day["Midday"]  2.052956                
Baseline MLR                                        Time of Day["Morning"]  2.068299                
Baseline MLR                                          Time of Day["Night"]  3.233370                
Baseline MLR                                         Day of Week["Monday"]  1.776421                
Baseline MLR                                       Day of Week["Saturday"]  1.858910                
Baseline MLR                                         Day of Week["Sunday"]  1.841915                
Baseline MLR                                       Day of Week["Thursday"]  1.817942                
Baseline MLR                                        Day of Week["Tuesday"]  1.805957                
Baseline MLR                                      Day of Week["Wednesday"]  1.808497                
Baseline MLR                                        Month of Year["March"]  1.417316                
Baseline MLR                                      Month of Year["October"]  1.449864                
Enhanced MLR                                              Passenger Volume 19.644199     High (> 10)
Enhanced MLR                                             Vehicle Frequency 22.234979     High (> 10)
Enhanced MLR                         Station / Stop["MTA Bus Stop 100108"]  2.292335                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100118"]  1.670257                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100232"]  1.739352                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100342"]  2.017732                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100366"]  1.863910                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100368"]  2.334007                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100473"]  1.819853                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100495"]  1.784823                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100506"]  1.837302                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100533"]  1.586584                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100591"]  1.767399                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100613"]  1.623540                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100752"]  2.309837                
Enhanced MLR                         Station / Stop["MTA Bus Stop 100796"]  2.396937                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101034"]  2.499552                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101071"]  1.916970                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101149"]  2.006229                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101275"]  1.558048                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101378"]  2.242972                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101499"]  1.675832                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101759"]  1.825009                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101770"]  2.019261                
Enhanced MLR                         Station / Stop["MTA Bus Stop 101933"]  2.345756                
Enhanced MLR                         Station / Stop["MTA Bus Stop 102145"]  1.692443                
Enhanced MLR                         Station / Stop["MTA Bus Stop 102187"]  1.805378                
Enhanced MLR                         Station / Stop["MTA Bus Stop 102308"]  2.496969                
Enhanced MLR                         Station / Stop["MTA Bus Stop 102666"]  1.816300                
Enhanced MLR                         Station / Stop["MTA Bus Stop 102903"]  2.230404                
Enhanced MLR                         Station / Stop["MTA Bus Stop 102991"]  1.971206                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103000"]  1.638069                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103060"]  2.058141                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103072"]  1.880667                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103172"]  1.589687                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103195"]  1.983733                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103324"]  1.630023                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103490"]  2.166411                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103498"]  1.391594                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103556"]  1.692396                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103599"]  1.782660                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103721"]  2.297535                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103776"]  1.825957                
Enhanced MLR                         Station / Stop["MTA Bus Stop 103787"]  2.106403                
Enhanced MLR                         Station / Stop["MTA Bus Stop 104104"]  2.101946                
Enhanced MLR                         Station / Stop["MTA Bus Stop 104312"]  1.982004                
Enhanced MLR                         Station / Stop["MTA Bus Stop 104492"]  1.609653                
Enhanced MLR                         Station / Stop["MTA Bus Stop 104526"]  2.063794                
Enhanced MLR                         Station / Stop["MTA Bus Stop 104681"]  1.922645                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200129"]  1.971358                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200144"]  1.794569                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200273"]  1.935674                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200278"]  1.502077                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200302"]  2.332051                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200442"]  1.824214                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200714"]  2.256799                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200754"]  1.503581                
Enhanced MLR                         Station / Stop["MTA Bus Stop 200856"]  1.203393                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201053"]  1.687715                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201118"]  2.218163                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201235"]  1.806081                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201272"]  1.649417                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201283"]  1.800252                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201557"]  1.737720                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201574"]  1.637964                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201593"]  2.308347                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201608"]  1.873520                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201611"]  2.016286                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201612"]  2.017636                
Enhanced MLR                         Station / Stop["MTA Bus Stop 201617"]  1.398591                
Enhanced MLR                         Station / Stop["MTA Bus Stop 202048"]  1.830822                
Enhanced MLR                         Station / Stop["MTA Bus Stop 202389"]  1.596530                
Enhanced MLR                         Station / Stop["MTA Bus Stop 202681"]  2.008722                
Enhanced MLR                         Station / Stop["MTA Bus Stop 203382"]  2.145267                
Enhanced MLR                         Station / Stop["MTA Bus Stop 203674"]  1.870303                
Enhanced MLR                         Station / Stop["MTA Bus Stop 203698"]  2.145247                
Enhanced MLR                         Station / Stop["MTA Bus Stop 204074"]  1.736860                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300116"]  1.739300                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300213"]  1.812632                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300220"]  2.476574                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300394"]  1.781839                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300438"]  2.101867                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300455"]  1.905463                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300474"]  1.860493                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300500"]  1.815874                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300532"]  2.124469                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300611"]  2.269896                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300662"]  2.199411                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300690"]  1.886806                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300740"]  1.939813                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300769"]  1.637950                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300809"]  1.910361                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300814"]  2.245921                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300886"]  1.383281                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300890"]  2.106118                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300900"]  1.867304                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300922"]  1.451394                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300978"]  2.148979                
Enhanced MLR                         Station / Stop["MTA Bus Stop 300991"]  1.909854                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301002"]  2.339682                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301148"]  2.003112                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301179"]  2.056120                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301187"]  2.243987                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301586"]  1.537889                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301588"]  1.979809                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301606"]  1.965493                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301620"]  1.954477                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301628"]  1.879023                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301749"]  1.827584                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301791"]  2.444831                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301802"]  2.018492                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301883"]  2.077593                
Enhanced MLR                         Station / Stop["MTA Bus Stop 301933"]  2.144298                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302166"]  1.922033                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302300"]  1.965383                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302312"]  1.579743                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302418"]  1.876107                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302509"]  2.109545                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302514"]  1.961557                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302750"]  1.950430                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302791"]  2.054763                
Enhanced MLR                         Station / Stop["MTA Bus Stop 302890"]  1.800162                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303034"]  2.191041                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303159"]  1.670843                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303172"]  2.335049                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303228"]  1.956309                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303374"]  2.338462                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303539"]  1.782252                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303567"]  1.780623                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303664"]  1.860533                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303686"]  1.954873                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303782"]  2.013148                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303788"]  1.631727                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303871"]  1.841447                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303885"]  2.180615                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303911"]  1.679874                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303929"]  2.250120                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303940"]  1.724198                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303943"]  1.867742                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303959"]  1.722491                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303976"]  1.866808                
Enhanced MLR                         Station / Stop["MTA Bus Stop 303977"]  2.245097                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304005"]  2.196542                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304007"]  2.241767                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304009"]  2.201306                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304402"]  1.820097                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304405"]  2.153730                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304412"]  1.676466                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304649"]  1.861724                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304710"]  1.778457                
Enhanced MLR                         Station / Stop["MTA Bus Stop 304984"]  1.750840                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305015"]  1.935031                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305050"]  1.887875                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305057"]  1.986248                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305060"]  1.786468                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305066"]  1.889637                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305230"]  2.017207                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305312"]  1.773500                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305367"]  1.816802                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305388"]  1.817744                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305610"]  2.031660                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305618"]  1.825641                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305632"]  1.915851                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305677"]  1.909280                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305744"]  1.814195                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305809"]  1.641253                
Enhanced MLR                         Station / Stop["MTA Bus Stop 305991"]  1.692734                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306003"]  1.985043                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306112"]  1.906474                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306160"]  1.969177                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306332"]  2.061686                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306333"]  2.065615                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306344"]  1.818696                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306373"]  1.200740                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306558"]  1.956952                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306665"]  1.833526                
Enhanced MLR                         Station / Stop["MTA Bus Stop 306843"]  1.967527                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307094"]  2.335721                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307114"]  2.064870                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307116"]  2.147923                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307255"]  2.157508                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307486"]  1.975332                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307550"]  1.719660                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307668"]  1.876732                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307680"]  1.721766                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307709"]  1.246695                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307728"]  2.215616                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307819"]  2.074562                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307918"]  1.912853                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307964"]  1.880170                
Enhanced MLR                         Station / Stop["MTA Bus Stop 307983"]  1.999328                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308048"]  1.919967                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308123"]  2.245190                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308229"]  2.289428                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308254"]  1.549892                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308325"]  1.915521                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308334"]  2.490385                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308361"]  1.586548                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308425"]  2.365396                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308443"]  2.052435                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308563"]  1.914272                
Enhanced MLR                         Station / Stop["MTA Bus Stop 308566"]  1.959260                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400110"]  2.326240                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400116"]  2.098843                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400154"]  2.149695                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400230"]  2.053606                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400287"]  2.247419                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400361"]  2.252134                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400364"]  1.551022                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400390"]  1.733504                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400414"]  2.011639                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400419"]  2.010433                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400623"]  2.056695                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400649"]  1.916100                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400771"]  2.200376                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400772"]  2.105459                
Enhanced MLR                         Station / Stop["MTA Bus Stop 400843"]  1.777024                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401031"]  2.059839                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401085"]  2.380568                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401209"]  2.108130                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401252"]  2.270236                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401258"]  1.874797                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401271"]  2.024543                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401286"]  2.018353                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401377"]  1.846257                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401413"]  2.439651                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401492"]  2.007491                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401543"]  1.953248                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401565"]  1.943681                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401624"]  1.859445                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401707"]  2.386743                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401761"]  2.163014                
Enhanced MLR                         Station / Stop["MTA Bus Stop 401877"]  2.057351                
Enhanced MLR                         Station / Stop["MTA Bus Stop 402037"]  1.974184                
Enhanced MLR                         Station / Stop["MTA Bus Stop 402132"]  2.154112                
Enhanced MLR                         Station / Stop["MTA Bus Stop 402551"]  1.715572                
Enhanced MLR                         Station / Stop["MTA Bus Stop 402644"]  2.163445                
Enhanced MLR                         Station / Stop["MTA Bus Stop 402659"]  2.203944                
Enhanced MLR                         Station / Stop["MTA Bus Stop 402760"]  1.675389                
Enhanced MLR                         Station / Stop["MTA Bus Stop 402867"]  1.869253                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403316"]  1.634930                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403417"]  2.036550                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403424"]  2.232197                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403425"]  2.342990                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403526"]  2.023788                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403606"]  2.016956                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403640"]  1.114995                
Enhanced MLR                         Station / Stop["MTA Bus Stop 403995"]  2.151148                
Enhanced MLR                         Station / Stop["MTA Bus Stop 404075"]  2.345595                
Enhanced MLR                         Station / Stop["MTA Bus Stop 404136"]  2.211059                
Enhanced MLR                         Station / Stop["MTA Bus Stop 404184"]  1.820563                
Enhanced MLR                         Station / Stop["MTA Bus Stop 404208"]  1.960673                
Enhanced MLR                         Station / Stop["MTA Bus Stop 404224"]  2.117056                
Enhanced MLR                         Station / Stop["MTA Bus Stop 404244"]  2.333840                
Enhanced MLR                         Station / Stop["MTA Bus Stop 404339"]  1.872591                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405103"]  2.727450                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405337"]  2.159467                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405352"]  1.362876                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405373"]  1.889035                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405393"]  2.429674                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405443"]  1.653078                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405480"]  1.941631                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405562"]  1.628983                
Enhanced MLR                         Station / Stop["MTA Bus Stop 405564"]  2.050909                
Enhanced MLR                         Station / Stop["MTA Bus Stop 450004"]  1.108470                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500118"]  2.214040                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500266"]  2.353490                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500271"]  2.348913                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500368"]  1.886550                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500377"]  2.315173                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500457"]  1.825844                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500465"]  1.982019                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500487"]  2.030350                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500504"]  2.027539                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500509"]  2.839202                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500563"]  2.198772                
Enhanced MLR                         Station / Stop["MTA Bus Stop 500975"]  1.734258                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501005"]  2.001603                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501008"]  2.346677                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501025"]  2.190208                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501033"]  1.914509                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501081"]  2.100619                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501095"]  2.428581                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501154"]  2.061299                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501286"]  1.986286                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501324"]  1.716427                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501335"]  2.051870                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501343"]  1.833643                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501361"]  2.347916                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501364"]  2.411032                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501373"]  1.839195                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501389"]  2.596216                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501427"]  1.623285                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501475"]  1.675799                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501610"]  1.968225                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501655"]  2.237861                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501661"]  2.151345                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501739"]  2.058397                
Enhanced MLR                         Station / Stop["MTA Bus Stop 501929"]  1.589215                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502045"]  1.828090                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502072"]  2.384231                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502145"]  1.983058                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502165"]  1.767288                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502168"]  1.765365                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502261"]  2.506201                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502367"]  2.150328                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502395"]  2.427278                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502559"]  2.173298                
Enhanced MLR                         Station / Stop["MTA Bus Stop 502632"]  1.768814                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503268"]  1.492102                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503310"]  1.815613                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503391"]  1.776937                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503402"]  2.189518                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503490"]  2.105857                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503533"]  2.077515                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503539"]  1.968543                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503543"]  1.823815                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503646"]  2.018993                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503658"]  1.872835                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503734"]  2.411636                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503890"]  2.249161                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503902"]  1.793969                
Enhanced MLR                         Station / Stop["MTA Bus Stop 503911"]  2.156110                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504246"]  1.926906                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504253"]  1.866867                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504298"]  1.960123                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504337"]  2.109594                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504400"]  2.099565                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504401"]  2.292819                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504452"]  2.201171                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504457"]  1.916628                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504500"]  2.056358                
Enhanced MLR                         Station / Stop["MTA Bus Stop 504544"]  1.587497                
Enhanced MLR                         Station / Stop["MTA Bus Stop 505077"]  1.919153                
Enhanced MLR                         Station / Stop["MTA Bus Stop 505085"]  1.679427                
Enhanced MLR                         Station / Stop["MTA Bus Stop 505173"]  1.867458                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550047"]  2.351384                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550074"]  2.198229                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550112"]  1.744089                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550140"]  2.184672                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550178"]  1.863716                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550182"]  2.000738                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550192"]  1.817030                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550194"]  1.676869                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550235"]  2.195521                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550321"]  2.663587                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550431"]  1.910304                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550467"]  2.051421                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550503"]  1.201525                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550522"]  2.001867                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550537"]  1.822750                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550672"]  1.863701                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550943"]  1.915007                
Enhanced MLR                         Station / Stop["MTA Bus Stop 550980"]  2.151636                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551021"]  1.731611                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551023"]  1.931628                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551024"]  2.052397                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551044"]  1.216427                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551073"]  2.021425                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551088"]  1.587750                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551112"]  1.923966                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551212"]  2.306155                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551310"]  1.680876                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551354"]  1.822392                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551548"]  1.530419                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551590"]  1.870613                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551661"]  1.957045                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551692"]  2.341872                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551800"]  1.872046                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551825"]  1.914434                
Enhanced MLR                         Station / Stop["MTA Bus Stop 551916"]  2.245828                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552029"]  2.106576                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552131"]  1.658602                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552190"]  1.747545                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552214"]  1.969778                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552216"]  2.068323                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552231"]  2.497744                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552249"]  2.065577                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552315"]  2.523968                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552326"]  1.811950                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552356"]  2.025904                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552378"]  1.975873                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552380"]  1.839574                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552381"]  2.173886                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552393"]  2.121249                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552484"]  2.070693                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552960"]  2.363238                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552994"]  1.863158                
Enhanced MLR                         Station / Stop["MTA Bus Stop 552995"]  1.680992                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553025"]  2.489255                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553058"]  2.302973                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553218"]  2.538406                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553262"]  1.488945                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553264"]  1.733764                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553295"]  2.733567                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553349"]  1.918008                
Enhanced MLR                         Station / Stop["MTA Bus Stop 553359"]  1.909398                
Enhanced MLR                         Station / Stop["MTA Bus Stop 802104"]  1.685598                
Enhanced MLR                         Station / Stop["MTA Bus Stop 903235"]  2.244981                
Enhanced MLR                         Station / Stop["MTA Bus Stop 905196"]  1.059042                
Enhanced MLR                         Station / Stop["MTA Bus Stop 930032"]  2.297052                
Enhanced MLR                                        Time of Day["Evening"]  2.768424                
Enhanced MLR                                         Time of Day["Midday"]  2.885368                
Enhanced MLR                                        Time of Day["Morning"]  2.911602                
Enhanced MLR                                          Time of Day["Night"] 10.244566     High (> 10)
Enhanced MLR                                         Day of Week["Monday"]  1.782246                
Enhanced MLR                                       Day of Week["Saturday"]  1.868971                
Enhanced MLR                                         Day of Week["Sunday"]  1.868150                
Enhanced MLR                                       Day of Week["Thursday"]  1.820645                
Enhanced MLR                                        Day of Week["Tuesday"]  1.809654                
Enhanced MLR                                      Day of Week["Wednesday"]  1.812316                
Enhanced MLR                                        Month of Year["March"]  1.421681                
Enhanced MLR                                      Month of Year["October"]  1.455924                
Enhanced MLR                          Passenger Volume × Vehicle Frequency 14.920548     High (> 10)
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Evening"]  6.706871 Moderate (5–10)
Enhanced MLR  Passenger Volume × Vehicle Frequency × Time of Day["Midday"]  6.407033 Moderate (5–10)
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Morning"]  7.845545 Moderate (5–10)
Enhanced MLR   Passenger Volume × Vehicle Frequency × Time of Day["Night"]  4.354648                
Enhanced MLR                     Passenger Volume × Time of Day["Evening"]  6.003374 Moderate (5–10)
Enhanced MLR                      Passenger Volume × Time of Day["Midday"]  6.006000 Moderate (5–10)
Enhanced MLR                     Passenger Volume × Time of Day["Morning"]  6.987881 Moderate (5–10)
Enhanced MLR                       Passenger Volume × Time of Day["Night"] 12.113286     High (> 10)
Enhanced MLR                    Vehicle Frequency × Time of Day["Evening"]  7.059782 Moderate (5–10)
Enhanced MLR                     Vehicle Frequency × Time of Day["Midday"]  6.962353 Moderate (5–10)
Enhanced MLR                    Vehicle Frequency × Time of Day["Morning"]  8.403382 Moderate (5–10)
Enhanced MLR                      Vehicle Frequency × Time of Day["Night"]  8.652980 Moderate (5–10)
```

- OLS coefficients with classical standard errors, t statistics, two-sided p-values, and 95% confidence intervals (valid under the usual OLS assumptions of independent, constant-variance errors):

```text
       Model                                                          Term         Type  Added for Hierarchy  Coefficient  Std. Error  t Statistic       p-value  95% CI Lower  95% CI Upper
Baseline MLR                                                     Intercept    intercept                False    20.444787    0.734630    27.830037 2.175539e-162     19.004708     21.884865
Baseline MLR                                              Passenger Volume  main effect                False     0.001288    0.000282     4.572389  4.898387e-06      0.000736      0.001840
Baseline MLR                                             Vehicle Frequency  main effect                False    -1.209326    0.021776   -55.535102  0.000000e+00     -1.252013     -1.166640
Baseline MLR                         Station / Stop["MTA Bus Stop 100108"]  main effect                False    -0.885537    0.938568    -0.943498  3.454562e-01     -2.725391      0.954316
Baseline MLR                         Station / Stop["MTA Bus Stop 100118"]  main effect                False    -1.062338    1.111839    -0.955478  3.393663e-01     -3.241850      1.117174
Baseline MLR                         Station / Stop["MTA Bus Stop 100232"]  main effect                False    -3.812704    1.093675    -3.486141  4.928167e-04     -5.956609     -1.668799
Baseline MLR                         Station / Stop["MTA Bus Stop 100342"]  main effect                False    -6.366023    0.997522    -6.381835  1.852646e-10     -8.321443     -4.410603
Baseline MLR                         Station / Stop["MTA Bus Stop 100366"]  main effect                False    -5.825864    1.036304    -5.621773  1.957164e-08     -7.857306     -3.794422
Baseline MLR                         Station / Stop["MTA Bus Stop 100368"]  main effect                False     0.235182    0.930626     0.252714  8.004962e-01     -1.589102      2.059466
Baseline MLR                         Station / Stop["MTA Bus Stop 100473"]  main effect                False     1.852451    1.052273     1.760428  7.837560e-02     -0.210296      3.915197
Baseline MLR                         Station / Stop["MTA Bus Stop 100495"]  main effect                False    -1.954813    1.073506    -1.820962  6.865196e-02     -4.059182      0.149555
Baseline MLR                         Station / Stop["MTA Bus Stop 100506"]  main effect                False    -4.118948    1.056416    -3.898984  9.742993e-05     -6.189815     -2.048081
Baseline MLR                         Station / Stop["MTA Bus Stop 100533"]  main effect                False    -4.422324    1.169189    -3.782387  1.565256e-04     -6.714257     -2.130391
Baseline MLR                         Station / Stop["MTA Bus Stop 100591"]  main effect                False    -2.200886    1.070210    -2.056500  3.976851e-02     -4.298793     -0.102979
Baseline MLR                         Station / Stop["MTA Bus Stop 100613"]  main effect                False    -3.242201    1.137634    -2.849950  4.384390e-03     -5.472279     -1.012123
Baseline MLR                         Station / Stop["MTA Bus Stop 100752"]  main effect                False    -4.062280    0.940890    -4.317486  1.598231e-05     -5.906685     -2.217875
Baseline MLR                         Station / Stop["MTA Bus Stop 100796"]  main effect                False    -1.162921    0.924832    -1.257441  2.086327e-01     -2.975848      0.650005
Baseline MLR                         Station / Stop["MTA Bus Stop 101034"]  main effect                False    -4.731861    0.913849    -5.177946  2.301073e-07     -6.523259     -2.940464
Baseline MLR                         Station / Stop["MTA Bus Stop 101071"]  main effect                False    -5.887526    1.022585    -5.757492  8.870246e-09     -7.892076     -3.882976
Baseline MLR                         Station / Stop["MTA Bus Stop 101149"]  main effect                False    -0.433796    0.995315    -0.435837  6.629672e-01     -2.384889      1.517298
Baseline MLR                         Station / Stop["MTA Bus Stop 101275"]  main effect                False    -1.980066    1.207764    -1.639448  1.011614e-01     -4.347618      0.387485
Baseline MLR                         Station / Stop["MTA Bus Stop 101378"]  main effect                False    -4.263540    0.946205    -4.505936  6.707137e-06     -6.118365     -2.408716
Baseline MLR                         Station / Stop["MTA Bus Stop 101499"]  main effect                False    -5.979072    1.113507    -5.369585  8.125612e-08     -8.161854     -3.796290
Baseline MLR                         Station / Stop["MTA Bus Stop 101759"]  main effect                False    -1.214301    1.054063    -1.152020  2.493493e-01     -3.280557      0.851954
Baseline MLR                         Station / Stop["MTA Bus Stop 101770"]  main effect                False    -0.012197    0.997938    -0.012222  9.902487e-01     -1.968432      1.944038
Baseline MLR                         Station / Stop["MTA Bus Stop 101933"]  main effect                False    -0.907124    0.932115    -0.973189  3.304906e-01     -2.734328      0.920080
Baseline MLR                         Station / Stop["MTA Bus Stop 102145"]  main effect                False    -2.722462    1.117353    -2.436529  1.485184e-02     -4.912783     -0.532141
Baseline MLR                         Station / Stop["MTA Bus Stop 102187"]  main effect                False    -1.170552    1.076499    -1.087369  2.769084e-01     -3.280789      0.939685
Baseline MLR                         Station / Stop["MTA Bus Stop 102308"]  main effect                False    -5.007207    0.913434    -5.481737  4.347050e-08     -6.797792     -3.216623
Baseline MLR                         Station / Stop["MTA Bus Stop 102666"]  main effect                False    -1.448312    1.052536    -1.376021  1.688557e-01     -3.511574      0.614950
Baseline MLR                         Station / Stop["MTA Bus Stop 102903"]  main effect                False    -5.284248    0.959708    -5.506100  3.788666e-08     -7.165541     -3.402955
Baseline MLR                         Station / Stop["MTA Bus Stop 102991"]  main effect                False    -5.733927    1.009616    -5.679314  1.402327e-08     -7.713054     -3.754800
Baseline MLR                         Station / Stop["MTA Bus Stop 103000"]  main effect                False    -4.969616    1.141496    -4.353600  1.356783e-05     -7.207264     -2.731968
Baseline MLR                         Station / Stop["MTA Bus Stop 103060"]  main effect                False    -2.668322    0.984840    -2.709396  6.755716e-03     -4.598882     -0.737763
Baseline MLR                         Station / Stop["MTA Bus Stop 103072"]  main effect                False    -5.180808    1.039753    -4.982728  6.408091e-07     -7.219012     -3.142603
Baseline MLR                         Station / Stop["MTA Bus Stop 103172"]  main effect                False    -3.791574    1.169615    -3.241728  1.193206e-03     -6.084344     -1.498805
Baseline MLR                         Station / Stop["MTA Bus Stop 103195"]  main effect                False    -3.443830    1.011938    -3.403201  6.694570e-04     -5.427509     -1.460151
Baseline MLR                         Station / Stop["MTA Bus Stop 103324"]  main effect                False    -6.203049    1.139976    -5.441388  5.451743e-08     -8.437717     -3.968382
Baseline MLR                         Station / Stop["MTA Bus Stop 103490"]  main effect                False     4.750200    0.966605     4.914316  9.096062e-07      2.855388      6.645013
Baseline MLR                         Station / Stop["MTA Bus Stop 103498"]  main effect                False    -5.641164    1.341953    -4.203698  2.656040e-05     -8.271762     -3.010565
Baseline MLR                         Station / Stop["MTA Bus Stop 103556"]  main effect                False    -2.661173    1.116992    -2.382447  1.722251e-02     -4.850786     -0.471560
Baseline MLR                         Station / Stop["MTA Bus Stop 103599"]  main effect                False    -4.360602    1.073362    -4.062565  4.902568e-05     -6.464689     -2.256516
Baseline MLR                         Station / Stop["MTA Bus Stop 103721"]  main effect                False     0.601961    0.938974     0.641084  5.214877e-01     -1.238688      2.442609
Baseline MLR                         Station / Stop["MTA Bus Stop 103776"]  main effect                False    -3.187280    1.054086    -3.023738  2.505075e-03     -5.253580     -1.120979
Baseline MLR                         Station / Stop["MTA Bus Stop 103787"]  main effect                False    -5.360261    0.974357    -5.501330  3.892204e-08     -7.270270     -3.450251
Baseline MLR                         Station / Stop["MTA Bus Stop 104104"]  main effect                False    -4.280774    0.973659    -4.396586  1.114662e-05     -6.189414     -2.372133
Baseline MLR                         Station / Stop["MTA Bus Stop 104312"]  main effect                False     2.766169    1.011129     2.735723  6.238810e-03      0.784076      4.748262
Baseline MLR                         Station / Stop["MTA Bus Stop 104492"]  main effect                False    -2.059106    1.173082    -1.755296  7.924900e-02     -4.358670      0.240459
Baseline MLR                         Station / Stop["MTA Bus Stop 104526"]  main effect                False    -6.691248    0.986031    -6.786041  1.239316e-11     -8.624142     -4.758354
Baseline MLR                         Station / Stop["MTA Bus Stop 104681"]  main effect                False    -5.947252    1.023997    -5.807879  6.582346e-09     -7.954570     -3.939934
Baseline MLR                         Station / Stop["MTA Bus Stop 200129"]  main effect                False    -4.348611    1.010249    -4.304496  1.694699e-05     -6.328978     -2.368245
Baseline MLR                         Station / Stop["MTA Bus Stop 200144"]  main effect                False    -3.937367    1.074324    -3.664972  2.490540e-04     -6.043340     -1.831395
Baseline MLR                         Station / Stop["MTA Bus Stop 200273"]  main effect                False    -2.421608    1.025535    -2.361312  1.823555e-02     -4.431941     -0.411275
Baseline MLR                         Station / Stop["MTA Bus Stop 200278"]  main effect                False     0.412131    1.244739     0.331098  7.405794e-01     -2.027902      2.852163
Baseline MLR                         Station / Stop["MTA Bus Stop 200302"]  main effect                False    -3.331587    0.943827    -3.529872  4.182252e-04     -5.181748     -1.481426
Baseline MLR                         Station / Stop["MTA Bus Stop 200442"]  main effect                False     2.986744    1.053871     2.834070  4.608064e-03      0.920865      5.052623
Baseline MLR                         Station / Stop["MTA Bus Stop 200714"]  main effect                False    -4.649734    0.948476    -4.902322  9.667702e-07     -6.509009     -2.790459
Baseline MLR                         Station / Stop["MTA Bus Stop 200754"]  main effect                False    -0.893007    1.242954    -0.718455  4.724989e-01     -3.329541      1.543528
Baseline MLR                         Station / Stop["MTA Bus Stop 200856"]  main effect                False    -2.238421    1.761947    -1.270425  2.039724e-01     -5.692326      1.215483
Baseline MLR                         Station / Stop["MTA Bus Stop 201053"]  main effect                False    -3.540467    1.115889    -3.172778  1.515905e-03     -5.727918     -1.353016
Baseline MLR                         Station / Stop["MTA Bus Stop 201118"]  main effect                False    -3.236106    0.957901    -3.378331  7.329425e-04     -5.113857     -1.358356
Baseline MLR                         Station / Stop["MTA Bus Stop 201235"]  main effect                False    -2.031914    1.076795    -1.887002  5.919824e-02     -4.142730      0.078902
Baseline MLR                         Station / Stop["MTA Bus Stop 201272"]  main effect                False    -2.384535    1.143400    -2.085477  3.705936e-02     -4.625916     -0.143154
Baseline MLR                         Station / Stop["MTA Bus Stop 201283"]  main effect                False    -2.330956    1.076676    -2.164956  3.042215e-02     -4.441539     -0.220373
Baseline MLR                         Station / Stop["MTA Bus Stop 201557"]  main effect                False    -3.938619    1.093589    -3.601553  3.183443e-04     -6.082356     -1.794882
Baseline MLR                         Station / Stop["MTA Bus Stop 201574"]  main effect                False    -1.933904    1.141003    -1.694916  9.013237e-02     -4.170585      0.302777
Baseline MLR                         Station / Stop["MTA Bus Stop 201593"]  main effect                False    -2.030928    0.940170    -2.160171  3.079064e-02     -3.873922     -0.187935
Baseline MLR                         Station / Stop["MTA Bus Stop 201608"]  main effect                False     0.573684    1.036958     0.553238  5.801170e-01     -1.459041      2.606409
Baseline MLR                         Station / Stop["MTA Bus Stop 201611"]  main effect                False     0.195685    0.997230     0.196229  8.444365e-01     -1.759161      2.150531
Baseline MLR                         Station / Stop["MTA Bus Stop 201612"]  main effect                False     0.524085    0.997603     0.525344  5.993592e-01     -1.431493      2.479663
Baseline MLR                         Station / Stop["MTA Bus Stop 201617"]  main effect                False    -1.550074    1.343648    -1.153631  2.486878e-01     -4.183996      1.083848
Baseline MLR                         Station / Stop["MTA Bus Stop 202048"]  main effect                False    -3.543033    1.054879    -3.358710  7.869306e-04     -5.610889     -1.475178
Baseline MLR                         Station / Stop["MTA Bus Stop 202389"]  main effect                False    -2.918014    1.171405    -2.491038  1.275825e-02     -5.214292     -0.621737
Baseline MLR                         Station / Stop["MTA Bus Stop 202681"]  main effect                False     4.015497    0.995012     4.035627  5.499194e-05      2.064998      5.965996
Baseline MLR                         Station / Stop["MTA Bus Stop 203382"]  main effect                False    -3.349751    0.979733    -3.419046  6.317198e-04     -5.270298     -1.429203
Baseline MLR                         Station / Stop["MTA Bus Stop 203674"]  main effect                False     1.610024    1.037455     1.551897  1.207285e-01     -0.423675      3.643724
Baseline MLR                         Station / Stop["MTA Bus Stop 203698"]  main effect                False    -0.985710    0.962928    -1.023659  3.060288e-01     -2.873315      0.901895
Baseline MLR                         Station / Stop["MTA Bus Stop 204074"]  main effect                False    -3.233044    1.092925    -2.958156  3.104407e-03     -5.375480     -1.090607
Baseline MLR                         Station / Stop["MTA Bus Stop 300116"]  main effect                False    -4.325146    1.093948    -3.953703  7.765051e-05     -6.469587     -2.180705
Baseline MLR                         Station / Stop["MTA Bus Stop 300213"]  main effect                False    -5.019062    1.051854    -4.771632  1.861560e-06     -7.080988     -2.957136
Baseline MLR                         Station / Stop["MTA Bus Stop 300220"]  main effect                False    -5.188533    0.911111    -5.694730  1.281821e-08     -6.974563     -3.402503
Baseline MLR                         Station / Stop["MTA Bus Stop 300394"]  main effect                False    -1.530061    1.073396    -1.425439  1.540714e-01     -3.634214      0.574092
Baseline MLR                         Station / Stop["MTA Bus Stop 300438"]  main effect                False    -6.486306    0.973531    -6.662659  2.877180e-11     -8.394696     -4.577916
Baseline MLR                         Station / Stop["MTA Bus Stop 300455"]  main effect                False    -1.743896    1.020080    -1.709568  8.738660e-02     -3.743535      0.255742
Baseline MLR                         Station / Stop["MTA Bus Stop 300474"]  main effect                False    -2.783484    1.035142    -2.688986  7.182605e-03     -4.812649     -0.754318
Baseline MLR                         Station / Stop["MTA Bus Stop 300500"]  main effect                False    -5.118529    1.052759    -4.862017  1.185324e-06     -7.182228     -3.054831
Baseline MLR                         Station / Stop["MTA Bus Stop 300532"]  main effect                False     1.443749    0.974720     1.481193  1.385966e-01     -0.466973      3.354471
Baseline MLR                         Station / Stop["MTA Bus Stop 300611"]  main effect                False     0.084348    0.948462     0.088931  9.291392e-01     -1.774901      1.943596
Baseline MLR                         Station / Stop["MTA Bus Stop 300662"]  main effect                False    -3.111342    0.954039    -3.261231  1.114196e-03     -4.981522     -1.241161
Baseline MLR                         Station / Stop["MTA Bus Stop 300690"]  main effect                False    -1.174585    1.039797    -1.129629  2.586681e-01     -3.212875      0.863704
Baseline MLR                         Station / Stop["MTA Bus Stop 300740"]  main effect                False    -3.142814    1.026056    -3.063004  2.198956e-03     -5.154168     -1.131460
Baseline MLR                         Station / Stop["MTA Bus Stop 300769"]  main effect                False    -3.630177    1.140870    -3.181938  1.468832e-03     -5.866597     -1.393756
Baseline MLR                         Station / Stop["MTA Bus Stop 300809"]  main effect                False    -5.179855    1.021031    -5.073161  4.005438e-07     -7.181359     -3.178352
Baseline MLR                         Station / Stop["MTA Bus Stop 300814"]  main effect                False    -3.939761    0.947021    -4.160164  3.215276e-05     -5.796183     -2.083339
Baseline MLR                         Station / Stop["MTA Bus Stop 300886"]  main effect                False    -5.779974    1.338569    -4.318026  1.594336e-05     -8.403939     -3.156009
Baseline MLR                         Station / Stop["MTA Bus Stop 300890"]  main effect                False    -5.644694    0.974667    -5.791408  7.258518e-09     -7.555310     -3.734077
Baseline MLR                         Station / Stop["MTA Bus Stop 300900"]  main effect                False    -4.897955    1.037359    -4.721563  2.382394e-06     -6.931465     -2.864445
Baseline MLR                         Station / Stop["MTA Bus Stop 300922"]  main effect                False     0.269506    1.288620     0.209143  8.343424e-01     -2.256547      2.795558
Baseline MLR                         Station / Stop["MTA Bus Stop 300978"]  main effect                False    -6.438091    0.964264    -6.676693  2.616271e-11     -8.328315     -4.547868
Baseline MLR                         Station / Stop["MTA Bus Stop 300991"]  main effect                False    -6.063561    1.021260    -5.937334  3.024582e-09     -8.065513     -4.061609
Baseline MLR                         Station / Stop["MTA Bus Stop 301002"]  main effect                False    -5.141300    0.931582    -5.518891  3.524042e-08     -6.967458     -3.315141
Baseline MLR                         Station / Stop["MTA Bus Stop 301148"]  main effect                False    -5.053845    0.994845    -5.080032  3.863711e-07     -7.004017     -3.103673
Baseline MLR                         Station / Stop["MTA Bus Stop 301179"]  main effect                False    -3.616606    0.984706    -3.672778  2.415790e-04     -5.546903     -1.686310
Baseline MLR                         Station / Stop["MTA Bus Stop 301187"]  main effect                False    -4.719219    0.946591    -4.985487  6.317594e-07     -6.574800     -2.863638
Baseline MLR                         Station / Stop["MTA Bus Stop 301586"]  main effect                False    -2.594183    1.202200    -2.157863  3.096979e-02     -4.950829     -0.237538
Baseline MLR                         Station / Stop["MTA Bus Stop 301588"]  main effect                False    -3.190182    1.011846    -3.152835  1.623234e-03     -5.173680     -1.206685
Baseline MLR                         Station / Stop["MTA Bus Stop 301606"]  main effect                False    -1.840081    1.008483    -1.824603  6.810034e-02     -3.816988      0.136825
Baseline MLR                         Station / Stop["MTA Bus Stop 301620"]  main effect                False     0.616120    1.006674     0.612035  5.405330e-01     -1.357241      2.589480
Baseline MLR                         Station / Stop["MTA Bus Stop 301628"]  main effect                False    -1.992942    1.038074    -1.919846  5.491482e-02     -4.027855      0.041970
Baseline MLR                         Station / Stop["MTA Bus Stop 301749"]  main effect                False     1.006754    1.053630     0.955510  3.393503e-01     -1.058652      3.072160
Baseline MLR                         Station / Stop["MTA Bus Stop 301791"]  main effect                False    -5.568142    0.919466    -6.055847  1.463389e-09     -7.370549     -3.765736
Baseline MLR                         Station / Stop["MTA Bus Stop 301802"]  main effect                False    -4.408621    0.997754    -4.418543  1.007494e-05     -6.364496     -2.452746
Baseline MLR                         Station / Stop["MTA Bus Stop 301883"]  main effect                False    -3.065355    0.988092    -3.102296  1.927309e-03     -5.002289     -1.128421
Baseline MLR                         Station / Stop["MTA Bus Stop 301933"]  main effect                False    -3.740747    0.962974    -3.884580  1.033787e-04     -5.628442     -1.853053
Baseline MLR                         Station / Stop["MTA Bus Stop 302166"]  main effect                False    -2.948296    1.023371    -2.880965  3.975712e-03     -4.954387     -0.942206
Baseline MLR                         Station / Stop["MTA Bus Stop 302300"]  main effect                False    -4.422136    1.009291    -4.381430  1.194893e-05     -6.400625     -2.443647
Baseline MLR                         Station / Stop["MTA Bus Stop 302312"]  main effect                False    -0.431095    1.168002    -0.369088  7.120728e-01     -2.720702      1.858512
Baseline MLR                         Station / Stop["MTA Bus Stop 302418"]  main effect                False    -2.698505    1.038724    -2.597904  9.397591e-03     -4.734692     -0.662319
Baseline MLR                         Station / Stop["MTA Bus Stop 302509"]  main effect                False    -3.045655    0.975046    -3.123603  1.793245e-03     -4.957015     -1.134296
Baseline MLR                         Station / Stop["MTA Bus Stop 302514"]  main effect                False    -5.168846    1.008250    -5.126551  3.023915e-07     -7.145295     -3.192397
Baseline MLR                         Station / Stop["MTA Bus Stop 302750"]  main effect                False    -3.184320    1.005987    -3.165369  1.554990e-03     -5.156332     -1.212307
Baseline MLR                         Station / Stop["MTA Bus Stop 302791"]  main effect                False    -1.348273    0.983783    -1.370499  1.705719e-01     -3.276759      0.580214
Baseline MLR                         Station / Stop["MTA Bus Stop 302890"]  main effect                False    -0.877257    1.075198    -0.815902  4.145817e-01     -2.984943      1.230430
Baseline MLR                         Station / Stop["MTA Bus Stop 303034"]  main effect                False    -3.052904    0.953684    -3.201168  1.374358e-03     -4.922389     -1.183419
Baseline MLR                         Station / Stop["MTA Bus Stop 303159"]  main effect                False    -5.306667    1.112656    -4.769369  1.882528e-06     -7.487781     -3.125553
Baseline MLR                         Station / Stop["MTA Bus Stop 303172"]  main effect                False    -5.039659    0.930730    -5.414735  6.325887e-08     -6.864148     -3.215169
Baseline MLR                         Station / Stop["MTA Bus Stop 303228"]  main effect                False    -4.491143    1.006811    -4.460761  8.284649e-06     -6.464772     -2.517515
Baseline MLR                         Station / Stop["MTA Bus Stop 303374"]  main effect                False    -5.608473    0.931498    -6.020916  1.815110e-09     -7.434468     -3.782479
Baseline MLR                         Station / Stop["MTA Bus Stop 303539"]  main effect                False    -3.097686    1.073359    -2.885975  3.913045e-03     -5.201765     -0.993606
Baseline MLR                         Station / Stop["MTA Bus Stop 303567"]  main effect                False    -3.251465    1.072854    -3.030667  2.448368e-03     -5.354556     -1.148373
Baseline MLR                         Station / Stop["MTA Bus Stop 303664"]  main effect                False    -5.483055    1.035558    -5.294784  1.224989e-07     -7.513035     -3.453075
Baseline MLR                         Station / Stop["MTA Bus Stop 303686"]  main effect                False    -4.899012    1.007304    -4.863491  1.176551e-06     -6.873606     -2.924418
Baseline MLR                         Station / Stop["MTA Bus Stop 303782"]  main effect                False    -2.759891    0.996732    -2.768940  5.637561e-03     -4.713761     -0.806020
Baseline MLR                         Station / Stop["MTA Bus Stop 303788"]  main effect                False    -1.436430    1.140307    -1.259687  2.078209e-01     -3.671746      0.798887
Baseline MLR                         Station / Stop["MTA Bus Stop 303871"]  main effect                False    -1.991443    1.056309    -1.885284  5.942965e-02     -4.062102      0.079215
Baseline MLR                         Station / Stop["MTA Bus Stop 303885"]  main effect                False    -0.854719    0.968358    -0.882648  3.774544e-01     -2.752969      1.043530
Baseline MLR                         Station / Stop["MTA Bus Stop 303911"]  main effect                False    -3.098015    1.115295    -2.777755  5.487031e-03     -5.284301     -0.911729
Baseline MLR                         Station / Stop["MTA Bus Stop 303929"]  main effect                False    -4.146390    0.947943    -4.374093  1.235683e-05     -6.004620     -2.288160
Baseline MLR                         Station / Stop["MTA Bus Stop 303940"]  main effect                False    -6.416074    1.091768    -5.876774  4.360361e-09     -8.556241     -4.275906
Baseline MLR                         Station / Stop["MTA Bus Stop 303943"]  main effect                False    -4.908578    1.037008    -4.733404  2.247870e-06     -6.941401     -2.875755
Baseline MLR                         Station / Stop["MTA Bus Stop 303959"]  main effect                False    -3.037027    1.090977    -2.783768  5.386450e-03     -5.175644     -0.898410
Baseline MLR                         Station / Stop["MTA Bus Stop 303976"]  main effect                False    -3.008377    1.037031    -2.900952  3.731001e-03     -5.041244     -0.975509
Baseline MLR                         Station / Stop["MTA Bus Stop 303977"]  main effect                False    -5.565757    0.946955    -5.877532  4.340538e-09     -7.422050     -3.709463
Baseline MLR                         Station / Stop["MTA Bus Stop 304005"]  main effect                False    -2.638421    0.954887    -2.763073  5.739804e-03     -4.510263     -0.766579
Baseline MLR                         Station / Stop["MTA Bus Stop 304007"]  main effect                False    -2.717467    0.946247    -2.871837  4.092245e-03     -4.572372     -0.862561
Baseline MLR                         Station / Stop["MTA Bus Stop 304009"]  main effect                False    -3.625211    0.955884    -3.792522  1.502833e-04     -5.499008     -1.751414
Baseline MLR                         Station / Stop["MTA Bus Stop 304402"]  main effect                False    -5.649551    1.053359    -5.363366  8.409428e-08     -7.714426     -3.584676
Baseline MLR                         Station / Stop["MTA Bus Stop 304405"]  main effect                False    -5.177712    0.964930    -5.365896  8.292863e-08     -7.069242     -3.286183
Baseline MLR                         Station / Stop["MTA Bus Stop 304412"]  main effect                False    -4.772342    1.113900    -4.284352  1.855350e-05     -6.955895     -2.588789
Baseline MLR                         Station / Stop["MTA Bus Stop 304649"]  main effect                False    -0.275076    1.035693    -0.265596  7.905572e-01     -2.305321      1.755168
Baseline MLR                         Station / Stop["MTA Bus Stop 304710"]  main effect                False    -1.686851    1.072832    -1.572335  1.159145e-01     -3.789898      0.416196
Baseline MLR                         Station / Stop["MTA Bus Stop 304984"]  main effect                False    -2.663522    1.095911    -2.430419  1.510439e-02     -4.811811     -0.515234
Baseline MLR                         Station / Stop["MTA Bus Stop 305015"]  main effect                False    -2.740683    1.025596    -2.672282  7.549841e-03     -4.751136     -0.730230
Baseline MLR                         Station / Stop["MTA Bus Stop 305050"]  main effect                False    -3.618953    1.040225    -3.479010  5.060961e-04     -5.658081     -1.579824
Baseline MLR                         Station / Stop["MTA Bus Stop 305057"]  main effect                False    -3.394021    1.012732    -3.351353  8.081075e-04     -5.379255     -1.408787
Baseline MLR                         Station / Stop["MTA Bus Stop 305060"]  main effect                False    -2.791793    1.072748    -2.602468  9.273538e-03     -4.894676     -0.688910
Baseline MLR                         Station / Stop["MTA Bus Stop 305066"]  main effect                False    -2.847266    1.040735    -2.735823  6.236912e-03     -4.887394     -0.807138
Baseline MLR                         Station / Stop["MTA Bus Stop 305230"]  main effect                False    -3.984575    0.997066    -3.996298  6.494994e-05     -5.939101     -2.030048
Baseline MLR                         Station / Stop["MTA Bus Stop 305312"]  main effect                False    -4.119653    1.071449    -3.844937  1.215698e-04     -6.219990     -2.019317
Baseline MLR                         Station / Stop["MTA Bus Stop 305367"]  main effect                False    -4.098139    1.052892    -3.892268  1.001621e-04     -6.162099     -2.034179
Baseline MLR                         Station / Stop["MTA Bus Stop 305388"]  main effect                False    -3.549298    1.052778    -3.371365  7.517024e-04     -5.613034     -1.485563
Baseline MLR                         Station / Stop["MTA Bus Stop 305610"]  main effect                False    -3.041888    0.999856    -3.042325  2.355610e-03     -5.001883     -1.081893
Baseline MLR                         Station / Stop["MTA Bus Stop 305618"]  main effect                False    -3.520223    1.054786    -3.337381  8.497870e-04     -5.587896     -1.452551
Baseline MLR                         Station / Stop["MTA Bus Stop 305632"]  main effect                False    -0.782452    1.021969    -0.765632  4.439193e-01     -2.785795      1.220891
Baseline MLR                         Station / Stop["MTA Bus Stop 305677"]  main effect                False    -1.399661    1.020582    -1.371435  1.702801e-01     -3.400284      0.600962
Baseline MLR                         Station / Stop["MTA Bus Stop 305744"]  main effect                False    -4.095312    1.051857    -3.893412  9.969191e-05     -6.157243     -2.033381
Baseline MLR                         Station / Stop["MTA Bus Stop 305809"]  main effect                False    -2.866084    1.141365    -2.511103  1.205609e-02     -5.103475     -0.628693
Baseline MLR                         Station / Stop["MTA Bus Stop 305991"]  main effect                False    -3.857405    1.116203    -3.455827  5.516129e-04     -6.045473     -1.669338
Baseline MLR                         Station / Stop["MTA Bus Stop 306003"]  main effect                False    -5.105006    1.012001    -5.044467  4.653413e-07     -7.088808     -3.121204
Baseline MLR                         Station / Stop["MTA Bus Stop 306112"]  main effect                False    -0.745518    1.020422    -0.730598  4.650476e-01     -2.745828      1.254792
Baseline MLR                         Station / Stop["MTA Bus Stop 306160"]  main effect                False    -4.316512    1.009827    -4.274506  1.939063e-05     -6.296053     -2.336972
Baseline MLR                         Station / Stop["MTA Bus Stop 306332"]  main effect                False    -2.452401    0.985378    -2.488792  1.283906e-02     -4.384015     -0.520788
Baseline MLR                         Station / Stop["MTA Bus Stop 306333"]  main effect                False    -2.825671    0.986586    -2.864090  4.193562e-03     -4.759653     -0.891690
Baseline MLR                         Station / Stop["MTA Bus Stop 306344"]  main effect                False    -5.461855    1.052942    -5.187233  2.189654e-07     -7.525913     -3.397798
Baseline MLR                         Station / Stop["MTA Bus Stop 306373"]  main effect                False     1.926684    1.761446     1.093808  2.740738e-01     -1.526237      5.379605
Baseline MLR                         Station / Stop["MTA Bus Stop 306558"]  main effect                False    -0.311734    1.007234    -0.309495  7.569533e-01     -2.286192      1.662724
Baseline MLR                         Station / Stop["MTA Bus Stop 306665"]  main effect                False    -3.640967    1.056023    -3.447811  5.682180e-04     -5.711065     -1.570870
Baseline MLR                         Station / Stop["MTA Bus Stop 306843"]  main effect                False    -5.050453    1.009259    -5.004118  5.738050e-07     -7.028880     -3.072025
Baseline MLR                         Station / Stop["MTA Bus Stop 307094"]  main effect                False    -4.844488    0.930937    -5.203886  2.002780e-07     -6.669382     -3.019595
Baseline MLR                         Station / Stop["MTA Bus Stop 307114"]  main effect                False    -3.585379    0.985922    -3.636576  2.781182e-04     -5.518059     -1.652700
Baseline MLR                         Station / Stop["MTA Bus Stop 307116"]  main effect                False    -5.508584    0.963613    -5.716590  1.128036e-08     -7.397533     -3.619635
Baseline MLR                         Station / Stop["MTA Bus Stop 307255"]  main effect                False    -4.230442    0.965566    -4.381310  1.195551e-05     -6.123218     -2.337666
Baseline MLR                         Station / Stop["MTA Bus Stop 307486"]  main effect                False    -1.769872    1.010473    -1.751528  7.989544e-02     -3.750680      0.210935
Baseline MLR                         Station / Stop["MTA Bus Stop 307550"]  main effect                False    -5.410548    1.090444    -4.961783  7.136899e-07     -7.548121     -3.272975
Baseline MLR                         Station / Stop["MTA Bus Stop 307668"]  main effect                False     1.476247    1.038300     1.421792  1.551278e-01     -0.559109      3.511603
Baseline MLR                         Station / Stop["MTA Bus Stop 307680"]  main effect                False    -3.335695    1.090816    -3.057981  2.236101e-03     -5.473997     -1.197394
Baseline MLR                         Station / Stop["MTA Bus Stop 307709"]  main effect                False    -4.087886    1.605912    -2.545523  1.093103e-02     -7.235918     -0.939854
Baseline MLR                         Station / Stop["MTA Bus Stop 307728"]  main effect                False     0.065109    0.957280     0.068015  9.457755e-01     -1.811424      1.941643
Baseline MLR                         Station / Stop["MTA Bus Stop 307819"]  main effect                False    -4.131550    0.987752    -4.182781  2.912080e-05     -6.067818     -2.195283
Baseline MLR                         Station / Stop["MTA Bus Stop 307918"]  main effect                False    -4.625720    1.021801    -4.527028  6.073159e-06     -6.628732     -2.622708
Baseline MLR                         Station / Stop["MTA Bus Stop 307964"]  main effect                False    -3.526564    1.038894    -3.394536  6.909716e-04     -5.563085     -1.490044
Baseline MLR                         Station / Stop["MTA Bus Stop 307983"]  main effect                False    -1.050746    0.994104    -1.056978  2.905553e-01     -2.999465      0.897973
Baseline MLR                         Station / Stop["MTA Bus Stop 308048"]  main effect                False    -0.283441    1.022990    -0.277071  7.817332e-01     -2.288785      1.721903
Baseline MLR                         Station / Stop["MTA Bus Stop 308123"]  main effect                False    -4.240346    0.946648    -4.479326  7.597573e-06     -6.096039     -2.384654
Baseline MLR                         Station / Stop["MTA Bus Stop 308229"]  main effect                False    -4.257420    0.937832    -4.539639  5.721952e-06     -6.095830     -2.419009
Baseline MLR                         Station / Stop["MTA Bus Stop 308254"]  main effect                False    -1.581547    1.205451    -1.311996  1.895612e-01     -3.944564      0.781471
Baseline MLR                         Station / Stop["MTA Bus Stop 308325"]  main effect                False    -2.290101    1.022406    -2.239914  2.512533e-02     -4.294300     -0.285903
Baseline MLR                         Station / Stop["MTA Bus Stop 308334"]  main effect                False    -3.497671    0.913438    -3.829129  1.296329e-04     -5.288262     -1.707080
Baseline MLR                         Station / Stop["MTA Bus Stop 308361"]  main effect                False    -2.744022    1.170052    -2.345213  1.904183e-02     -5.037648     -0.450396
Baseline MLR                         Station / Stop["MTA Bus Stop 308425"]  main effect                False    -3.487945    0.934471    -3.732536  1.909475e-04     -5.319766     -1.656124
Baseline MLR                         Station / Stop["MTA Bus Stop 308443"]  main effect                False    -4.493887    0.983911    -4.567372  5.016744e-06     -6.422624     -2.565149
Baseline MLR                         Station / Stop["MTA Bus Stop 308563"]  main effect                False    -4.687415    1.021930    -4.586824  4.572622e-06     -6.690681     -2.684148
Baseline MLR                         Station / Stop["MTA Bus Stop 308566"]  main effect                False    -4.919382    1.008165    -4.879541  1.085010e-06     -6.895664     -2.943100
Baseline MLR                         Station / Stop["MTA Bus Stop 400110"]  main effect                False     2.881537    0.940024     3.065387  2.181524e-03      1.038830      4.724244
Baseline MLR                         Station / Stop["MTA Bus Stop 400116"]  main effect                False     2.875965    0.986521     2.915260  3.564318e-03      0.942111      4.809818
Baseline MLR                         Station / Stop["MTA Bus Stop 400154"]  main effect                False    -1.929959    0.963872    -2.002299  4.528811e-02     -3.819415     -0.040504
Baseline MLR                         Station / Stop["MTA Bus Stop 400230"]  main effect                False    -5.768477    0.984203    -5.861061  4.791705e-09     -7.697788     -3.839165
Baseline MLR                         Station / Stop["MTA Bus Stop 400287"]  main effect                False    -6.188606    0.947040    -6.534685  6.786486e-11     -8.045066     -4.332146
Baseline MLR                         Station / Stop["MTA Bus Stop 400361"]  main effect                False     2.966368    0.957937     3.096619  1.964552e-03      1.088545      4.844190
Baseline MLR                         Station / Stop["MTA Bus Stop 400364"]  main effect                False     1.876986    1.201211     1.562579  1.181935e-01     -0.477719      4.231692
Baseline MLR                         Station / Stop["MTA Bus Stop 400390"]  main effect                False    -0.723095    1.091366    -0.662559  5.076330e-01     -2.862474      1.416285
Baseline MLR                         Station / Stop["MTA Bus Stop 400414"]  main effect                False    -1.023075    0.995451    -1.027750  3.041001e-01     -2.974434      0.928284
Baseline MLR                         Station / Stop["MTA Bus Stop 400419"]  main effect                False    -5.290757    0.996246    -5.310691  1.123092e-07     -7.243675     -3.337838
Baseline MLR                         Station / Stop["MTA Bus Stop 400623"]  main effect                False    -4.519226    0.985063    -4.587753  4.552388e-06     -6.450223     -2.588230
Baseline MLR                         Station / Stop["MTA Bus Stop 400649"]  main effect                False    -6.014058    1.021316    -5.888539  4.062393e-09     -8.016119     -4.011996
Baseline MLR                         Station / Stop["MTA Bus Stop 400771"]  main effect                False    -5.006667    0.955823    -5.238070  1.666266e-07     -6.880344     -3.132990
Baseline MLR                         Station / Stop["MTA Bus Stop 400772"]  main effect                False    -5.402138    0.974489    -5.543560  3.063380e-08     -7.312406     -3.491870
Baseline MLR                         Station / Stop["MTA Bus Stop 400843"]  main effect                False    -4.152930    1.072810    -3.871079  1.092641e-04     -6.255934     -2.049927
Baseline MLR                         Station / Stop["MTA Bus Stop 401031"]  main effect                False    -0.902791    0.984390    -0.917107  3.591160e-01     -2.832468      1.026886
Baseline MLR                         Station / Stop["MTA Bus Stop 401085"]  main effect                False    -0.450824    0.923171    -0.488343  6.253209e-01     -2.260496      1.358847
Baseline MLR                         Station / Stop["MTA Bus Stop 401209"]  main effect                False    -0.863033    0.974687    -0.885447  3.759438e-01     -2.773690      1.047623
Baseline MLR                         Station / Stop["MTA Bus Stop 401252"]  main effect                False    -6.932786    0.950962    -7.290289  3.404966e-13     -8.796934     -5.068638
Baseline MLR                         Station / Stop["MTA Bus Stop 401258"]  main effect                False    -6.931468    1.038573    -6.674033  2.663878e-11     -8.967358     -4.895578
Baseline MLR                         Station / Stop["MTA Bus Stop 401271"]  main effect                False    -5.764636    0.998963    -5.770621  8.208804e-09     -7.722880     -3.806393
Baseline MLR                         Station / Stop["MTA Bus Stop 401286"]  main effect                False    -5.440033    0.997274    -5.454904  5.054381e-08     -7.394965     -3.485100
Baseline MLR                         Station / Stop["MTA Bus Stop 401377"]  main effect                False    -1.616337    1.057716    -1.528139  1.265197e-01     -3.689753      0.457079
Baseline MLR                         Station / Stop["MTA Bus Stop 401413"]  main effect                False    -5.764287    0.918881    -6.273157  3.732136e-10     -7.565549     -3.963026
Baseline MLR                         Station / Stop["MTA Bus Stop 401492"]  main effect                False    -6.178945    0.995961    -6.204003  5.793421e-10     -8.131304     -4.226586
Baseline MLR                         Station / Stop["MTA Bus Stop 401543"]  main effect                False    -4.111679    1.027182    -4.002873  6.317414e-05     -6.125239     -2.098118
Baseline MLR                         Station / Stop["MTA Bus Stop 401565"]  main effect                False    -4.705348    1.026669    -4.583119  4.654197e-06     -6.717905     -2.692792
Baseline MLR                         Station / Stop["MTA Bus Stop 401624"]  main effect                False    -1.258851    1.035184    -1.216065  2.239982e-01     -3.288098      0.770397
Baseline MLR                         Station / Stop["MTA Bus Stop 401707"]  main effect                False     0.136772    0.933708     0.146483  8.835439e-01     -1.693553      1.967098
Baseline MLR                         Station / Stop["MTA Bus Stop 401761"]  main effect                False    -2.356486    0.964146    -2.444118  1.454327e-02     -4.246478     -0.466494
Baseline MLR                         Station / Stop["MTA Bus Stop 401877"]  main effect                False    -2.526153    0.983734    -2.567923  1.024998e-02     -4.454543     -0.597762
Baseline MLR                         Station / Stop["MTA Bus Stop 402037"]  main effect                False    -4.007753    1.010481    -3.966183  7.370467e-05     -5.988576     -2.026930
Baseline MLR                         Station / Stop["MTA Bus Stop 402132"]  main effect                False    -3.309351    0.963077    -3.436226  5.930431e-04     -5.197249     -1.421453
Baseline MLR                         Station / Stop["MTA Bus Stop 402551"]  main effect                False    -7.169691    1.088952    -6.584028  4.883841e-11     -9.304338     -5.035044
Baseline MLR                         Station / Stop["MTA Bus Stop 402644"]  main effect                False    -0.215928    0.964356    -0.223909  8.228340e-01     -2.106333      1.674477
Baseline MLR                         Station / Stop["MTA Bus Stop 402659"]  main effect                False     0.467154    0.966325     0.483434  6.288017e-01     -1.427111      2.361420
Baseline MLR                         Station / Stop["MTA Bus Stop 402760"]  main effect                False    -2.304132    1.113795    -2.068721  3.860605e-02     -4.487479     -0.120785
Baseline MLR                         Station / Stop["MTA Bus Stop 402867"]  main effect                False    -4.959294    1.037803    -4.778644  1.797996e-06     -6.993676     -2.924912
Baseline MLR                         Station / Stop["MTA Bus Stop 403316"]  main effect                False     1.517425    1.139321     1.331868  1.829436e-01     -0.715959      3.750809
Baseline MLR                         Station / Stop["MTA Bus Stop 403417"]  main effect                False     2.863824    0.998145     2.869147  4.127170e-03      0.907184      4.820463
Baseline MLR                         Station / Stop["MTA Bus Stop 403424"]  main effect                False     5.629939    0.956297     5.887230  4.094544e-09      3.755332      7.504545
Baseline MLR                         Station / Stop["MTA Bus Stop 403425"]  main effect                False     4.458356    0.941059     4.737597  2.202001e-06      2.613621      6.303091
Baseline MLR                         Station / Stop["MTA Bus Stop 403526"]  main effect                False     2.356535    0.996740     2.364241  1.809208e-02      0.402648      4.310421
Baseline MLR                         Station / Stop["MTA Bus Stop 403606"]  main effect                False    -7.210144    0.997446    -7.228608  5.355122e-13     -9.165413     -5.254874
Baseline MLR                         Station / Stop["MTA Bus Stop 403640"]  main effect                False     9.058660    2.392999     3.785483  1.545931e-04      4.367718     13.749601
Baseline MLR                         Station / Stop["MTA Bus Stop 403995"]  main effect                False    -7.174573    0.964363    -7.439706  1.119784e-13     -9.064991     -5.284156
Baseline MLR                         Station / Stop["MTA Bus Stop 404075"]  main effect                False    -0.640933    0.930323    -0.688936  4.908848e-01     -2.464624      1.182758
Baseline MLR                         Station / Stop["MTA Bus Stop 404136"]  main effect                False    -5.655954    0.957117    -5.909363  3.582847e-09     -7.532169     -3.779739
Baseline MLR                         Station / Stop["MTA Bus Stop 404184"]  main effect                False     5.365721    1.052741     5.096903  3.535965e-07      3.302057      7.429386
Baseline MLR                         Station / Stop["MTA Bus Stop 404208"]  main effect                False     1.766886    1.007196     1.754261  7.942612e-02     -0.207498      3.741269
Baseline MLR                         Station / Stop["MTA Bus Stop 404224"]  main effect                False    -3.432641    0.975760    -3.517914  4.374993e-04     -5.345402     -1.519881
Baseline MLR                         Station / Stop["MTA Bus Stop 404244"]  main effect                False    -0.344770    0.930591    -0.370485  7.110316e-01     -2.168986      1.479446
Baseline MLR                         Station / Stop["MTA Bus Stop 404339"]  main effect                False    -1.531672    1.037207    -1.476727  1.397903e-01     -3.564886      0.501541
Baseline MLR                         Station / Stop["MTA Bus Stop 405103"]  main effect                False    -4.715477    0.886778    -5.317541  1.081785e-07     -6.453807     -2.977147
Baseline MLR                         Station / Stop["MTA Bus Stop 405337"]  main effect                False    -2.516174    0.965363    -2.606454  9.166409e-03     -4.408552     -0.623795
Baseline MLR                         Station / Stop["MTA Bus Stop 405352"]  main effect                False     2.698790    1.413640     1.909108  5.628589e-02     -0.072335      5.469915
Baseline MLR                         Station / Stop["MTA Bus Stop 405373"]  main effect                False    -2.326892    1.037082    -2.243691  2.488101e-02     -4.359860     -0.293924
Baseline MLR                         Station / Stop["MTA Bus Stop 405393"]  main effect                False    -1.889730    0.917174    -2.060382  3.939602e-02     -3.687646     -0.091814
Baseline MLR                         Station / Stop["MTA Bus Stop 405443"]  main effect                False    -2.686659    1.143300    -2.349916  1.880315e-02     -4.927844     -0.445474
Baseline MLR                         Station / Stop["MTA Bus Stop 405480"]  main effect                False     3.045856    1.023371     2.976297  2.926729e-03      1.039766      5.051946
Baseline MLR                         Station / Stop["MTA Bus Stop 405562"]  main effect                False    -4.860643    1.139654    -4.265016  2.023133e-05     -7.094681     -2.626606
Baseline MLR                         Station / Stop["MTA Bus Stop 405564"]  main effect                False    -2.085902    1.001366    -2.083057  3.727947e-02     -4.048856     -0.122948
Baseline MLR                         Station / Stop["MTA Bus Stop 450004"]  main effect                False     5.097788    2.388834     2.134007  3.287420e-02      0.415012      9.780563
Baseline MLR                         Station / Stop["MTA Bus Stop 500118"]  main effect                False    -4.660985    0.957465    -4.868048  1.149834e-06     -6.537881     -2.784089
Baseline MLR                         Station / Stop["MTA Bus Stop 500266"]  main effect                False    -5.089093    0.932693    -5.456343  5.013768e-08     -6.917430     -3.260757
Baseline MLR                         Station / Stop["MTA Bus Stop 500271"]  main effect                False    -4.462181    0.932054    -4.787472  1.720937e-06     -6.289264     -2.635098
Baseline MLR                         Station / Stop["MTA Bus Stop 500368"]  main effect                False     1.604938    1.039118     1.544519  1.225043e-01     -0.432021      3.641898
Baseline MLR                         Station / Stop["MTA Bus Stop 500377"]  main effect                False    -3.447502    0.941876    -3.660249  2.536820e-04     -5.293841     -1.601164
Baseline MLR                         Station / Stop["MTA Bus Stop 500457"]  main effect                False    -6.426411    1.054347    -6.095159  1.146763e-09     -8.493222     -4.359599
Baseline MLR                         Station / Stop["MTA Bus Stop 500465"]  main effect                False    -5.749536    1.011700    -5.683044  1.372203e-08     -7.732748     -3.766324
Baseline MLR                         Station / Stop["MTA Bus Stop 500487"]  main effect                False    -5.292856    0.998571    -5.300431  1.187831e-07     -7.250332     -3.335381
Baseline MLR                         Station / Stop["MTA Bus Stop 500504"]  main effect                False    -6.000792    0.998536    -6.009591  1.945911e-09     -7.958198     -4.043385
Baseline MLR                         Station / Stop["MTA Bus Stop 500509"]  main effect                False     1.167845    0.879602     1.327697  1.843182e-01     -0.556419      2.892108
Baseline MLR                         Station / Stop["MTA Bus Stop 500563"]  main effect                False    -5.364619    0.955187    -5.616300  2.019877e-08     -7.237051     -3.492188
Baseline MLR                         Station / Stop["MTA Bus Stop 500975"]  main effect                False     1.389228    1.092156     1.272004  2.034105e-01     -0.751701      3.530157
Baseline MLR                         Station / Stop["MTA Bus Stop 501005"]  main effect                False    -0.361417    0.994235    -0.363513  7.162318e-01     -2.310392      1.587558
Baseline MLR                         Station / Stop["MTA Bus Stop 501008"]  main effect                False    -5.446566    0.932623    -5.840053  5.433748e-09     -7.274765     -3.618368
Baseline MLR                         Station / Stop["MTA Bus Stop 501025"]  main effect                False    -1.304131    0.953751    -1.367371  1.715496e-01     -3.173747      0.565485
Baseline MLR                         Station / Stop["MTA Bus Stop 501033"]  main effect                False    -5.489564    1.022179    -5.370454  8.086690e-08     -7.493317     -3.485811
Baseline MLR                         Station / Stop["MTA Bus Stop 501081"]  main effect                False    -1.424367    0.972925    -1.464005  1.432340e-01     -3.331569      0.482835
Baseline MLR                         Station / Stop["MTA Bus Stop 501095"]  main effect                False     3.102836    0.927382     3.345802  8.244332e-04      1.284911      4.920760
Baseline MLR                         Station / Stop["MTA Bus Stop 501154"]  main effect                False     1.456420    0.985397     1.478003  1.394484e-01     -0.475231      3.388070
Baseline MLR                         Station / Stop["MTA Bus Stop 501286"]  main effect                False     0.707307    1.012882     0.698311  4.850039e-01     -1.278222      2.692837
Baseline MLR                         Station / Stop["MTA Bus Stop 501324"]  main effect                False    -2.453501    1.088998    -2.252990  2.428823e-02     -4.588238     -0.318764
Baseline MLR                         Station / Stop["MTA Bus Stop 501335"]  main effect                False    -4.964412    0.983435    -5.048034  4.567675e-07     -6.892216     -3.036608
Baseline MLR                         Station / Stop["MTA Bus Stop 501343"]  main effect                False     1.258028    1.053181     1.194502  2.323188e-01     -0.806499      3.322555
Baseline MLR                         Station / Stop["MTA Bus Stop 501361"]  main effect                False     1.761633    0.952255     1.849960  6.435823e-02     -0.105050      3.628315
Baseline MLR                         Station / Stop["MTA Bus Stop 501364"]  main effect                False     1.762951    0.935290     1.884925  5.947810e-02     -0.070475      3.596378
Baseline MLR                         Station / Stop["MTA Bus Stop 501373"]  main effect                False     0.694995    1.054206     0.659259  5.097496e-01     -1.371541      2.761531
Baseline MLR                         Station / Stop["MTA Bus Stop 501389"]  main effect                False    -0.618064    0.901102    -0.685898  4.927986e-01     -2.384474      1.148346
Baseline MLR                         Station / Stop["MTA Bus Stop 501427"]  main effect                False    -0.905831    1.137597    -0.796267  4.259016e-01     -3.135836      1.324174
Baseline MLR                         Station / Stop["MTA Bus Stop 501475"]  main effect                False     2.016511    1.112357     1.812827  6.989795e-02     -0.164016      4.197038
Baseline MLR                         Station / Stop["MTA Bus Stop 501610"]  main effect                False    -1.728108    1.007067    -1.715982  8.620625e-02     -3.702237      0.246022
Baseline MLR                         Station / Stop["MTA Bus Stop 501655"]  main effect                False    -0.875167    0.955770    -0.915667  3.598708e-01     -2.748741      0.998407
Baseline MLR                         Station / Stop["MTA Bus Stop 501661"]  main effect                False    -4.570371    0.963277    -4.744608  2.127318e-06     -6.458660     -2.682082
Baseline MLR                         Station / Stop["MTA Bus Stop 501739"]  main effect                False    -1.606642    0.985032    -1.631056  1.029200e-01     -3.537576      0.324293
Baseline MLR                         Station / Stop["MTA Bus Stop 501929"]  main effect                False    -4.143106    1.170059    -3.540939  4.010982e-04     -6.436745     -1.849467
Baseline MLR                         Station / Stop["MTA Bus Stop 502045"]  main effect                False    -4.570005    1.054779    -4.332664  1.492145e-05     -6.637665     -2.502346
Baseline MLR                         Station / Stop["MTA Bus Stop 502072"]  main effect                False    -4.177826    0.923961    -4.521647  6.229220e-06     -5.989046     -2.366607
Baseline MLR                         Station / Stop["MTA Bus Stop 502145"]  main effect                False     4.459373    1.008576     4.421453  9.940516e-06      2.482285      6.436462
Baseline MLR                         Station / Stop["MTA Bus Stop 502165"]  main effect                False    -4.186865    1.070030    -3.912849  9.201058e-05     -6.284420     -2.089311
Baseline MLR                         Station / Stop["MTA Bus Stop 502168"]  main effect                False    -2.921472    1.069875    -2.730667  6.335226e-03     -5.018722     -0.824221
Baseline MLR                         Station / Stop["MTA Bus Stop 502261"]  main effect                False     0.742787    0.912801     0.813745  4.158165e-01     -1.046555      2.532129
Baseline MLR                         Station / Stop["MTA Bus Stop 502367"]  main effect                False    -2.687210    0.980730    -2.740010  6.158094e-03     -4.609712     -0.764708
Baseline MLR                         Station / Stop["MTA Bus Stop 502395"]  main effect                False    -5.240813    0.916692    -5.717096  1.124703e-08     -7.037782     -3.443844
Baseline MLR                         Station / Stop["MTA Bus Stop 502559"]  main effect                False    -4.315363    0.967575    -4.459978  8.314872e-06     -6.212078     -2.418649
Baseline MLR                         Station / Stop["MTA Bus Stop 502632"]  main effect                False    -2.175489    1.070695    -2.031848  4.220380e-02     -4.274347     -0.076631
Baseline MLR                         Station / Stop["MTA Bus Stop 503268"]  main effect                False    -3.459795    1.241353    -2.787116  5.331175e-03     -5.893191     -1.026399
Baseline MLR                         Station / Stop["MTA Bus Stop 503310"]  main effect                False    -0.594463    1.052010    -0.565073  5.720406e-01     -2.656694      1.467768
Baseline MLR                         Station / Stop["MTA Bus Stop 503391"]  main effect                False    -2.307534    1.072343    -2.151862  3.143967e-02     -4.409623     -0.205445
Baseline MLR                         Station / Stop["MTA Bus Stop 503402"]  main effect                False    -0.110434    0.953489    -0.115821  9.077972e-01     -1.979536      1.758668
Baseline MLR                         Station / Stop["MTA Bus Stop 503490"]  main effect                False     0.047820    0.988225     0.048390  9.614066e-01     -1.889374      1.985015
Baseline MLR                         Station / Stop["MTA Bus Stop 503533"]  main effect                False     0.744723    0.986043     0.755265  4.501136e-01     -1.188193      2.677640
Baseline MLR                         Station / Stop["MTA Bus Stop 503539"]  main effect                False    -3.329272    1.009492    -3.297967  9.783580e-04     -5.308157     -1.350388
Baseline MLR                         Station / Stop["MTA Bus Stop 503543"]  main effect                False    -4.997449    1.053479    -4.743756  2.136263e-06     -7.062560     -2.932338
Baseline MLR                         Station / Stop["MTA Bus Stop 503646"]  main effect                False    -3.968798    0.997961    -3.976906  7.046673e-05     -5.925079     -2.012518
Baseline MLR                         Station / Stop["MTA Bus Stop 503658"]  main effect                False    -3.196305    1.038159    -3.078821  2.085639e-03     -5.231383     -1.161227
Baseline MLR                         Station / Stop["MTA Bus Stop 503734"]  main effect                False    -1.293549    0.927671    -1.394405  1.632361e-01     -3.112041      0.524943
Baseline MLR                         Station / Stop["MTA Bus Stop 503890"]  main effect                False    -5.464695    0.947265    -5.768920  8.291755e-09     -7.321596     -3.607794
Baseline MLR                         Station / Stop["MTA Bus Stop 503902"]  main effect                False    -3.881523    1.074319    -3.613008  3.046237e-04     -5.987486     -1.775561
Baseline MLR                         Station / Stop["MTA Bus Stop 503911"]  main effect                False    -3.728093    0.964580    -3.864989  1.120209e-04     -5.618938     -1.837248
Baseline MLR                         Station / Stop["MTA Bus Stop 504246"]  main effect                False    -4.767947    1.024662    -4.653192  3.323800e-06     -6.776567     -2.759327
Baseline MLR                         Station / Stop["MTA Bus Stop 504253"]  main effect                False    -4.992802    1.036903    -4.815111  1.499672e-06     -7.025419     -2.960186
Baseline MLR                         Station / Stop["MTA Bus Stop 504298"]  main effect                False    -4.448057    1.008615    -4.410062  1.047664e-05     -6.425222     -2.470892
Baseline MLR                         Station / Stop["MTA Bus Stop 504337"]  main effect                False    -4.614594    0.974590    -4.734910  2.231288e-06     -6.525059     -2.704129
Baseline MLR                         Station / Stop["MTA Bus Stop 504400"]  main effect                False     0.164846    0.973145     0.169395  8.654905e-01     -1.742788      2.072480
Baseline MLR                         Station / Stop["MTA Bus Stop 504401"]  main effect                False    -5.614231    0.939053    -5.978609  2.352437e-09     -7.455034     -3.773427
Baseline MLR                         Station / Stop["MTA Bus Stop 504452"]  main effect                False    -3.821491    0.955750    -3.998420  6.437177e-05     -5.695025     -1.947956
Baseline MLR                         Station / Stop["MTA Bus Stop 504457"]  main effect                False    -6.465039    1.022447    -6.323107  2.708765e-10     -8.469318     -4.460761
Baseline MLR                         Station / Stop["MTA Bus Stop 504500"]  main effect                False    -3.452477    0.984233    -3.507784  4.544722e-04     -5.381846     -1.523108
Baseline MLR                         Station / Stop["MTA Bus Stop 504544"]  main effect                False    -5.349574    1.169995    -4.572306  4.900340e-06     -7.643088     -3.056061
Baseline MLR                         Station / Stop["MTA Bus Stop 505077"]  main effect                False    -4.063195    1.022663    -3.973152  7.158466e-05     -6.067898     -2.058493
Baseline MLR                         Station / Stop["MTA Bus Stop 505085"]  main effect                False    -5.279574    1.114528    -4.737050  2.207939e-06     -7.464357     -3.094791
Baseline MLR                         Station / Stop["MTA Bus Stop 505173"]  main effect                False    -0.657545    1.035995    -0.634699  5.256436e-01     -2.688383      1.373292
Baseline MLR                         Station / Stop["MTA Bus Stop 550047"]  main effect                False    -4.953702    0.932851    -5.310280  1.125616e-07     -6.782349     -3.125055
Baseline MLR                         Station / Stop["MTA Bus Stop 550074"]  main effect                False    -0.427745    0.955030    -0.447886  6.542479e-01     -2.299869      1.444378
Baseline MLR                         Station / Stop["MTA Bus Stop 550112"]  main effect                False    -1.877558    1.094626    -1.715250  8.634023e-02     -4.023329      0.268213
Baseline MLR                         Station / Stop["MTA Bus Stop 550140"]  main effect                False    -3.613551    0.968979    -3.729236  1.934611e-04     -5.513018     -1.714084
Baseline MLR                         Station / Stop["MTA Bus Stop 550178"]  main effect                False    -4.508684    1.036266    -4.350893  1.373603e-05     -6.540053     -2.477315
Baseline MLR                         Station / Stop["MTA Bus Stop 550182"]  main effect                False     0.840723    0.994325     0.845521  3.978465e-01     -1.108429      2.789876
Baseline MLR                         Station / Stop["MTA Bus Stop 550192"]  main effect                False    -4.714821    1.052896    -4.477954  7.646451e-06     -6.778789     -2.650853
Baseline MLR                         Station / Stop["MTA Bus Stop 550194"]  main effect                False    -5.172559    1.114260    -4.642147  3.506035e-06     -7.356818     -2.988301
Baseline MLR                         Station / Stop["MTA Bus Stop 550235"]  main effect                False    -0.982522    0.954613    -1.029236  3.034016e-01     -2.853828      0.888783
Baseline MLR                         Station / Stop["MTA Bus Stop 550321"]  main effect                False    -5.968494    0.889185    -6.712320  2.053551e-11     -7.711542     -4.225445
Baseline MLR                         Station / Stop["MTA Bus Stop 550431"]  main effect                False     3.725935    1.021063     3.649075  2.649541e-04      1.724369      5.727501
Baseline MLR                         Station / Stop["MTA Bus Stop 550467"]  main effect                False     4.165297    0.983109     4.236862  2.293473e-05      2.238131      6.092462
Baseline MLR                         Station / Stop["MTA Bus Stop 550503"]  main effect                False     1.548618    1.761040     0.879377  3.792247e-01     -1.903507      5.000744
Baseline MLR                         Station / Stop["MTA Bus Stop 550522"]  main effect                False    -0.477606    0.994618    -0.480190  6.311061e-01     -2.427332      1.472121
Baseline MLR                         Station / Stop["MTA Bus Stop 550537"]  main effect                False    -3.729429    1.053814    -3.538984  4.040755e-04     -5.795196     -1.663663
Baseline MLR                         Station / Stop["MTA Bus Stop 550672"]  main effect                False    -6.392733    1.035994    -6.170630  7.151291e-10     -8.423568     -4.361899
Baseline MLR                         Station / Stop["MTA Bus Stop 550943"]  main effect                False    -6.542259    1.022039    -6.401184  1.633502e-10     -8.545738     -4.538780
Baseline MLR                         Station / Stop["MTA Bus Stop 550980"]  main effect                False    -1.277437    0.963929    -1.325240  1.851313e-01     -3.167004      0.612130
Baseline MLR                         Station / Stop["MTA Bus Stop 551021"]  main effect                False    -3.426042    1.093258    -3.133790  1.732220e-03     -5.569131     -1.282953
Baseline MLR                         Station / Stop["MTA Bus Stop 551023"]  main effect                False    -3.552742    1.024116    -3.469082  5.251416e-04     -5.560292     -1.545191
Baseline MLR                         Station / Stop["MTA Bus Stop 551024"]  main effect                False    -4.580601    0.983857    -4.655757  3.282796e-06     -6.509233     -2.651968
Baseline MLR                         Station / Stop["MTA Bus Stop 551044"]  main effect                False    -4.281121    1.764046    -2.426876  1.525261e-02     -7.739139     -0.823102
Baseline MLR                         Station / Stop["MTA Bus Stop 551073"]  main effect                False    -4.609249    0.998341    -4.616909  3.959096e-06     -6.566273     -2.652224
Baseline MLR                         Station / Stop["MTA Bus Stop 551088"]  main effect                False    -4.746516    1.169527    -4.058493  4.988636e-05     -7.039113     -2.453920
Baseline MLR                         Station / Stop["MTA Bus Stop 551112"]  main effect                False    -4.443039    1.024023    -4.338809  1.451138e-05     -6.450407     -2.435671
Baseline MLR                         Station / Stop["MTA Bus Stop 551212"]  main effect                False    -5.357223    0.940585    -5.695626  1.275135e-08     -7.201031     -3.513415
Baseline MLR                         Station / Stop["MTA Bus Stop 551310"]  main effect                False    -3.606385    1.115244    -3.233718  1.227130e-03     -5.792572     -1.420198
Baseline MLR                         Station / Stop["MTA Bus Stop 551354"]  main effect                False    -3.931030    1.053644    -3.730890  1.921977e-04     -5.996464     -1.865596
Baseline MLR                         Station / Stop["MTA Bus Stop 551548"]  main effect                False    -5.932407    1.200494    -4.941636  7.912898e-07     -8.285708     -3.579105
Baseline MLR                         Station / Stop["MTA Bus Stop 551590"]  main effect                False    -5.115394    1.037550    -4.930265  8.386150e-07     -7.149278     -3.081510
Baseline MLR                         Station / Stop["MTA Bus Stop 551661"]  main effect                False    -3.847595    1.007505    -3.818935  1.350977e-04     -5.822583     -1.872607
Baseline MLR                         Station / Stop["MTA Bus Stop 551692"]  main effect                False    -5.485352    0.932031    -5.885377  4.140473e-09     -7.312390     -3.658314
Baseline MLR                         Station / Stop["MTA Bus Stop 551800"]  main effect                False    -2.412832    1.037896    -2.324735  2.011239e-02     -4.447395     -0.378270
Baseline MLR                         Station / Stop["MTA Bus Stop 551825"]  main effect                False    -2.834905    1.022083    -2.773654  5.556613e-03     -4.838472     -0.831339
Baseline MLR                         Station / Stop["MTA Bus Stop 551916"]  main effect                False    -4.097127    0.947122    -4.325872  1.538764e-05     -5.953747     -2.240506
Baseline MLR                         Station / Stop["MTA Bus Stop 552029"]  main effect                False    -0.886394    0.974650    -0.909448  3.631423e-01     -2.796977      1.024190
Baseline MLR                         Station / Stop["MTA Bus Stop 552131"]  main effect                False    -2.489170    1.144160    -2.175544  2.962017e-02     -4.732039     -0.246300
Baseline MLR                         Station / Stop["MTA Bus Stop 552190"]  main effect                False    -4.085657    1.095138    -3.730723  1.923247e-04     -6.232431     -1.938883
Baseline MLR                         Station / Stop["MTA Bus Stop 552214"]  main effect                False    -4.987766    1.009854    -4.939094  8.016396e-07     -6.967360     -3.008172
Baseline MLR                         Station / Stop["MTA Bus Stop 552216"]  main effect                False    -4.834571    0.986925    -4.898621  9.850964e-07     -6.769216     -2.899925
Baseline MLR                         Station / Stop["MTA Bus Stop 552231"]  main effect                False    -5.062779    0.913882    -5.539863  3.128477e-08     -6.854240     -3.271318
Baseline MLR                         Station / Stop["MTA Bus Stop 552249"]  main effect                False    -4.560268    0.985853    -4.625710  3.795063e-06     -6.492812     -2.627724
Baseline MLR                         Station / Stop["MTA Bus Stop 552315"]  main effect                False     1.436680    0.904801     1.587840  1.123642e-01     -0.336981      3.210341
Baseline MLR                         Station / Stop["MTA Bus Stop 552326"]  main effect                False    -0.118971    1.051387    -0.113157  9.099093e-01     -2.179980      1.942037
Baseline MLR                         Station / Stop["MTA Bus Stop 552356"]  main effect                False    -5.089429    0.998761    -5.095743  3.557623e-07     -7.047277     -3.131581
Baseline MLR                         Station / Stop["MTA Bus Stop 552378"]  main effect                False    -2.767090    1.010439    -2.738504  6.186347e-03     -4.747830     -0.786351
Baseline MLR                         Station / Stop["MTA Bus Stop 552380"]  main effect                False    -4.401599    1.056893    -4.164658  3.152748e-05     -6.473402     -2.329795
Baseline MLR                         Station / Stop["MTA Bus Stop 552381"]  main effect                False    -4.447140    0.967646    -4.595835  4.379898e-06     -6.343993     -2.550287
Baseline MLR                         Station / Stop["MTA Bus Stop 552393"]  main effect                False    -3.697195    0.976548    -3.785983  1.542830e-04     -5.611500     -1.782890
Baseline MLR                         Station / Stop["MTA Bus Stop 552484"]  main effect                False    -3.986348    0.986832    -4.039540  5.408431e-05     -5.920811     -2.051884
Baseline MLR                         Station / Stop["MTA Bus Stop 552960"]  main effect                False    -4.429778    0.934451    -4.740515  2.170621e-06     -6.261560     -2.597996
Baseline MLR                         Station / Stop["MTA Bus Stop 552994"]  main effect                False    -0.488759    1.035357    -0.472068  6.368917e-01     -2.518344      1.540827
Baseline MLR                         Station / Stop["MTA Bus Stop 552995"]  main effect                False    -4.706470    1.114859    -4.221581  2.454251e-05     -6.891903     -2.521037
Baseline MLR                         Station / Stop["MTA Bus Stop 553025"]  main effect                False    -5.478582    0.912429    -6.004396  2.008940e-09     -7.267194     -3.689970
Baseline MLR                         Station / Stop["MTA Bus Stop 553058"]  main effect                False    -1.564157    0.939306    -1.665227  9.590880e-02     -3.405457      0.277142
Baseline MLR                         Station / Stop["MTA Bus Stop 553218"]  main effect                False    -7.713992    0.906652    -8.508214  2.106926e-17     -9.491281     -5.936702
Baseline MLR                         Station / Stop["MTA Bus Stop 553262"]  main effect                False    -2.754479    1.241147    -2.219301  2.649572e-02     -5.187470     -0.321487
Baseline MLR                         Station / Stop["MTA Bus Stop 553264"]  main effect                False    -3.379785    1.092884    -3.092539  1.991730e-03     -5.522140     -1.237431
Baseline MLR                         Station / Stop["MTA Bus Stop 553295"]  main effect                False     2.211092    0.895114     2.470179  1.352638e-02      0.456421      3.965763
Baseline MLR                         Station / Stop["MTA Bus Stop 553349"]  main effect                False    -0.238306    1.022624    -0.233033  8.157417e-01     -2.242931      1.766320
Baseline MLR                         Station / Stop["MTA Bus Stop 553359"]  main effect                False    -0.926790    1.020668    -0.908023  3.638950e-01     -2.927582      1.074002
Baseline MLR                         Station / Stop["MTA Bus Stop 802104"]  main effect                False    -4.800250    1.115926    -4.301585  1.717068e-05     -6.987773     -2.612726
Baseline MLR                         Station / Stop["MTA Bus Stop 903235"]  main effect                False    -4.949759    0.946829    -5.227723  1.761880e-07     -6.805806     -3.093713
Baseline MLR                         Station / Stop["MTA Bus Stop 905196"]  main effect                False     7.125321    3.300507     2.158856  3.089257e-02      0.655413     13.595229
Baseline MLR                         Station / Stop["MTA Bus Stop 930032"]  main effect                False    -4.815895    0.939466    -5.126202  3.029504e-07     -6.657509     -2.974281
Baseline MLR                                        Time of Day["Evening"]  main effect                False     0.401229    0.127255     3.152957  1.622557e-03      0.151774      0.650684
Baseline MLR                                         Time of Day["Midday"]  main effect                False    -0.232402    0.127715    -1.819692  6.884536e-02     -0.482758      0.017955
Baseline MLR                                        Time of Day["Morning"]  main effect                False    -0.521852    0.123518    -4.224895  2.418497e-05     -0.763983     -0.279722
Baseline MLR                                          Time of Day["Night"]  main effect                False     1.929567    0.158791    12.151580  1.154793e-33      1.618292      2.240842
Baseline MLR                                         Day of Week["Monday"]  main effect                False    -0.277154    0.137707    -2.012628  4.418903e-02     -0.547099     -0.007209
Baseline MLR                                       Day of Week["Saturday"]  main effect                False     0.055690    0.140454     0.396496  6.917505e-01     -0.219640      0.331019
Baseline MLR                                         Day of Week["Sunday"]  main effect                False     0.519497    0.146669     3.541971  3.995350e-04      0.231985      0.807009
Baseline MLR                                       Day of Week["Thursday"]  main effect                False    -0.277090    0.136394    -2.031538  4.223528e-02     -0.544460     -0.009720
Baseline MLR                                        Day of Week["Tuesday"]  main effect                False    -0.241384    0.136563    -1.767565  7.717386e-02     -0.509085      0.026317
Baseline MLR                                      Day of Week["Wednesday"]  main effect                False    -0.099205    0.135898    -0.729997  4.654143e-01     -0.365603      0.167193
Baseline MLR                                        Month of Year["March"]  main effect                False    -0.131770    0.090556    -1.455116  1.456784e-01     -0.309286      0.045745
Baseline MLR                                      Month of Year["October"]  main effect                False     0.202732    0.091980     2.204083  2.754845e-02      0.022425      0.383039
Enhanced MLR                                                     Intercept    intercept                False    22.306607    0.733478    30.412120 8.988501e-192     20.868787     23.744426
Enhanced MLR                                              Passenger Volume  main effect                False    -0.001871    0.000507    -3.686247  2.291759e-04     -0.002865     -0.000876
Enhanced MLR                                             Vehicle Frequency  main effect                False    -1.286542    0.047770   -26.932076 1.200646e-152     -1.380184     -1.192899
Enhanced MLR                         Station / Stop["MTA Bus Stop 100108"]  main effect                False    -1.207568    0.893012    -1.352241  1.763386e-01     -2.958120      0.542984
Enhanced MLR                         Station / Stop["MTA Bus Stop 100118"]  main effect                False    -1.328056    1.057729    -1.255573  2.093095e-01     -3.401497      0.745386
Enhanced MLR                         Station / Stop["MTA Bus Stop 100232"]  main effect                False    -5.468261    1.042850    -5.243574  1.617547e-07     -7.512537     -3.423986
Enhanced MLR                         Station / Stop["MTA Bus Stop 100342"]  main effect                False    -7.195967    0.949640    -7.577573  3.938222e-14     -9.057525     -5.334409
Enhanced MLR                         Station / Stop["MTA Bus Stop 100366"]  main effect                False    -6.056376    0.985670    -6.144425  8.431438e-10     -7.988563     -4.124189
Enhanced MLR                         Station / Stop["MTA Bus Stop 100368"]  main effect                False     0.168177    0.884911     0.190050  8.492752e-01     -1.566494      1.902848
Enhanced MLR                         Station / Stop["MTA Bus Stop 100473"]  main effect                False     1.245001    1.002125     1.242361  2.141420e-01     -0.719442      3.209443
Enhanced MLR                         Station / Stop["MTA Bus Stop 100495"]  main effect                False    -3.319375    1.022913    -3.245023  1.179511e-03     -5.324567     -1.314183
Enhanced MLR                         Station / Stop["MTA Bus Stop 100506"]  main effect                False    -5.500739    1.006918    -5.462948  4.831643e-08     -7.474576     -3.526901
Enhanced MLR                         Station / Stop["MTA Bus Stop 100533"]  main effect                False    -5.733721    1.113354    -5.149954  2.671167e-07     -7.916203     -3.551239
Enhanced MLR                         Station / Stop["MTA Bus Stop 100591"]  main effect                False    -2.422395    1.017908    -2.379779  1.734763e-02     -4.417776     -0.427014
Enhanced MLR                         Station / Stop["MTA Bus Stop 100613"]  main effect                False    -3.216716    1.082129    -2.972580  2.962374e-03     -5.337990     -1.095443
Enhanced MLR                         Station / Stop["MTA Bus Stop 100752"]  main effect                False    -4.679109    0.896415    -5.219802  1.838724e-07     -6.436331     -2.921887
Enhanced MLR                         Station / Stop["MTA Bus Stop 100796"]  main effect                False    -1.565898    0.881220    -1.776966  7.561388e-02     -3.293332      0.161537
Enhanced MLR                         Station / Stop["MTA Bus Stop 101034"]  main effect                False    -5.480706    0.870481    -6.296178  3.220910e-10     -7.187091     -3.774321
Enhanced MLR                         Station / Stop["MTA Bus Stop 101071"]  main effect                False    -6.313468    0.973001    -6.488653  9.205903e-11     -8.220820     -4.406115
Enhanced MLR                         Station / Stop["MTA Bus Stop 101149"]  main effect                False    -0.676323    0.946929    -0.714228  4.751084e-01     -2.532568      1.179921
Enhanced MLR                         Station / Stop["MTA Bus Stop 101275"]  main effect                False    -4.113306    1.152283    -3.569701  3.596025e-04     -6.372100     -1.854512
Enhanced MLR                         Station / Stop["MTA Bus Stop 101378"]  main effect                False    -4.631265    0.900116    -5.145189  2.739626e-07     -6.395742     -2.866789
Enhanced MLR                         Station / Stop["MTA Bus Stop 101499"]  main effect                False    -6.611346    1.059492    -6.240108  4.608023e-10     -8.688245     -4.534448
Enhanced MLR                         Station / Stop["MTA Bus Stop 101759"]  main effect                False    -1.994414    1.003543    -1.987371  4.691722e-02     -3.961637     -0.027190
Enhanced MLR                         Station / Stop["MTA Bus Stop 101770"]  main effect                False    -0.840063    0.950000    -0.884277  3.765748e-01     -2.702326      1.022200
Enhanced MLR                         Station / Stop["MTA Bus Stop 101933"]  main effect                False    -1.574236    0.887135    -1.774516  7.601799e-02     -3.313268      0.164795
Enhanced MLR                         Station / Stop["MTA Bus Stop 102145"]  main effect                False    -4.217435    1.064730    -3.961036  7.530963e-05     -6.304601     -2.130268
Enhanced MLR                         Station / Stop["MTA Bus Stop 102187"]  main effect                False    -3.494533    1.028786    -3.396754  6.854106e-04     -5.511238     -1.477827
Enhanced MLR                         Station / Stop["MTA Bus Stop 102308"]  main effect                False    -5.892069    0.870032    -6.772247  1.362842e-11     -7.597572     -4.186566
Enhanced MLR                         Station / Stop["MTA Bus Stop 102666"]  main effect                False    -1.595146    1.001146    -1.593319  1.111303e-01     -3.557670      0.367379
Enhanced MLR                         Station / Stop["MTA Bus Stop 102903"]  main effect                False    -6.922101    0.915309    -7.562586  4.415986e-14     -8.716361     -5.127842
Enhanced MLR                         Station / Stop["MTA Bus Stop 102991"]  main effect                False    -6.907422    0.961747    -7.182162  7.514012e-13     -8.792712     -5.022131
Enhanced MLR                         Station / Stop["MTA Bus Stop 103000"]  main effect                False    -6.082943    1.086961    -5.596287  2.266393e-08     -8.213688     -3.952199
Enhanced MLR                         Station / Stop["MTA Bus Stop 103060"]  main effect                False    -3.229016    0.937110    -3.445718  5.726358e-04     -5.066011     -1.392021
Enhanced MLR                         Station / Stop["MTA Bus Stop 103072"]  main effect                False    -6.341848    0.990091    -6.405320  1.590222e-10     -8.282700     -4.400995
Enhanced MLR                         Station / Stop["MTA Bus Stop 103172"]  main effect                False    -4.886689    1.114442    -4.384876  1.176209e-05     -7.071304     -2.702074
Enhanced MLR                         Station / Stop["MTA Bus Stop 103195"]  main effect                False    -4.721340    0.964798    -4.893605  1.010504e-06     -6.612612     -2.830069
Enhanced MLR                         Station / Stop["MTA Bus Stop 103324"]  main effect                False    -6.886718    1.084288    -6.351374  2.257270e-10     -9.012223     -4.761213
Enhanced MLR                         Station / Stop["MTA Bus Stop 103490"]  main effect                False     4.271994    0.920626     4.640312  3.537319e-06      2.467311      6.076677
Enhanced MLR                         Station / Stop["MTA Bus Stop 103498"]  main effect                False    -6.085700    1.276717    -4.766678  1.907821e-06     -8.588420     -3.582980
Enhanced MLR                         Station / Stop["MTA Bus Stop 103556"]  main effect                False    -4.140860    1.064715    -3.889171  1.014478e-04     -6.227998     -2.053723
Enhanced MLR                         Station / Stop["MTA Bus Stop 103599"]  main effect                False    -5.546372    1.022292    -5.425426  5.960364e-08     -7.550349     -3.542396
Enhanced MLR                         Station / Stop["MTA Bus Stop 103721"]  main effect                False     0.787864    0.894025     0.881255  3.782078e-01     -0.964673      2.540400
Enhanced MLR                         Station / Stop["MTA Bus Stop 103776"]  main effect                False    -3.980367    1.003804    -3.965283  7.398404e-05     -5.948101     -2.012632
Enhanced MLR                         Station / Stop["MTA Bus Stop 103787"]  main effect                False    -6.012651    0.927253    -6.484370  9.469717e-11     -7.830324     -4.194978
Enhanced MLR                         Station / Stop["MTA Bus Stop 104104"]  main effect                False    -4.397289    0.926272    -4.747300  2.099356e-06     -6.213038     -2.581540
Enhanced MLR                         Station / Stop["MTA Bus Stop 104312"]  main effect                False     2.736369    0.964377     2.837446  4.559687e-03      0.845922      4.626816
Enhanced MLR                         Station / Stop["MTA Bus Stop 104492"]  main effect                False    -4.523241    1.121418    -4.033501  5.549191e-05     -6.721532     -2.324950
Enhanced MLR                         Station / Stop["MTA Bus Stop 104526"]  main effect                False    -7.443693    0.938396    -7.932360  2.458753e-15     -9.283209     -5.604177
Enhanced MLR                         Station / Stop["MTA Bus Stop 104681"]  main effect                False    -6.534365    0.974441    -6.705761  2.147631e-11     -8.444539     -4.624192
Enhanced MLR                         Station / Stop["MTA Bus Stop 200129"]  main effect                False    -5.037177    0.961784    -5.237327  1.673041e-07     -6.922540     -3.151814
Enhanced MLR                         Station / Stop["MTA Bus Stop 200144"]  main effect                False    -5.789882    1.025701    -5.644802  1.713472e-08     -7.800541     -3.779222
Enhanced MLR                         Station / Stop["MTA Bus Stop 200273"]  main effect                False    -4.140922    0.977737    -4.235212  2.310382e-05     -6.057556     -2.224287
Enhanced MLR                         Station / Stop["MTA Bus Stop 200278"]  main effect                False    -1.334738    1.186544    -1.124896  2.606689e-01     -3.660694      0.991217
Enhanced MLR                         Station / Stop["MTA Bus Stop 200302"]  main effect                False    -5.266485    0.900715    -5.847005  5.212906e-09     -7.032137     -3.500834
Enhanced MLR                         Station / Stop["MTA Bus Stop 200442"]  main effect                False     3.416835    1.003325     3.405513  6.638296e-04      1.450041      5.383630
Enhanced MLR                         Station / Stop["MTA Bus Stop 200714"]  main effect                False    -5.383087    0.902886    -5.962090  2.602069e-09     -7.152994     -3.613180
Enhanced MLR                         Station / Stop["MTA Bus Stop 200754"]  main effect                False    -2.871544    1.187138    -2.418879  1.559184e-02     -5.198664     -0.544423
Enhanced MLR                         Station / Stop["MTA Bus Stop 200856"]  main effect                False    -3.816266    1.678605    -2.273474  2.302548e-02     -7.106799     -0.525734
Enhanced MLR                         Station / Stop["MTA Bus Stop 201053"]  main effect                False    -5.014054    1.063242    -4.715816  2.450518e-06     -7.098303     -2.929805
Enhanced MLR                         Station / Stop["MTA Bus Stop 201118"]  main effect                False    -4.665724    0.912794    -5.111478  3.274713e-07     -6.455053     -2.876396
Enhanced MLR                         Station / Stop["MTA Bus Stop 201235"]  main effect                False    -4.161935    1.028986    -4.044694  5.291162e-05     -6.179033     -2.144836
Enhanced MLR                         Station / Stop["MTA Bus Stop 201272"]  main effect                False    -4.344195    1.090719    -3.982871  6.872519e-05     -6.482307     -2.206082
Enhanced MLR                         Station / Stop["MTA Bus Stop 201283"]  main effect                False    -4.140732    1.027324    -4.030599  5.618006e-05     -6.154573     -2.126892
Enhanced MLR                         Station / Stop["MTA Bus Stop 201557"]  main effect                False    -5.640472    1.042361    -5.411248  6.450189e-08     -7.683788     -3.597156
Enhanced MLR                         Station / Stop["MTA Bus Stop 201574"]  main effect                False    -3.265379    1.086926    -3.004234  2.671213e-03     -5.396055     -1.134703
Enhanced MLR                         Station / Stop["MTA Bus Stop 201593"]  main effect                False    -2.979433    0.896126    -3.324793  8.890455e-04     -4.736089     -1.222778
Enhanced MLR                         Station / Stop["MTA Bus Stop 201608"]  main effect                False    -0.123512    0.988208    -0.124986  9.005378e-01     -2.060674      1.813649
Enhanced MLR                         Station / Stop["MTA Bus Stop 201611"]  main effect                False    -0.606380    0.949300    -0.638765  5.229949e-01     -2.467271      1.254511
Enhanced MLR                         Station / Stop["MTA Bus Stop 201612"]  main effect                False    -0.073889    0.949618    -0.077809  9.379816e-01     -1.935403      1.787624
Enhanced MLR                         Station / Stop["MTA Bus Stop 201617"]  main effect                False    -3.338253    1.279923    -2.608167  9.120721e-03     -5.847257     -0.829249
Enhanced MLR                         Station / Stop["MTA Bus Stop 202048"]  main effect                False    -5.278459    1.005141    -5.251463  1.550001e-07     -7.248813     -3.308105
Enhanced MLR                         Station / Stop["MTA Bus Stop 202389"]  main effect                False    -4.663169    1.116838    -4.175333  3.008856e-05     -6.852480     -2.473857
Enhanced MLR                         Station / Stop["MTA Bus Stop 202681"]  main effect                False     3.722956    0.947518     3.929168  8.599841e-05      1.865559      5.580353
Enhanced MLR                         Station / Stop["MTA Bus Stop 203382"]  main effect                False    -5.112962    0.935768    -5.463922  4.805313e-08     -6.947327     -3.278598
Enhanced MLR                         Station / Stop["MTA Bus Stop 203674"]  main effect                False     0.748954    0.987359     0.758542  4.481499e-01     -1.186544      2.684451
Enhanced MLR                         Station / Stop["MTA Bus Stop 203698"]  main effect                False    -1.532039    0.916119    -1.672315  9.450347e-02     -3.327886      0.263807
Enhanced MLR                         Station / Stop["MTA Bus Stop 204074"]  main effect                False    -5.067007    1.042103    -4.862290  1.183731e-06     -7.109817     -3.024196
Enhanced MLR                         Station / Stop["MTA Bus Stop 300116"]  main effect                False    -2.982865    1.042835    -2.860343  4.243404e-03     -5.027110     -0.938620
Enhanced MLR                         Station / Stop["MTA Bus Stop 300213"]  main effect                False    -5.133740    1.000135    -5.133048  2.921804e-07     -7.094282     -3.173199
Enhanced MLR                         Station / Stop["MTA Bus Stop 300220"]  main effect                False    -5.332714    0.866471    -6.154519  7.914089e-10     -7.031238     -3.634190
Enhanced MLR                         Station / Stop["MTA Bus Stop 300394"]  main effect                False    -2.335027    1.022057    -2.284634  2.236184e-02     -4.338542     -0.331511
Enhanced MLR                         Station / Stop["MTA Bus Stop 300438"]  main effect                False    -5.918146    0.926254    -6.389332  1.764700e-10     -7.733861     -4.102431
Enhanced MLR                         Station / Stop["MTA Bus Stop 300455"]  main effect                False    -1.557295    0.970077    -1.605332  1.084624e-01     -3.458915      0.344324
Enhanced MLR                         Station / Stop["MTA Bus Stop 300474"]  main effect                False    -3.266880    0.984766    -3.317417  9.128213e-04     -5.197295     -1.336465
Enhanced MLR                         Station / Stop["MTA Bus Stop 300500"]  main effect                False    -5.099665    1.001029    -5.094424  3.582541e-07     -7.061959     -3.137371
Enhanced MLR                         Station / Stop["MTA Bus Stop 300532"]  main effect                False     0.142981    0.931221     0.153541  8.779755e-01     -1.682470      1.968432
Enhanced MLR                         Station / Stop["MTA Bus Stop 300611"]  main effect                False    -1.335291    0.905502    -1.474642  1.403504e-01     -3.110326      0.439744
Enhanced MLR                         Station / Stop["MTA Bus Stop 300662"]  main effect                False    -3.152851    0.908927    -3.468762  5.257724e-04     -4.934600     -1.371102
Enhanced MLR                         Station / Stop["MTA Bus Stop 300690"]  main effect                False    -2.855453    0.991705    -2.879335  3.996313e-03     -4.799470     -0.911435
Enhanced MLR                         Station / Stop["MTA Bus Stop 300740"]  main effect                False    -4.675376    0.978781    -4.776732  1.815179e-06     -6.594059     -2.756693
Enhanced MLR                         Station / Stop["MTA Bus Stop 300769"]  main effect                False    -5.143543    1.086921    -4.732214  2.261122e-06     -7.274210     -3.012876
Enhanced MLR                         Station / Stop["MTA Bus Stop 300809"]  main effect                False    -4.881730    0.971323    -5.025858  5.126713e-07     -6.785792     -2.977668
Enhanced MLR                         Station / Stop["MTA Bus Stop 300814"]  main effect                False    -4.340932    0.900707    -4.819470  1.467421e-06     -6.106568     -2.575296
Enhanced MLR                         Station / Stop["MTA Bus Stop 300886"]  main effect                False    -5.418037    1.272898    -4.256457  2.101977e-05     -7.913271     -2.922803
Enhanced MLR                         Station / Stop["MTA Bus Stop 300890"]  main effect                False    -5.173327    0.927190    -5.579574  2.494296e-08     -6.990877     -3.355777
Enhanced MLR                         Station / Stop["MTA Bus Stop 300900"]  main effect                False    -5.064331    0.986567    -5.133285  2.918131e-07     -6.998276     -3.130386
Enhanced MLR                         Station / Stop["MTA Bus Stop 300922"]  main effect                False    -1.688858    1.229369    -1.373761  1.695567e-01     -4.098761      0.721045
Enhanced MLR                         Station / Stop["MTA Bus Stop 300978"]  main effect                False    -6.360405    0.916915    -6.936743  4.343349e-12     -8.157813     -4.562997
Enhanced MLR                         Station / Stop["MTA Bus Stop 300991"]  main effect                False    -6.015638    0.971194    -6.194066  6.169518e-10     -7.919447     -4.111829
Enhanced MLR                         Station / Stop["MTA Bus Stop 301002"]  main effect                False    -5.515177    0.885986    -6.224901  5.075417e-10     -7.251956     -3.778398
Enhanced MLR                         Station / Stop["MTA Bus Stop 301148"]  main effect                False    -4.976600    0.946194    -5.259601  1.483194e-07     -6.831402     -3.121799
Enhanced MLR                         Station / Stop["MTA Bus Stop 301179"]  main effect                False    -4.022527    0.936649    -4.294591  1.771999e-05     -5.858620     -2.186434
Enhanced MLR                         Station / Stop["MTA Bus Stop 301187"]  main effect                False    -4.993665    0.900319    -5.546549  3.011866e-08     -6.758541     -3.228790
Enhanced MLR                         Station / Stop["MTA Bus Stop 301586"]  main effect                False    -4.101056    1.144804    -3.582321  3.426920e-04     -6.345189     -1.856922
Enhanced MLR                         Station / Stop["MTA Bus Stop 301588"]  main effect                False    -4.430836    0.963843    -4.597050  4.354639e-06     -6.320236     -2.541436
Enhanced MLR                         Station / Stop["MTA Bus Stop 301606"]  main effect                False    -2.651971    0.960352    -2.761457  5.768274e-03     -4.534528     -0.769415
Enhanced MLR                         Station / Stop["MTA Bus Stop 301620"]  main effect                False     0.138765    0.957657     0.144900  8.847936e-01     -1.738509      2.016038
Enhanced MLR                         Station / Stop["MTA Bus Stop 301628"]  main effect                False    -3.313124    0.989658    -3.347747  8.186862e-04     -5.253129     -1.373120
Enhanced MLR                         Station / Stop["MTA Bus Stop 301749"]  main effect                False     0.939354    1.004251     0.935377  3.496238e-01     -1.029257      2.907964
Enhanced MLR                         Station / Stop["MTA Bus Stop 301791"]  main effect                False    -6.066760    0.875076    -6.932836  4.464284e-12     -7.782152     -4.351368
Enhanced MLR                         Station / Stop["MTA Bus Stop 301802"]  main effect                False    -5.051232    0.949819    -5.318099  1.078540e-07     -6.913140     -3.189323
Enhanced MLR                         Station / Stop["MTA Bus Stop 301883"]  main effect                False    -4.393499    0.941528    -4.666351  3.118627e-06     -6.239154     -2.547843
Enhanced MLR                         Station / Stop["MTA Bus Stop 301933"]  main effect                False    -4.341982    0.915916    -4.740591  2.169872e-06     -6.137431     -2.546533
Enhanced MLR                         Station / Stop["MTA Bus Stop 302166"]  main effect                False    -3.824370    0.974285    -3.925307  8.738651e-05     -5.734239     -1.914500
Enhanced MLR                         Station / Stop["MTA Bus Stop 302300"]  main effect                False    -5.114443    0.960325    -5.325739  1.034328e-07     -6.996947     -3.231939
Enhanced MLR                         Station / Stop["MTA Bus Stop 302312"]  main effect                False    -0.561175    1.110951    -0.505130  6.134820e-01     -2.738946      1.616597
Enhanced MLR                         Station / Stop["MTA Bus Stop 302418"]  main effect                False    -3.993070    0.988890    -4.037931  5.445662e-05     -5.931568     -2.054571
Enhanced MLR                         Station / Stop["MTA Bus Stop 302509"]  main effect                False    -4.033578    0.927944    -4.346788  1.399515e-05     -5.852606     -2.214549
Enhanced MLR                         Station / Stop["MTA Bus Stop 302514"]  main effect                False    -5.767508    0.959390    -6.011640  1.921730e-09     -7.648179     -3.886838
Enhanced MLR                         Station / Stop["MTA Bus Stop 302750"]  main effect                False    -3.519086    0.956665    -3.678492  2.362437e-04     -5.394415     -1.643756
Enhanced MLR                         Station / Stop["MTA Bus Stop 302791"]  main effect                False    -1.855897    0.936340    -1.982076  4.750688e-02     -3.691384     -0.020411
Enhanced MLR                         Station / Stop["MTA Bus Stop 302890"]  main effect                False    -2.774545    1.027299    -2.700816  6.932344e-03     -4.788336     -0.760755
Enhanced MLR                         Station / Stop["MTA Bus Stop 303034"]  main effect                False    -3.399835    0.907196    -3.747630  1.798410e-04     -5.178190     -1.621479
Enhanced MLR                         Station / Stop["MTA Bus Stop 303159"]  main effect                False    -5.368714    1.057914    -5.074811  3.971112e-07     -7.442519     -3.294909
Enhanced MLR                         Station / Stop["MTA Bus Stop 303172"]  main effect                False    -5.000228    0.885109    -5.649281  1.669604e-08     -6.735286     -3.265169
Enhanced MLR                         Station / Stop["MTA Bus Stop 303228"]  main effect                False    -5.073076    0.958106    -5.294901  1.224262e-07     -6.951230     -3.194923
Enhanced MLR                         Station / Stop["MTA Bus Stop 303374"]  main effect                False    -5.717806    0.885755    -6.455289  1.146726e-10     -7.454132     -3.981480
Enhanced MLR                         Station / Stop["MTA Bus Stop 303539"]  main effect                False    -4.169321    1.022176    -4.078870  4.571904e-05     -6.173069     -2.165574
Enhanced MLR                         Station / Stop["MTA Bus Stop 303567"]  main effect                False    -4.617809    1.021708    -4.519693  6.286988e-06     -6.620641     -2.614977
Enhanced MLR                         Station / Stop["MTA Bus Stop 303664"]  main effect                False    -5.285018    0.984777    -5.366717  8.255747e-08     -7.215453     -3.354583
Enhanced MLR                         Station / Stop["MTA Bus Stop 303686"]  main effect                False    -4.827495    0.957754    -5.040433  4.752448e-07     -6.704958     -2.950031
Enhanced MLR                         Station / Stop["MTA Bus Stop 303782"]  main effect                False    -3.715986    0.948561    -3.917499  9.025921e-05     -5.575428     -1.856544
Enhanced MLR                         Station / Stop["MTA Bus Stop 303788"]  main effect                False    -2.267778    1.084854    -2.090399  3.661524e-02     -4.394393     -0.141163
Enhanced MLR                         Station / Stop["MTA Bus Stop 303871"]  main effect                False    -3.716746    1.008053    -3.687055  2.284508e-04     -5.692809     -1.740683
Enhanced MLR                         Station / Stop["MTA Bus Stop 303885"]  main effect                False    -2.564754    0.923640    -2.776791  5.503347e-03     -4.375343     -0.754164
Enhanced MLR                         Station / Stop["MTA Bus Stop 303911"]  main effect                False    -3.378516    1.060769    -3.184967  1.453573e-03     -5.457918     -1.299114
Enhanced MLR                         Station / Stop["MTA Bus Stop 303929"]  main effect                False    -4.570815    0.901549    -5.069958  4.073370e-07     -6.338101     -2.803529
Enhanced MLR                         Station / Stop["MTA Bus Stop 303940"]  main effect                False    -6.584279    1.038297    -6.341420  2.407249e-10     -8.619630     -4.548929
Enhanced MLR                         Station / Stop["MTA Bus Stop 303943"]  main effect                False    -5.427723    0.986683    -5.500981  3.900119e-08     -7.361895     -3.493551
Enhanced MLR                         Station / Stop["MTA Bus Stop 303959"]  main effect                False    -3.339258    1.037783    -3.217684  1.297740e-03     -5.373601     -1.304916
Enhanced MLR                         Station / Stop["MTA Bus Stop 303976"]  main effect                False    -3.583043    0.986436    -3.632311  2.827510e-04     -5.516731     -1.649355
Enhanced MLR                         Station / Stop["MTA Bus Stop 303977"]  main effect                False    -5.684077    0.900542    -6.311840  2.912723e-10     -7.449390     -3.918765
Enhanced MLR                         Station / Stop["MTA Bus Stop 304005"]  main effect                False    -2.819103    0.908334    -3.103598  1.918878e-03     -4.599690     -1.038517
Enhanced MLR                         Station / Stop["MTA Bus Stop 304007"]  main effect                False    -3.061392    0.899874    -3.402023  6.723520e-04     -4.825394     -1.297389
Enhanced MLR                         Station / Stop["MTA Bus Stop 304009"]  main effect                False    -4.303409    0.909319    -4.732565  2.257230e-06     -6.085926     -2.520893
Enhanced MLR                         Station / Stop["MTA Bus Stop 304402"]  main effect                False    -6.207158    1.002192    -6.193581  6.188453e-10     -8.171732     -4.242583
Enhanced MLR                         Station / Stop["MTA Bus Stop 304405"]  main effect                False    -5.692198    0.917928    -6.201137  5.899878e-10     -7.491591     -3.892804
Enhanced MLR                         Station / Stop["MTA Bus Stop 304412"]  main effect                False    -5.304382    1.059693    -5.005586  5.694855e-07     -7.381673     -3.227091
Enhanced MLR                         Station / Stop["MTA Bus Stop 304649"]  main effect                False    -0.556838    0.985092    -0.565265  5.719101e-01     -2.487891      1.374215
Enhanced MLR                         Station / Stop["MTA Bus Stop 304710"]  main effect                False    -2.455390    1.021087    -2.404683  1.621036e-02     -4.457003     -0.453776
Enhanced MLR                         Station / Stop["MTA Bus Stop 304984"]  main effect                False    -4.168912    1.046288    -3.984477  6.826304e-05     -6.219927     -2.117897
Enhanced MLR                         Station / Stop["MTA Bus Stop 305015"]  main effect                False    -4.203579    0.977574    -4.300010  1.729326e-05     -6.119896     -2.287262
Enhanced MLR                         Station / Stop["MTA Bus Stop 305050"]  main effect                False    -5.329925    0.991986    -5.372982  7.974936e-08     -7.274493     -3.385356
Enhanced MLR                         Station / Stop["MTA Bus Stop 305057"]  main effect                False    -4.854717    0.965409    -5.028662  5.052569e-07     -6.747187     -2.962247
Enhanced MLR                         Station / Stop["MTA Bus Stop 305060"]  main effect                False    -4.235017    1.023384    -4.138249  3.537578e-05     -6.241133     -2.228901
Enhanced MLR                         Station / Stop["MTA Bus Stop 305066"]  main effect                False    -4.666148    0.992449    -4.701649  2.626337e-06     -6.611623     -2.720672
Enhanced MLR                         Station / Stop["MTA Bus Stop 305230"]  main effect                False    -5.242307    0.949517    -5.521027  3.481828e-08     -7.103622     -3.380991
Enhanced MLR                         Station / Stop["MTA Bus Stop 305312"]  main effect                False    -5.146199    1.019663    -5.046962  4.593461e-07     -7.145021     -3.147378
Enhanced MLR                         Station / Stop["MTA Bus Stop 305367"]  main effect                False    -4.489749    1.001285    -4.483989  7.433974e-06     -6.452544     -2.526953
Enhanced MLR                         Station / Stop["MTA Bus Stop 305388"]  main effect                False    -3.827090    1.001544    -3.821190  1.338722e-04     -5.790394     -1.863786
Enhanced MLR                         Station / Stop["MTA Bus Stop 305610"]  main effect                False    -4.496177    0.952912    -4.718354  2.420245e-06     -6.364149     -2.628205
Enhanced MLR                         Station / Stop["MTA Bus Stop 305618"]  main effect                False    -4.051943    1.003717    -4.036937  5.468724e-05     -6.019507     -2.084379
Enhanced MLR                         Station / Stop["MTA Bus Stop 305632"]  main effect                False    -1.541983    0.972717    -1.585233  1.129553e-01     -3.448778      0.364812
Enhanced MLR                         Station / Stop["MTA Bus Stop 305677"]  main effect                False    -1.846454    0.971048    -1.901507  5.727355e-02     -3.749977      0.057069
Enhanced MLR                         Station / Stop["MTA Bus Stop 305744"]  main effect                False    -4.436161    1.000566    -4.433652  9.395706e-06     -6.397547     -2.474774
Enhanced MLR                         Station / Stop["MTA Bus Stop 305809"]  main effect                False    -4.124540    1.088016    -3.790881  1.512798e-04     -6.257354     -1.991727
Enhanced MLR                         Station / Stop["MTA Bus Stop 305991"]  main effect                False    -5.604630    1.064822    -5.263444  1.452621e-07     -7.691976     -3.517284
Enhanced MLR                         Station / Stop["MTA Bus Stop 306003"]  main effect                False    -6.545769    0.965116    -6.782363  1.271251e-11     -8.437665     -4.653874
Enhanced MLR                         Station / Stop["MTA Bus Stop 306112"]  main effect                False    -0.732239    0.970334    -0.754626  4.504968e-01     -2.634363      1.169884
Enhanced MLR                         Station / Stop["MTA Bus Stop 306160"]  main effect                False    -5.392493    0.961252    -5.609866  2.096229e-08     -7.276813     -3.508173
Enhanced MLR                         Station / Stop["MTA Bus Stop 306332"]  main effect                False    -3.277901    0.937916    -3.494875  4.769973e-04     -5.116477     -1.439325
Enhanced MLR                         Station / Stop["MTA Bus Stop 306333"]  main effect                False    -3.823312    0.938810    -4.072510  4.698313e-05     -5.663639     -1.982985
Enhanced MLR                         Station / Stop["MTA Bus Stop 306344"]  main effect                False    -4.922083    1.001806    -4.913208  9.147801e-07     -6.885901     -2.958264
Enhanced MLR                         Station / Stop["MTA Bus Stop 306373"]  main effect                False     2.583139    1.676754     1.540560  1.234657e-01     -0.703763      5.870041
Enhanced MLR                         Station / Stop["MTA Bus Stop 306558"]  main effect                False    -0.735171    0.958263    -0.767191  4.429918e-01     -2.613633      1.143291
Enhanced MLR                         Station / Stop["MTA Bus Stop 306665"]  main effect                False    -4.964699    1.005882    -4.935666  8.158361e-07     -6.936507     -2.992891
Enhanced MLR                         Station / Stop["MTA Bus Stop 306843"]  main effect                False    -5.023400    0.960849    -5.228085  1.758534e-07     -6.906930     -3.139869
Enhanced MLR                         Station / Stop["MTA Bus Stop 307094"]  main effect                False    -4.744602    0.885236    -5.359703  8.581519e-08     -6.479910     -3.009294
Enhanced MLR                         Station / Stop["MTA Bus Stop 307114"]  main effect                False    -4.515103    0.938640    -4.810258  1.536485e-06     -6.355098     -2.675107
Enhanced MLR                         Station / Stop["MTA Bus Stop 307116"]  main effect                False    -5.498665    0.916690    -5.998392  2.084418e-09     -7.295631     -3.701699
Enhanced MLR                         Station / Stop["MTA Bus Stop 307255"]  main effect                False    -4.975025    0.918733    -5.415094  6.313583e-08     -6.775996     -3.174054
Enhanced MLR                         Station / Stop["MTA Bus Stop 307486"]  main effect                False    -2.774435    0.962753    -2.881772  3.965569e-03     -4.661698     -0.887172
Enhanced MLR                         Station / Stop["MTA Bus Stop 307550"]  main effect                False    -5.527588    1.036930    -5.330725  1.006431e-07     -7.560259     -3.494918
Enhanced MLR                         Station / Stop["MTA Bus Stop 307668"]  main effect                False     0.790502    0.989054     0.799250  4.241704e-01     -1.148319      2.729323
Enhanced MLR                         Station / Stop["MTA Bus Stop 307680"]  main effect                False    -3.701562    1.037565    -3.567549  3.625636e-04     -5.735477     -1.667648
Enhanced MLR                         Station / Stop["MTA Bus Stop 307709"]  main effect                False    -3.923702    1.528260    -2.567431  1.026453e-02     -6.919515     -0.927889
Enhanced MLR                         Station / Stop["MTA Bus Stop 307728"]  main effect                False    -0.569106    0.912269    -0.623835  5.327547e-01     -2.357407      1.219195
Enhanced MLR                         Station / Stop["MTA Bus Stop 307819"]  main effect                False    -5.263605    0.940841    -5.594577  2.288747e-08     -7.107914     -3.419297
Enhanced MLR                         Station / Stop["MTA Bus Stop 307918"]  main effect                False    -4.822503    0.971956    -4.961647  7.142131e-07     -6.727806     -2.917199
Enhanced MLR                         Station / Stop["MTA Bus Stop 307964"]  main effect                False    -5.128390    0.989960    -5.180401  2.271197e-07     -7.068986     -3.187793
Enhanced MLR                         Station / Stop["MTA Bus Stop 307983"]  main effect                False    -0.876481    0.945299    -0.927200  3.538524e-01     -2.729531      0.976568
Enhanced MLR                         Station / Stop["MTA Bus Stop 308048"]  main effect                False    -1.160977    0.973762    -1.192260  2.331966e-01     -3.069820      0.747865
Enhanced MLR                         Station / Stop["MTA Bus Stop 308123"]  main effect                False    -4.732501    0.900561    -5.255061  1.520117e-07     -6.497849     -2.967152
Enhanced MLR                         Station / Stop["MTA Bus Stop 308229"]  main effect                False    -4.333458    0.892446    -4.855709  1.223607e-06     -6.082900     -2.584017
Enhanced MLR                         Station / Stop["MTA Bus Stop 308254"]  main effect                False    -3.435645    1.149263    -2.989434  2.803925e-03     -5.688519     -1.182772
Enhanced MLR                         Station / Stop["MTA Bus Stop 308325"]  main effect                False    -2.866286    0.972633    -2.946933  3.219215e-03     -4.772917     -0.959654
Enhanced MLR                         Station / Stop["MTA Bus Stop 308334"]  main effect                False    -4.079811    0.868884    -4.695462  2.706860e-06     -5.783065     -2.376558
Enhanced MLR                         Station / Stop["MTA Bus Stop 308361"]  main effect                False    -2.640212    1.113341    -2.371431  1.774420e-02     -4.822669     -0.457755
Enhanced MLR                         Station / Stop["MTA Bus Stop 308425"]  main effect                False    -4.892862    0.890842    -5.492404  4.093601e-08     -6.639158     -3.146566
Enhanced MLR                         Station / Stop["MTA Bus Stop 308443"]  main effect                False    -4.463337    0.935810    -4.769491  1.881448e-06     -6.297784     -2.628890
Enhanced MLR                         Station / Stop["MTA Bus Stop 308563"]  main effect                False    -5.180912    0.972316    -5.328422  1.019226e-07     -7.086922     -3.274903
Enhanced MLR                         Station / Stop["MTA Bus Stop 308566"]  main effect                False    -5.485949    0.958828    -5.721515  1.096024e-08     -7.365519     -3.606380
Enhanced MLR                         Station / Stop["MTA Bus Stop 400110"]  main effect                False     1.448800    0.899592     1.610508  1.073287e-01     -0.314650      3.212251
Enhanced MLR                         Station / Stop["MTA Bus Stop 400116"]  main effect                False     1.467428    0.946331     1.550650  1.210273e-01     -0.387642      3.322498
Enhanced MLR                         Station / Stop["MTA Bus Stop 400154"]  main effect                False    -1.519876    0.917068    -1.657322  9.749589e-02     -3.317583      0.277831
Enhanced MLR                         Station / Stop["MTA Bus Stop 400230"]  main effect                False    -5.968226    0.936077    -6.375787  1.927040e-10     -7.803196     -4.133256
Enhanced MLR                         Station / Stop["MTA Bus Stop 400287"]  main effect                False    -6.461297    0.901008    -7.171190  8.137208e-13     -8.227522     -4.695072
Enhanced MLR                         Station / Stop["MTA Bus Stop 400361"]  main effect                False     0.901194    0.919757     0.979817  3.272077e-01     -0.901785      2.704172
Enhanced MLR                         Station / Stop["MTA Bus Stop 400364"]  main effect                False     1.117354    1.149682     0.971881  3.311408e-01     -1.136341      3.371049
Enhanced MLR                         Station / Stop["MTA Bus Stop 400390"]  main effect                False    -0.883045    1.041096    -0.848188  3.963601e-01     -2.923881      1.157791
Enhanced MLR                         Station / Stop["MTA Bus Stop 400414"]  main effect                False    -1.254643    0.948205    -1.323177  1.858164e-01     -3.113388      0.604102
Enhanced MLR                         Station / Stop["MTA Bus Stop 400419"]  main effect                False    -4.859106    0.947921    -5.126066  3.031814e-07     -6.717294     -3.000918
Enhanced MLR                         Station / Stop["MTA Bus Stop 400623"]  main effect                False    -5.004400    0.936780    -5.342128  9.453401e-08     -6.840750     -3.168051
Enhanced MLR                         Station / Stop["MTA Bus Stop 400649"]  main effect                False    -5.390596    0.972781    -5.541431  3.100877e-08     -7.297516     -3.483677
Enhanced MLR                         Station / Stop["MTA Bus Stop 400771"]  main effect                False    -5.243380    0.909127    -5.767492  8.362533e-09     -7.025520     -3.461240
Enhanced MLR                         Station / Stop["MTA Bus Stop 400772"]  main effect                False    -5.754926    0.927045    -6.207815  5.655836e-10     -7.572192     -3.937660
Enhanced MLR                         Station / Stop["MTA Bus Stop 400843"]  main effect                False    -4.684813    1.020675    -4.589915  4.505735e-06     -6.685619     -2.684006
Enhanced MLR                         Station / Stop["MTA Bus Stop 401031"]  main effect                False    -0.435695    0.937496    -0.464743  6.421290e-01     -2.273447      1.402058
Enhanced MLR                         Station / Stop["MTA Bus Stop 401085"]  main effect                False    -0.674169    0.878205    -0.767666  4.427093e-01     -2.395695      1.047357
Enhanced MLR                         Station / Stop["MTA Bus Stop 401209"]  main effect                False    -1.340998    0.927633    -1.445613  1.483273e-01     -3.159416      0.477420
Enhanced MLR                         Station / Stop["MTA Bus Stop 401252"]  main effect                False    -8.006906    0.905570    -8.841843  1.156316e-18     -9.782074     -6.231738
Enhanced MLR                         Station / Stop["MTA Bus Stop 401258"]  main effect                False    -7.946972    0.988544    -8.039063  1.042692e-15     -9.884793     -6.009150
Enhanced MLR                         Station / Stop["MTA Bus Stop 401271"]  main effect                False    -6.941589    0.951242    -7.297398  3.231574e-13     -8.806286     -5.076891
Enhanced MLR                         Station / Stop["MTA Bus Stop 401286"]  main effect                False    -6.651318    0.949786    -7.002963  2.720895e-12     -8.513162     -4.789474
Enhanced MLR                         Station / Stop["MTA Bus Stop 401377"]  main effect                False    -3.591400    1.009369    -3.558067  3.758806e-04     -5.570043     -1.612758
Enhanced MLR                         Station / Stop["MTA Bus Stop 401413"]  main effect                False    -5.421070    0.874149    -6.201542  5.884811e-10     -7.134644     -3.707496
Enhanced MLR                         Station / Stop["MTA Bus Stop 401492"]  main effect                False    -6.170013    0.947227    -6.513763  7.797711e-11     -8.026841     -4.313185
Enhanced MLR                         Station / Stop["MTA Bus Stop 401543"]  main effect                False    -6.007632    0.982165    -6.116724  1.002651e-09     -7.932947     -4.082316
Enhanced MLR                         Station / Stop["MTA Bus Stop 401565"]  main effect                False    -6.457295    0.979757    -6.590712  4.670650e-11     -8.377890     -4.536700
Enhanced MLR                         Station / Stop["MTA Bus Stop 401624"]  main effect                False    -1.233839    0.984489    -1.253279  2.101430e-01     -3.163710      0.696032
Enhanced MLR                         Station / Stop["MTA Bus Stop 401707"]  main effect                False    -1.351850    0.894852    -1.510696  1.309077e-01     -3.106008      0.402309
Enhanced MLR                         Station / Stop["MTA Bus Stop 401761"]  main effect                False    -2.863821    0.919904    -3.113173  1.857774e-03     -4.667089     -1.060554
Enhanced MLR                         Station / Stop["MTA Bus Stop 401877"]  main effect                False    -2.280164    0.936930    -2.433655  1.497020e-02     -4.116806     -0.443522
Enhanced MLR                         Station / Stop["MTA Bus Stop 402037"]  main effect                False    -5.089143    0.962473    -5.287569  1.274158e-07     -6.975858     -3.202429
Enhanced MLR                         Station / Stop["MTA Bus Stop 402132"]  main effect                False    -3.791845    0.918009    -4.130508  3.658561e-05     -5.591398     -1.992292
Enhanced MLR                         Station / Stop["MTA Bus Stop 402551"]  main effect                False    -7.031261    1.035697    -6.788919  1.215144e-11     -9.061513     -5.001008
Enhanced MLR                         Station / Stop["MTA Bus Stop 402644"]  main effect                False    -0.881298    0.919996    -0.957937  3.381252e-01     -2.684745      0.922149
Enhanced MLR                         Station / Stop["MTA Bus Stop 402659"]  main effect                False    -1.227054    0.928567    -1.321448  1.863918e-01     -3.047303      0.593196
Enhanced MLR                         Station / Stop["MTA Bus Stop 402760"]  main effect                False    -2.590585    1.059352    -2.445442  1.449007e-02     -4.667209     -0.513961
Enhanced MLR                         Station / Stop["MTA Bus Stop 402867"]  main effect                False    -4.865370    0.987082    -4.929045  8.438808e-07     -6.800324     -2.930416
Enhanced MLR                         Station / Stop["MTA Bus Stop 403316"]  main effect                False     0.689811    1.085919     0.635233  5.252958e-01     -1.438891      2.818513
Enhanced MLR                         Station / Stop["MTA Bus Stop 403417"]  main effect                False     1.542762    0.954058     1.617052  1.059088e-01     -0.327457      3.412981
Enhanced MLR                         Station / Stop["MTA Bus Stop 403424"]  main effect                False     4.834865    0.915677     5.280101  1.327004e-07      3.039885      6.629845
Enhanced MLR                         Station / Stop["MTA Bus Stop 403425"]  main effect                False     2.871958    0.902825     3.181079  1.473196e-03      1.102171      4.641746
Enhanced MLR                         Station / Stop["MTA Bus Stop 403526"]  main effect                False     2.247932    0.951064     2.363596  1.812362e-02      0.383582      4.112282
Enhanced MLR                         Station / Stop["MTA Bus Stop 403606"]  main effect                False    -8.032319    0.949458    -8.459903  3.180481e-17     -9.893519     -6.171119
Enhanced MLR                         Station / Stop["MTA Bus Stop 403640"]  main effect                False     9.615416    2.284767     4.208488  2.600550e-05      5.136638     14.094193
Enhanced MLR                         Station / Stop["MTA Bus Stop 403995"]  main effect                False    -7.606655    0.917378    -8.291737  1.309192e-16     -9.404970     -5.808340
Enhanced MLR                         Station / Stop["MTA Bus Stop 404075"]  main effect                False    -1.900375    0.887105    -2.142221  3.220753e-02     -3.639346     -0.161403
Enhanced MLR                         Station / Stop["MTA Bus Stop 404136"]  main effect                False    -6.783566    0.911331    -7.443582  1.087821e-13     -8.570027     -4.997105
Enhanced MLR                         Station / Stop["MTA Bus Stop 404184"]  main effect                False     5.361499    1.002320     5.349087  9.098345e-08      3.396673      7.326325
Enhanced MLR                         Station / Stop["MTA Bus Stop 404208"]  main effect                False     2.147240    0.959174     2.238635  2.520862e-02      0.266993      4.027487
Enhanced MLR                         Station / Stop["MTA Bus Stop 404224"]  main effect                False    -4.706343    0.929594    -5.062792  4.229025e-07     -6.528606     -2.884080
Enhanced MLR                         Station / Stop["MTA Bus Stop 404244"]  main effect                False    -0.560885    0.884879    -0.633854  5.261949e-01     -2.295494      1.173724
Enhanced MLR                         Station / Stop["MTA Bus Stop 404339"]  main effect                False    -1.194911    0.987963    -1.209470  2.265201e-01     -3.131592      0.741770
Enhanced MLR                         Station / Stop["MTA Bus Stop 405103"]  main effect                False    -3.882340    0.844055    -4.599627  4.301257e-06     -5.536922     -2.227757
Enhanced MLR                         Station / Stop["MTA Bus Stop 405337"]  main effect                False    -1.698893    0.919150    -1.848331  6.459341e-02     -3.500682      0.102895
Enhanced MLR                         Station / Stop["MTA Bus Stop 405352"]  main effect                False     0.406687    1.350627     0.301110  7.633388e-01     -2.240916      3.054291
Enhanced MLR                         Station / Stop["MTA Bus Stop 405373"]  main effect                False    -3.614787    0.992291    -3.642870  2.714175e-04     -5.559953     -1.669621
Enhanced MLR                         Station / Stop["MTA Bus Stop 405393"]  main effect                False    -1.913108    0.872359    -2.193027  2.833571e-02     -3.623174     -0.203042
Enhanced MLR                         Station / Stop["MTA Bus Stop 405443"]  main effect                False    -4.687760    1.091929    -4.293099  1.783923e-05     -6.828243     -2.547276
Enhanced MLR                         Station / Stop["MTA Bus Stop 405480"]  main effect                False     2.404353    0.979240     2.455326  1.409801e-02      0.484771      4.323935
Enhanced MLR                         Station / Stop["MTA Bus Stop 405562"]  main effect                False    -5.227531    1.083942    -4.822705  1.443888e-06     -7.352358     -3.102705
Enhanced MLR                         Station / Stop["MTA Bus Stop 405564"]  main effect                False    -4.134943    0.957416    -4.318859  1.588386e-05     -6.011743     -2.258143
Enhanced MLR                         Station / Stop["MTA Bus Stop 450004"]  main effect                False     5.436845    2.278072     2.386600  1.702941e-02      0.971193      9.902497
Enhanced MLR                         Station / Stop["MTA Bus Stop 500118"]  main effect                False    -5.961450    0.911945    -6.537072  6.680382e-11     -7.749115     -4.173785
Enhanced MLR                         Station / Stop["MTA Bus Stop 500266"]  main effect                False    -5.816129    0.888597    -6.545297  6.324811e-11     -7.558025     -4.074233
Enhanced MLR                         Station / Stop["MTA Bus Stop 500271"]  main effect                False    -5.014338    0.887732    -5.648480  1.677369e-08     -6.754540     -3.274137
Enhanced MLR                         Station / Stop["MTA Bus Stop 500368"]  main effect                False     0.841936    0.991638     0.849035  3.958885e-01     -1.101950      2.785822
Enhanced MLR                         Station / Stop["MTA Bus Stop 500377"]  main effect                False    -4.745758    0.897450    -5.288049  1.270836e-07     -6.505008     -2.986508
Enhanced MLR                         Station / Stop["MTA Bus Stop 500457"]  main effect                False    -7.624367    1.003773    -7.595709  3.427669e-14     -9.592041     -5.656694
Enhanced MLR                         Station / Stop["MTA Bus Stop 500465"]  main effect                False    -7.083429    0.964381    -7.345053  2.271166e-13     -8.973884     -5.192975
Enhanced MLR                         Station / Stop["MTA Bus Stop 500487"]  main effect                False    -6.614579    0.952605    -6.943676  4.136631e-12     -8.481949     -4.747210
Enhanced MLR                         Station / Stop["MTA Bus Stop 500504"]  main effect                False    -7.176668    0.951945    -7.538951  5.287609e-14     -9.042744     -5.310591
Enhanced MLR                         Station / Stop["MTA Bus Stop 500509"]  main effect                False     0.743282    0.838314     0.886640  3.753010e-01     -0.900045      2.386610
Enhanced MLR                         Station / Stop["MTA Bus Stop 500563"]  main effect                False    -5.433124    0.908795    -5.978383  2.355875e-09     -7.214615     -3.651634
Enhanced MLR                         Station / Stop["MTA Bus Stop 500975"]  main effect                False     0.876877    1.041322     0.842081  3.997695e-01     -1.164403      2.918157
Enhanced MLR                         Station / Stop["MTA Bus Stop 501005"]  main effect                False    -0.418608    0.945837    -0.442579  6.580830e-01     -2.272711      1.435495
Enhanced MLR                         Station / Stop["MTA Bus Stop 501008"]  main effect                False    -6.021922    0.887310    -6.786719  1.233694e-11     -7.761295     -4.282549
Enhanced MLR                         Station / Stop["MTA Bus Stop 501025"]  main effect                False    -1.521809    0.907024    -1.677805  9.342635e-02     -3.299827      0.256209
Enhanced MLR                         Station / Stop["MTA Bus Stop 501033"]  main effect                False    -5.855134    0.972376    -6.021468  1.809100e-09     -7.761261     -3.949006
Enhanced MLR                         Station / Stop["MTA Bus Stop 501081"]  main effect                False    -2.146424    0.925979    -2.318004  2.047559e-02     -3.961599     -0.331248
Enhanced MLR                         Station / Stop["MTA Bus Stop 501095"]  main effect                False     1.481860    0.887017     1.670610  9.484014e-02     -0.256940      3.220659
Enhanced MLR                         Station / Stop["MTA Bus Stop 501154"]  main effect                False     0.670598    0.937828     0.715054  4.745979e-01     -1.167806      2.509001
Enhanced MLR                         Station / Stop["MTA Bus Stop 501286"]  main effect                False    -0.573275    0.965419    -0.593810  5.526571e-01     -2.465763      1.319213
Enhanced MLR                         Station / Stop["MTA Bus Stop 501324"]  main effect                False    -3.012128    1.035955    -2.907586  3.652878e-03     -5.042887     -0.981369
Enhanced MLR                         Station / Stop["MTA Bus Stop 501335"]  main effect                False    -5.181461    0.935681    -5.537636  3.168536e-08     -7.015655     -3.347266
Enhanced MLR                         Station / Stop["MTA Bus Stop 501343"]  main effect                False    -0.651685    1.005915    -0.647854  5.170993e-01     -2.623557      1.320186
Enhanced MLR                         Station / Stop["MTA Bus Stop 501361"]  main effect                False    -1.061080    0.920932    -1.152180  2.492833e-01     -2.866363      0.744203
Enhanced MLR                         Station / Stop["MTA Bus Stop 501364"]  main effect                False    -0.369858    0.899394    -0.411231  6.809151e-01     -2.132920      1.393203
Enhanced MLR                         Station / Stop["MTA Bus Stop 501373"]  main effect                False    -0.817797    1.007436    -0.811760  4.169547e-01     -2.792651      1.157058
Enhanced MLR                         Station / Stop["MTA Bus Stop 501389"]  main effect                False    -1.962604    0.859958    -2.282209  2.250461e-02     -3.648360     -0.276848
Enhanced MLR                         Station / Stop["MTA Bus Stop 501427"]  main effect                False    -1.389434    1.082044    -1.284083  1.991523e-01     -3.510541      0.731673
Enhanced MLR                         Station / Stop["MTA Bus Stop 501475"]  main effect                False     2.052828    1.059482     1.937577  5.271197e-02     -0.024050      4.129706
Enhanced MLR                         Station / Stop["MTA Bus Stop 501610"]  main effect                False    -2.951353    0.961019    -3.071066  2.140524e-03     -4.835218     -1.067489
Enhanced MLR                         Station / Stop["MTA Bus Stop 501655"]  main effect                False    -1.827712    0.916838    -1.993496  4.624301e-02     -3.624968     -0.030456
Enhanced MLR                         Station / Stop["MTA Bus Stop 501661"]  main effect                False    -4.556234    0.917420    -4.966357  6.971474e-07     -6.354631     -2.757837
Enhanced MLR                         Station / Stop["MTA Bus Stop 501739"]  main effect                False    -2.221644    0.937168    -2.370593  1.778448e-02     -4.058753     -0.384535
Enhanced MLR                         Station / Stop["MTA Bus Stop 501929"]  main effect                False    -5.249516    1.114276    -4.711143  2.507223e-06     -7.433806     -3.065225
Enhanced MLR                         Station / Stop["MTA Bus Stop 502045"]  main effect                False    -5.581675    1.004390    -5.557277  2.833251e-08     -7.550558     -3.612792
Enhanced MLR                         Station / Stop["MTA Bus Stop 502072"]  main effect                False    -4.510938    0.878881    -5.132593  2.928846e-07     -6.233789     -2.788088
Enhanced MLR                         Station / Stop["MTA Bus Stop 502145"]  main effect                False     3.442883    0.964634     3.569109  3.604151e-04      1.551933      5.333833
Enhanced MLR                         Station / Stop["MTA Bus Stop 502165"]  main effect                False    -3.782178    1.017875    -3.715758  2.040548e-04     -5.777496     -1.786860
Enhanced MLR                         Station / Stop["MTA Bus Stop 502168"]  main effect                False    -2.587504    1.017322    -2.543448  1.099616e-02     -4.581736     -0.593272
Enhanced MLR                         Station / Stop["MTA Bus Stop 502261"]  main effect                False     0.202366    0.871639     0.232167  8.164144e-01     -1.506287      1.911019
Enhanced MLR                         Station / Stop["MTA Bus Stop 502367"]  main effect                False    -0.889524    0.936871    -0.949463  3.424157e-01     -2.726052      0.947003
Enhanced MLR                         Station / Stop["MTA Bus Stop 502395"]  main effect                False    -5.556358    0.871929    -6.372487  1.968747e-10     -7.265581     -3.847135
Enhanced MLR                         Station / Stop["MTA Bus Stop 502559"]  main effect                False    -5.826848    0.922089    -6.319184  2.778319e-10     -7.634397     -4.019298
Enhanced MLR                         Station / Stop["MTA Bus Stop 502632"]  main effect                False    -2.126354    1.018315    -2.088111  3.682112e-02     -4.122533     -0.130175
Enhanced MLR                         Station / Stop["MTA Bus Stop 503268"]  main effect                False    -4.678600    1.182598    -3.956206  7.684465e-05     -6.996819     -2.360381
Enhanced MLR                         Station / Stop["MTA Bus Stop 503310"]  main effect                False    -0.367227    1.000957    -0.366876  7.137215e-01     -2.329381      1.594926
Enhanced MLR                         Station / Stop["MTA Bus Stop 503391"]  main effect                False    -2.986627    1.020650    -2.926200  3.441495e-03     -4.987384     -0.985870
Enhanced MLR                         Station / Stop["MTA Bus Stop 503402"]  main effect                False     0.005850    0.906881     0.006450  9.948535e-01     -1.771888      1.783587
Enhanced MLR                         Station / Stop["MTA Bus Stop 503490"]  main effect                False    -1.186635    0.947910    -1.251843  2.106656e-01     -3.044802      0.671532
Enhanced MLR                         Station / Stop["MTA Bus Stop 503533"]  main effect                False    -0.032841    0.941510    -0.034881  9.721756e-01     -1.878462      1.812780
Enhanced MLR                         Station / Stop["MTA Bus Stop 503539"]  main effect                False    -4.057039    0.961097    -4.221258  2.457812e-05     -5.941055     -2.173022
Enhanced MLR                         Station / Stop["MTA Bus Stop 503543"]  main effect                False    -4.934250    1.003215    -4.918437  8.907573e-07     -6.900830     -2.967671
Enhanced MLR                         Station / Stop["MTA Bus Stop 503646"]  main effect                False    -4.855153    0.949937    -5.111027  3.282520e-07     -6.717293     -2.993013
Enhanced MLR                         Station / Stop["MTA Bus Stop 503658"]  main effect                False    -4.101160    0.988027    -4.150858  3.348616e-05     -6.037967     -2.164353
Enhanced MLR                         Station / Stop["MTA Bus Stop 503734"]  main effect                False    -2.476611    0.883917    -2.801858  5.093821e-03     -4.209335     -0.743888
Enhanced MLR                         Station / Stop["MTA Bus Stop 503890"]  main effect                False    -6.073939    0.901357    -6.738663  1.715717e-11     -7.840848     -4.307030
Enhanced MLR                         Station / Stop["MTA Bus Stop 503902"]  main effect                False    -5.594287    1.025530    -5.455019  5.051389e-08     -7.604611     -3.583963
Enhanced MLR                         Station / Stop["MTA Bus Stop 503911"]  main effect                False    -4.193532    0.918435    -4.565953  5.050848e-06     -5.993919     -2.393144
Enhanced MLR                         Station / Stop["MTA Bus Stop 504246"]  main effect                False    -3.611431    0.975520    -3.702059  2.153756e-04     -5.523720     -1.699142
Enhanced MLR                         Station / Stop["MTA Bus Stop 504253"]  main effect                False    -5.159608    0.986452    -5.230471  1.736059e-07     -7.093327     -3.225889
Enhanced MLR                         Station / Stop["MTA Bus Stop 504298"]  main effect                False    -4.450440    0.959039    -4.640519  3.533799e-06     -6.330423     -2.570457
Enhanced MLR                         Station / Stop["MTA Bus Stop 504337"]  main effect                False    -5.252013    0.927955    -5.659771  1.571097e-08     -7.071062     -3.432964
Enhanced MLR                         Station / Stop["MTA Bus Stop 504400"]  main effect                False     0.060467    0.925747     0.065317  9.479234e-01     -1.754254      1.875187
Enhanced MLR                         Station / Stop["MTA Bus Stop 504401"]  main effect                False    -5.366860    0.893107    -6.009203  1.950702e-09     -7.117597     -3.616123
Enhanced MLR                         Station / Stop["MTA Bus Stop 504452"]  main effect                False    -4.428827    0.909291    -4.870639  1.134938e-06     -6.211289     -2.646365
Enhanced MLR                         Station / Stop["MTA Bus Stop 504457"]  main effect                False    -7.271274    0.972914    -7.473703  8.669961e-14     -9.178456     -5.364092
Enhanced MLR                         Station / Stop["MTA Bus Stop 504500"]  main effect                False    -4.211229    0.936704    -4.495797  7.034142e-06     -6.047428     -2.375030
Enhanced MLR                         Station / Stop["MTA Bus Stop 504544"]  main effect                False    -5.877004    1.113674    -5.277133  1.348592e-07     -8.060113     -3.693895
Enhanced MLR                         Station / Stop["MTA Bus Stop 505077"]  main effect                False    -5.073253    0.973555    -5.211059  1.927213e-07     -6.981691     -3.164815
Enhanced MLR                         Station / Stop["MTA Bus Stop 505085"]  main effect                False    -4.493939    1.060628    -4.237055  2.291555e-05     -6.573065     -2.414814
Enhanced MLR                         Station / Stop["MTA Bus Stop 505173"]  main effect                False    -1.651882    0.986608    -1.674305  9.411197e-02     -3.585907      0.282142
Enhanced MLR                         Station / Stop["MTA Bus Stop 550047"]  main effect                False    -5.818511    0.888199    -6.550909  6.092891e-11     -7.559627     -4.077395
Enhanced MLR                         Station / Stop["MTA Bus Stop 550074"]  main effect                False    -0.679357    0.908683    -0.747628  4.547077e-01     -2.460627      1.101913
Enhanced MLR                         Station / Stop["MTA Bus Stop 550112"]  main effect                False    -3.436436    1.044269    -3.290757  1.003753e-03     -5.483493     -1.389379
Enhanced MLR                         Station / Stop["MTA Bus Stop 550140"]  main effect                False    -5.019088    0.924498    -5.428985  5.843186e-08     -6.831361     -3.206815
Enhanced MLR                         Station / Stop["MTA Bus Stop 550178"]  main effect                False    -4.771831    0.985619    -4.841456  1.314450e-06     -6.703917     -2.839744
Enhanced MLR                         Station / Stop["MTA Bus Stop 550182"]  main effect                False     0.719330    0.945633     0.760687  4.468678e-01     -1.134372      2.573033
Enhanced MLR                         Station / Stop["MTA Bus Stop 550192"]  main effect                False    -5.142850    1.001347    -5.135931  2.877518e-07     -7.105769     -3.179932
Enhanced MLR                         Station / Stop["MTA Bus Stop 550194"]  main effect                False    -5.604877    1.059820    -5.288519  1.267587e-07     -7.682418     -3.527337
Enhanced MLR                         Station / Stop["MTA Bus Stop 550235"]  main effect                False    -1.412853    0.908123    -1.555794  1.197988e-01     -3.193025      0.367320
Enhanced MLR                         Station / Stop["MTA Bus Stop 550321"]  main effect                False    -6.033782    0.845898    -7.132988  1.072901e-12     -7.691977     -4.375587
Enhanced MLR                         Station / Stop["MTA Bus Stop 550431"]  main effect                False     3.513151    0.971308     3.616927  3.000612e-04      1.609117      5.417184
Enhanced MLR                         Station / Stop["MTA Bus Stop 550467"]  main effect                False     3.784920    0.935579     4.045539  5.272154e-05      1.950926      5.618914
Enhanced MLR                         Station / Stop["MTA Bus Stop 550503"]  main effect                False    -0.122462    1.677302    -0.073011  9.417992e-01     -3.410438      3.165515
Enhanced MLR                         Station / Stop["MTA Bus Stop 550522"]  main effect                False    -0.582237    0.945899    -0.615538  5.382178e-01     -2.436462      1.271988
Enhanced MLR                         Station / Stop["MTA Bus Stop 550537"]  main effect                False    -4.292313    1.002922    -4.279806  1.893601e-05     -6.258319     -2.326308
Enhanced MLR                         Station / Stop["MTA Bus Stop 550672"]  main effect                False    -6.345252    0.985615    -6.437862  1.285585e-10     -8.277330     -4.413173
Enhanced MLR                         Station / Stop["MTA Bus Stop 550943"]  main effect                False    -5.862402    0.972503    -6.028159  1.736136e-09     -7.768777     -3.956027
Enhanced MLR                         Station / Stop["MTA Bus Stop 550980"]  main effect                False    -1.706771    0.917482    -1.860278  6.288494e-02     -3.505289      0.091748
Enhanced MLR                         Station / Stop["MTA Bus Stop 551021"]  main effect                False    -2.620088    1.040527    -2.518039  1.182146e-02     -4.659809     -0.580366
Enhanced MLR                         Station / Stop["MTA Bus Stop 551023"]  main effect                False    -2.539854    0.976714    -2.600406  9.329438e-03     -4.454484     -0.625223
Enhanced MLR                         Station / Stop["MTA Bus Stop 551024"]  main effect                False    -4.768754    0.935801    -5.095906  3.554713e-07     -6.603184     -2.934325
Enhanced MLR                         Station / Stop["MTA Bus Stop 551044"]  main effect                False    -1.882208    1.687671    -1.115269  2.647705e-01     -5.190511      1.426096
Enhanced MLR                         Station / Stop["MTA Bus Stop 551073"]  main effect                False    -5.617779    0.950509    -5.910285  3.563188e-09     -7.481040     -3.754518
Enhanced MLR                         Station / Stop["MTA Bus Stop 551088"]  main effect                False    -5.796501    1.113763    -5.204431  1.997020e-07     -7.979785     -3.613217
Enhanced MLR                         Station / Stop["MTA Bus Stop 551112"]  main effect                False    -5.571864    0.974775    -5.716050  1.131685e-08     -7.482694     -3.661034
Enhanced MLR                         Station / Stop["MTA Bus Stop 551212"]  main effect                False    -6.221273    0.895700    -6.945709  4.077861e-12     -7.977094     -4.465452
Enhanced MLR                         Station / Stop["MTA Bus Stop 551310"]  main effect                False    -3.985907    1.061085    -3.756443  1.736387e-04     -6.065928     -1.905885
Enhanced MLR                         Station / Stop["MTA Bus Stop 551354"]  main effect                False    -4.284736    1.002824    -4.272672  1.955089e-05     -6.250548     -2.318924
Enhanced MLR                         Station / Stop["MTA Bus Stop 551548"]  main effect                False    -5.804777    1.142020    -5.082903  3.806110e-07     -8.043454     -3.566101
Enhanced MLR                         Station / Stop["MTA Bus Stop 551590"]  main effect                False    -5.309959    0.987441    -5.377496  7.778349e-08     -7.245617     -3.374301
Enhanced MLR                         Station / Stop["MTA Bus Stop 551661"]  main effect                False    -3.314389    0.958286    -3.458663  5.458514e-04     -5.192895     -1.435882
Enhanced MLR                         Station / Stop["MTA Bus Stop 551692"]  main effect                False    -5.291247    0.886401    -5.969362  2.489239e-09     -7.028839     -3.553656
Enhanced MLR                         Station / Stop["MTA Bus Stop 551800"]  main effect                False    -2.037337    0.987819    -2.062460  3.919798e-02     -3.973736     -0.100938
Enhanced MLR                         Station / Stop["MTA Bus Stop 551825"]  main effect                False    -3.272849    0.972357    -3.365891  7.667647e-04     -5.178939     -1.366759
Enhanced MLR                         Station / Stop["MTA Bus Stop 551916"]  main effect                False    -3.926708    0.900689    -4.359673  1.319793e-05     -5.692308     -2.161109
Enhanced MLR                         Station / Stop["MTA Bus Stop 552029"]  main effect                False    -1.434892    0.927291    -1.547402  1.218080e-01     -3.252640      0.382855
Enhanced MLR                         Station / Stop["MTA Bus Stop 552131"]  main effect                False    -4.661506    1.093752    -4.261941  2.051156e-05     -6.805563     -2.517449
Enhanced MLR                         Station / Stop["MTA Bus Stop 552190"]  main effect                False    -5.712142    1.045303    -5.464580  4.787586e-08     -7.761226     -3.663058
Enhanced MLR                         Station / Stop["MTA Bus Stop 552214"]  main effect                False    -6.104254    0.961399    -6.349348  2.287038e-10     -7.988862     -4.219647
Enhanced MLR                         Station / Stop["MTA Bus Stop 552216"]  main effect                False    -5.698088    0.939425    -6.065506  1.378597e-09     -7.539621     -3.856554
Enhanced MLR                         Station / Stop["MTA Bus Stop 552231"]  main effect                False    -6.063614    0.870167    -6.968336  3.476560e-12     -7.769382     -4.357846
Enhanced MLR                         Station / Stop["MTA Bus Stop 552249"]  main effect                False    -5.687737    0.938801    -6.058511  1.439587e-09     -7.528047     -3.847426
Enhanced MLR                         Station / Stop["MTA Bus Stop 552315"]  main effect                False     1.401406    0.861001     1.627648  1.036411e-01     -0.286394      3.089206
Enhanced MLR                         Station / Stop["MTA Bus Stop 552326"]  main effect                False    -0.585692    0.999946    -0.585724  5.580788e-01     -2.545865      1.374480
Enhanced MLR                         Station / Stop["MTA Bus Stop 552356"]  main effect                False    -6.418076    0.951561    -6.744784  1.645333e-11     -8.283400     -4.552752
Enhanced MLR                         Station / Stop["MTA Bus Stop 552378"]  main effect                False    -4.036994    0.962885    -4.192604  2.789098e-05     -5.924515     -2.149474
Enhanced MLR                         Station / Stop["MTA Bus Stop 552380"]  main effect                False    -5.824199    1.007540    -5.780612  7.738371e-09     -7.799257     -3.849141
Enhanced MLR                         Station / Stop["MTA Bus Stop 552381"]  main effect                False    -5.708067    0.922213    -6.189529  6.348773e-10     -7.515861     -3.900273
Enhanced MLR                         Station / Stop["MTA Bus Stop 552393"]  main effect                False    -4.954716    0.930515    -5.324705  1.040212e-07     -6.778784     -3.130649
Enhanced MLR                         Station / Stop["MTA Bus Stop 552484"]  main effect                False    -5.280583    0.939963    -5.617864  2.001881e-08     -7.123171     -3.437995
Enhanced MLR                         Station / Stop["MTA Bus Stop 552960"]  main effect                False    -5.873033    0.890435    -6.595689  4.517475e-11     -7.618533     -4.127533
Enhanced MLR                         Station / Stop["MTA Bus Stop 552994"]  main effect                False    -0.938827    0.985471    -0.952668  3.407886e-01     -2.870624      0.992970
Enhanced MLR                         Station / Stop["MTA Bus Stop 552995"]  main effect                False    -4.749839    1.061122    -4.476241  7.708029e-06     -6.829932     -2.669745
Enhanced MLR                         Station / Stop["MTA Bus Stop 553025"]  main effect                False    -5.611670    0.868687    -6.459947  1.112166e-10     -7.314537     -3.908803
Enhanced MLR                         Station / Stop["MTA Bus Stop 553058"]  main effect                False    -2.078707    0.895082    -2.322365  2.023969e-02     -3.833316     -0.324098
Enhanced MLR                         Station / Stop["MTA Bus Stop 553218"]  main effect                False    -6.931443    0.863460    -8.027520  1.144695e-15     -8.624064     -5.238821
Enhanced MLR                         Station / Stop["MTA Bus Stop 553262"]  main effect                False    -3.774081    1.181346    -3.194729  1.405360e-03     -6.089847     -1.458315
Enhanced MLR                         Station / Stop["MTA Bus Stop 553264"]  main effect                False    -4.476367    1.041173    -4.299348  1.734483e-05     -6.517356     -2.435379
Enhanced MLR                         Station / Stop["MTA Bus Stop 553295"]  main effect                False     1.255818    0.856938     1.465471  1.428340e-01     -0.424018      2.935654
Enhanced MLR                         Station / Stop["MTA Bus Stop 553349"]  main effect                False    -1.114466    0.973265    -1.145080  2.522120e-01     -3.022335      0.793402
Enhanced MLR                         Station / Stop["MTA Bus Stop 553359"]  main effect                False    -0.416252    0.971078    -0.428650  6.681904e-01     -2.319834      1.487329
Enhanced MLR                         Station / Stop["MTA Bus Stop 802104"]  main effect                False    -5.798219    1.062575    -5.456762  5.002284e-08     -7.881160     -3.715277
Enhanced MLR                         Station / Stop["MTA Bus Stop 903235"]  main effect                False    -4.798628    0.900519    -5.328738  1.017464e-07     -6.563895     -3.033362
Enhanced MLR                         Station / Stop["MTA Bus Stop 905196"]  main effect                False     7.584448    3.148835     2.408652  1.603530e-02      1.411858     13.757039
Enhanced MLR                         Station / Stop["MTA Bus Stop 930032"]  main effect                False    -5.213081    0.893931    -5.831638  5.714169e-09     -6.965433     -3.460729
Enhanced MLR                                        Time of Day["Evening"]  main effect                False     0.193503    0.141018     1.372182  1.700475e-01     -0.082932      0.469938
Enhanced MLR                                         Time of Day["Midday"]  main effect                False    -0.653694    0.143933    -4.541647  5.668005e-06     -0.935844     -0.371545
Enhanced MLR                                        Time of Day["Morning"]  main effect                False    -0.866596    0.139316    -6.220375  5.223241e-10     -1.139693     -0.593499
Enhanced MLR                                          Time of Day["Night"]  main effect                False    -0.648436    0.268692    -2.413304  1.583222e-02     -1.175147     -0.121725
Enhanced MLR                                         Day of Week["Monday"]  main effect                False    -0.282632    0.131123    -2.155480  3.115574e-02     -0.539669     -0.025595
Enhanced MLR                                       Day of Week["Saturday"]  main effect                False    -0.117649    0.133880    -0.878763  3.795579e-01     -0.380091      0.144793
Enhanced MLR                                         Day of Week["Sunday"]  main effect                False     0.156097    0.140416     1.111672  2.663144e-01     -0.119158      0.431352
Enhanced MLR                                       Day of Week["Thursday"]  main effect                False    -0.234144    0.129756    -1.804491  7.119407e-02     -0.488501      0.020214
Enhanced MLR                                        Day of Week["Tuesday"]  main effect                False    -0.228456    0.129953    -1.757995  7.878877e-02     -0.483200      0.026287
Enhanced MLR                                      Day of Week["Wednesday"]  main effect                False    -0.065187    0.129324    -0.504061  6.142334e-01     -0.318699      0.188324
Enhanced MLR                                        Month of Year["March"]  main effect                False    -0.142719    0.086218    -1.655339  9.789710e-02     -0.311730      0.026291
Enhanced MLR                                      Month of Year["October"]  main effect                False     0.282788    0.087621     3.227386  1.254584e-03      0.111026      0.454550
Enhanced MLR                          Passenger Volume × Vehicle Frequency     pairwise                False     0.000925    0.000098     9.416661  6.059599e-21      0.000732      0.001117
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Evening"] higher-order                False    -0.000071    0.000119    -0.592747  5.533679e-01     -0.000305      0.000163
Enhanced MLR  Passenger Volume × Vehicle Frequency × Time of Day["Midday"] higher-order                False     0.000247    0.000125     1.978007  4.796408e-02      0.000002      0.000493
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Morning"] higher-order                False     0.000104    0.000116     0.900175  3.680557e-01     -0.000123      0.000332
Enhanced MLR   Passenger Volume × Vehicle Frequency × Time of Day["Night"] higher-order                False     0.001728    0.000188     9.203922  4.390290e-20      0.001360      0.002096
Enhanced MLR                     Passenger Volume × Time of Day["Evening"]     pairwise                 True    -0.001085    0.000614    -1.765751  7.747795e-02     -0.002289      0.000119
Enhanced MLR                      Passenger Volume × Time of Day["Midday"]     pairwise                 True     0.000083    0.000654     0.126743  8.991468e-01     -0.001200      0.001365
Enhanced MLR                     Passenger Volume × Time of Day["Morning"]     pairwise                 True    -0.000650    0.000591    -1.100288  2.712415e-01     -0.001807      0.000508
Enhanced MLR                       Passenger Volume × Time of Day["Night"]     pairwise                 True    -0.002511    0.001070    -2.346591  1.897170e-02     -0.004608     -0.000413
Enhanced MLR                    Vehicle Frequency × Time of Day["Evening"]     pairwise                 True     0.114496    0.057500     1.991225  4.649200e-02      0.001780      0.227213
Enhanced MLR                     Vehicle Frequency × Time of Day["Midday"]     pairwise                 True    -0.026661    0.061106    -0.436303  6.626293e-01     -0.146446      0.093124
Enhanced MLR                    Vehicle Frequency × Time of Day["Morning"]     pairwise                 True     0.048582    0.057553     0.844137  3.986197e-01     -0.064237      0.161401
Enhanced MLR                      Vehicle Frequency × Time of Day["Night"]     pairwise                 True     0.196404    0.073237     2.681750  7.339707e-03      0.052839      0.339970
```

## 5. Experiment arms and evaluation

- Arm A: Traditional MLR (original data, no IQR, no interaction terms)
- Arm B: MLR + IQR (Solution 1 only, no interaction terms)
- Arm D: MLR + Interaction Terms (Solution 2 only, original data, no IQR)
- Arm C: Enhanced MLR (Solution 1 IQR + Solution 2 interaction terms)
- All arms are scored on the same 2000 test observations.

```text
Arm                                                            Model  Training Rows  Test Rows       MSE     RMSE      MAE       R2
  A    Traditional MLR (original data, no IQR, no interaction terms)           8000       2000 14.562409 3.816072 2.821974 0.456519
  B                MLR + IQR (Solution 1 only, no interaction terms)           8000       2000 12.580332 3.546876 2.629301 0.530492
  D MLR + Interaction Terms (Solution 2 only, original data, no IQR)           8000       2000 11.990928 3.462792 2.592126 0.552489
  C     Enhanced MLR (Solution 1 IQR + Solution 2 interaction terms)           8000       2000 11.088105 3.329881 2.473493 0.586183
```


```text
Comparison                                        Question  MSE reduction  RMSE reduction (min)  MAE reduction (min) Outcome for second arm
    A vs B         Effect of IQR control of unusual values       1.982077              0.269196             0.192673            Lower error
    B vs C            Effect of selected interaction terms       1.492227              0.216996             0.155808            Lower error
    A vs C                    Combined workflow comparison       3.474304              0.486192             0.348481            Lower error
    A vs D Effect of interaction terms without IQR control       2.571481              0.353280             0.229848            Lower error
```

- Main reported comparison: Traditional MLR (Arm A) vs Enhanced MLR (Arm C). The table below isolates the interaction terms: "Baseline MLR" is Arm B (MLR + IQR, no interaction terms), not the Traditional MLR.

```text
       Model       MSE     RMSE      MAE       R2
Baseline MLR 12.580332 3.546876 2.629301 0.530492
Enhanced MLR 11.088105 3.329881 2.473493 0.586183
```


```text
Metric  Baseline minus Enhanced  Improvement (%) Better Direction  Enhanced Better
   MSE                 1.492227        11.861584            lower             True
  RMSE                 0.216996         6.117938            lower             True
   MAE                 0.155808         5.925821            lower             True
    R2                -0.055691              NaN           higher             True
```

- Conclusion recorded for this run: Enhanced MLR has lower held-out MSE and RMSE in this experiment.
- Error = actual − predicted. MSE, RMSE, and MAE use raw predictions, including negative values. R2 is the held-out coefficient of determination (1 − SSE/SST on the test observations); it can be negative.
- Metrics for this single-mode model (Bus and Train are fitted separately):

```text
Transport Mode        Model  Test Rows       MSE     RMSE      MAE       R2
           Bus Baseline MLR       2000 12.580332 3.546876 2.629301 0.530492
           Bus Enhanced MLR       2000 11.088105 3.329881 2.473493 0.586183
```

### 5.1 Paired tests on the held-out observations

- Each test observation contributes the difference of its squared errors under two arms (first − second). The Wilcoxon signed-rank test and the paired t-test check whether that difference is centered at zero; α = 0.05.
- Observations from the same station or period may be dependent, which these tests do not model.

```text
Comparison                                        Question  Observations  Mean Squared-Error Difference (first − second)  Median Squared-Error Difference (first − second)                 Test     Statistic      p-value                                                Result
    B vs C            Effect of selected interaction terms          2000                                        1.492227                                          0.202860 Wilcoxon signed-rank 792696.000000 8.610649e-16 Statistically significant at α = 0.05 (C lower error)
    B vs C            Effect of selected interaction terms          2000                                        1.492227                                          0.202860        Paired t-test      8.232015 3.282068e-16 Statistically significant at α = 0.05 (C lower error)
    A vs B         Effect of IQR control of unusual values          2000                                        1.982077                                          0.344359 Wilcoxon signed-rank 765207.000000 8.280620e-20 Statistically significant at α = 0.05 (B lower error)
    A vs B         Effect of IQR control of unusual values          2000                                        1.982077                                          0.344359        Paired t-test      7.267433 5.229287e-13 Statistically significant at α = 0.05 (B lower error)
    A vs C                    Combined workflow comparison          2000                                        3.474304                                          0.614358 Wilcoxon signed-rank 723799.000000 8.886348e-27 Statistically significant at α = 0.05 (C lower error)
    A vs C                    Combined workflow comparison          2000                                        3.474304                                          0.614358        Paired t-test     10.025848 4.084376e-23 Statistically significant at α = 0.05 (C lower error)
    A vs D Effect of interaction terms without IQR control          2000                                        2.571481                                          0.299526 Wilcoxon signed-rank 774044.000000 1.829765e-18 Statistically significant at α = 0.05 (D lower error)
    A vs D Effect of interaction terms without IQR control          2000                                        2.571481                                          0.299526        Paired t-test      8.895122 1.275785e-18 Statistically significant at α = 0.05 (D lower error)
```

### 5.2 Repeated k-fold cross-validation (reviewed training partition only)

- Design: random repeated k-fold, 5 folds × 10 repeats = 50 fitted folds, seed 42. The held-out test observations are never used.
- In every fold the encoding, centering means, and OLS coefficients are re-estimated on that fold's training rows only. IQR review decisions are taken as already recorded on the full training partition.
- The corrected resampled t-test (Nadeau & Bengio, 2003) adjusts the fold-level variance for overlapping training sets.

```text
Metric Better Direction  Baseline Mean  Baseline SD  Enhanced Mean  Enhanced SD  Mean Difference (Baseline − Enhanced)  Folds Where Enhanced Is Better (%)
   MSE            lower      11.134795     0.440121      10.095428     0.395884                               1.039367                               100.0
  RMSE            lower       3.336246     0.065903       3.176734     0.062203                               0.159513                               100.0
   MAE            lower       2.558308     0.044512       2.437014     0.040436                               0.121294                               100.0
    R2           higher       0.555936     0.014712       0.597374     0.013627                              -0.041438                               100.0
```


```text
                       Comparison                                               Test  Folds  Mean MSE Difference (Baseline − Enhanced)  SD of MSE Difference  t Statistic  Degrees of Freedom      p-value                                                Result
B vs C (Baseline vs Enhanced MLR) Corrected resampled t-test (Nadeau & Bengio, 2003)     50                                   1.039367              0.168131    11.897021                  49 4.639503e-16 Statistically significant at α = 0.05 (C lower error)
```

## 6. Multi-Factor Threshold-Based Station Classification

- Seven factors: the six predictors plus the Enhanced MLR predicted waiting time; each carries weight 1/7.
- Multi-Factor Station Score = (sum of the seven severity scores) / 7, evaluated unrounded.
- Predicted-wait severity bands (minutes): ≤ 5.0 = 0; ≤ 8.0 = 1; ≤ 12.0 = 2; above = 3.
- Overall bands: [0, 0.75) Normal Operation; [0.75, 1.5) Minor Delay; [1.5, 2.25) Moderate Delay; [2.25, 3] Severe Delay.
- Numerical factors use reviewed-training quartiles with linear interpolation (≤ Q1 = 0, ≤ Q2 = 1, ≤ Q3 = 2, above = 3; reversed for lower-is-worse). Direction comes from the configured setting, otherwise from the sign of that factor's coefficient in an additive OLS fit on the reviewed training rows (all six factors together, so each effect is measured with the others held constant). A factor whose partial F-test p-value is at least 0.05 has no detectable effect and scores 0 for every value.

```text
           Factor    Q1    Q2    Q3 Direction Configured Direction                                       Direction Source  Adjusted MLR Coefficient  Adjusted Effect p-value  Training Pearson Correlation Status  Training Unique Values
 Passenger Volume 101.0 238.0 478.0    higher                 None Adjusted MLR coefficient (other factors held constant)                  0.001288                 0.000005                     -0.449001  Valid                   950.0
Vehicle Frequency   3.0   4.0   7.0     lower                 None Adjusted MLR coefficient (other factors held constant)                 -1.209326                 0.000000                     -0.577722  Valid                    13.0
```

- Revised classification approved: False. Rationale: not documented.
- Station / Stop, Time of Day, Day of Week, and Month of Year receive no automatic severity scores. Only explicitly approved mappings are applied. Category means are descriptive evidence, not operational severity thresholds.

```text
        Factor            Category  Training Count  Mean Actual Wait  Median Actual Wait      Q1      Q2      Q3  Threshold Variable Direction                                            Mapping Source Status  Severity Score  Derived Severity Score Severity
Station / Stop MTA Bus Stop 100017              21         12.207768             10.4800 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100108              27          8.933630              7.5400 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 100118              14          9.992214             10.3045 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 100232              15         13.367800             11.8220 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100342              21          8.667238              8.6970 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 100366              18          8.899056              8.0485 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 100368              28         10.931433              9.2595 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100473              17         12.742059             12.7680 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100495              16         14.618437             15.2335 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100506              17         12.769588             13.7450 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100533              12         11.837083              9.2255 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100591              16         10.637000              9.7615 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 100613              13         10.966538             10.7520 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 100752              27         10.030856              7.1240 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 100796              29          8.752517              7.4780 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 101034              31         10.932875             10.5090 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 101071              19          7.939842              6.5560 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 101149              21         11.476911             10.9330 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 101275              11         14.450545             14.7620 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 101378              26         10.080087              9.3105 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 101499              14         10.330786             11.1845 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 101759              17         14.189000             14.6830 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 101770              21         15.596863             14.6270 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 101933              28         13.273214             12.3570 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 102145              14         13.628714             14.3355 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 102187              16         17.008883             15.9445 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 102308              31          9.892133              6.8570 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 102666              17         11.994882             11.5530 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 102903              25         11.413200             10.3650 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 102991              20         11.079056              9.8125 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103000              13         10.308163              8.6380 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 103060              22         11.248591             11.2260 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103072              18         10.076444             10.3770 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 103172              12         12.533833             12.3360 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103195              20         12.672150             11.7050 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103324              13          8.435308              7.8940 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 103490              24         12.723250             12.0100 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103498               8         10.362625              9.6755 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 103556              14         13.973661             12.5435 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103599              16         10.903125             11.0120 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103721              27         11.832185             11.2920 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 103776              17         10.444000              8.1780 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 103787              23         10.123005              8.7510 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 104104              23          9.842043              8.3690 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 104312              20         12.309800             11.8510 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 104492              12         16.181344             15.2880 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 104526              22          9.084545              8.2960 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 104681              19          7.813526              7.5360 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 200129              20         11.437150             11.6590 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 200144              16         13.430500             13.2495 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 200273              19         14.277586             12.8570 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 200278              10         16.582400             16.3210 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 200302              27         13.819153             14.8150 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 200442              17         13.210294             12.9890 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 200714              26         11.132154              9.8535 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 200754              10         17.345000             18.2255 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 200856               4         15.824531             13.2150 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 201053              14         13.701643             13.0500 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201118              25         13.522530             12.3310 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201235              16         15.662445             15.4650 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 201272              13         15.459462             15.4310 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 201283              16         14.748320             15.1395 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201557              15         13.784542             14.9160 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201574              13         14.889385             15.7750 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201593              27         12.760000             12.9200 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201608              18         13.881958             12.6800 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201611              21         15.002917             15.5350 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 201612              21         14.519435             14.6140 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 201617               8         15.536141             14.1200 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 202048              17         15.281184             15.5680 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 202389              12         13.902677             14.2070 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 202681              21         15.693571             15.6460 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 203382              23         12.768663             12.0420 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 203674              18         17.536125             18.6795 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 203698              24         11.943750              9.6880 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 204074              15         15.085875             15.1240 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 300116              15         12.046933             11.9210 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 300213              17         10.307882             10.1390 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300220              31          9.620194              8.3480 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300394              16         15.740250             15.3740 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 300438              23          9.094913              8.4620 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300455              19         11.851526             11.9250 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 300474              18          8.666500              7.9630 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300500              17         11.190706             10.6310 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 300532              23         10.745484              8.7550 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300611              26          8.610736              6.9370 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300662              25          8.970880              7.2150 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300690              18         16.667847             15.5490 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 300740              19         13.491322             12.3870 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 300769              13         13.450712             12.0210 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 300809              19         10.588947              9.3800 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300814              26         13.149236             12.2315 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 300886               8          8.698125              7.8040 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300890              23          9.773217              9.2910 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300900              18         11.430778             10.8585 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 300922               9         18.318931             17.7460 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 300978              24          9.038375              8.4750 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 300991              19          9.547105              8.4280 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 301002              28         10.386536              8.1500 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 301148              21          9.574667              7.6070 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 301179              22         12.407136             12.4960 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 301187              26         10.395923              9.6940 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 301586              11         14.493636             13.3810 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 301588              20         12.996100             12.3205 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 301606              20         13.076300             13.1090 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 301620              20         14.100762             12.9855 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 301628              18         15.297674             15.1625 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 301749              17          9.997007              8.8710 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 301791              30          9.448071              8.2290 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 301802              21         11.959006             10.4280 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 301883              22         14.322415             12.8935 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 301933              24          9.599297              7.7715 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 302166              19         13.906632             13.4190 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 302300              20         12.167906             11.8720 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 302312              12         16.089677             16.6255 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 302418              18         14.251562             14.1750 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 302509              23         13.199745             10.0980 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 302514              20         10.721350              9.6860 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 302750              20          9.138206              6.4265 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 302791              22         10.349864              9.5955 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 302890              16         16.801695             16.4165 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 303034              25         10.083365              7.6650 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 303159              14         10.338723              8.6720 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 303172              28          9.914714              9.2450 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 303228              20          6.052150              5.2200 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 303374              28          9.389214              8.5965 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 303539              16         12.994562             12.0105 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 303567              16         14.354758             14.3115 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 303664              18          9.768944              8.5195 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 303686              20          8.874850              8.0170 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 303782              21         14.950958             13.4800 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 303788              13         15.303019             12.7410 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 303871              17         15.940360             15.7590 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 303885              24         16.922135             16.6715 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 303911              14         14.236009             12.0340 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 303929              26         12.039351             10.7280 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 303940              15          9.134333              7.8720 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 303943              18         11.753056             10.8795 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 303959              15         13.436667             12.5140 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 303976              18         13.896736             11.9990 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 303977              26         10.356692              9.8555 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 304005              25         12.085045             10.8140 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 304007              26         12.574005             11.3735 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 304009              25         12.961680             11.7560 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 304402              17          9.998059              8.7890 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 304405              24         10.549125              9.1390 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 304412              14         11.113357              8.5195 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 304649              18         15.075903             13.3465 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 304710              16         16.411687             17.1095 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 304984              15         12.904075             11.3830 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305015              19         13.810007             12.4500 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305050              18         13.271833             12.9945 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305057              20         12.457600             10.9480 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305060              16         14.630953             12.3350 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305066              18         14.423236             14.3025 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305230              21         13.685905             13.6030 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305312              16         12.235070             10.6965 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305367              17         12.801772             10.0200 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305388              17         12.854015             10.1790 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305610              21         13.930768             12.4500 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305618              17         13.601765             13.7710 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305632              19         14.043316             14.4550 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305677              19         12.528579             11.3150 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305744              17         11.325360              8.2340 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305809              13         14.368317             13.9040 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 305991              14         13.440000             13.6055 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306003              20         11.150400             10.9140 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306112              19         13.483789             12.7040 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306160              20         11.957406             11.0205 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306332              22         13.224324             11.0310 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306333              22         13.206597             10.8205 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306344              17          9.827706              8.0920 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 306373               4         19.597000             18.3255 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 306558              20         13.190106             10.7570 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306665              17         13.089654             12.7840 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 306843              20         11.172806             10.4125 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307094              28          9.393500              7.9320 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 307114              22         14.070136             14.0970 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307116              24          8.911292              8.2520 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 307255              24         11.294458             10.2840 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307486              20         15.338213             15.9875 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 307550              15          8.769533              8.2330 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 307668              18          8.318389              7.5185 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 307680              15         11.480008             10.3110 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307709               5         13.345600             12.1340 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307728              25          7.944200              6.7230 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 307819              22         12.032182             11.7085 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307918              19         12.385737             12.2590 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307964              18         14.530833             15.1640 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 307983              21         12.096524             11.5100 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 308048              19         17.218026             17.1010 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 308123              26         12.012500             10.8515 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 308229              27         10.455333              8.1330 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 308254              11         15.752830             17.1440 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 308325              19         15.159283             10.4790 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 308334              31         13.085129             10.9370 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 308361              12         14.600698             11.8240 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 308425              28         14.148429             13.4520 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 308443              22         10.496864              9.4605 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 308563              19         11.628579             10.1310 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 308566              20         11.076313              9.4960 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 400110              27         12.375565             10.8510 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 400116              22         11.918006             11.2635 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 400154              24         12.297750             11.4925 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 400230              22          9.804318              8.0025 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 400287              26          9.691274              8.5505 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 400361              25         10.617680              9.0490 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 400364              11         11.205273             11.2100 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 400390              15          9.977800              9.1950 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 400414              21         10.170476             10.2980 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 400419              21         10.708667              9.8130 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 400623              22         11.864955             11.5795 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 400649              19          7.952263              7.1820 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 400771              25         10.527960              9.6880 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 400772              23         11.216609             11.0160 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 400843              16         13.527070             12.6900 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401031              22         11.267415              9.6605 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401085              29         14.114112             14.2180 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401209              23         13.054918             12.2320 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401252              26          8.702308              8.2060 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 401258              18          9.240444              9.2135 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 401271              21         10.104476              8.9840 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 401286              21         11.300238             10.9300 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401377              17         16.508074             16.5830 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 401413              30         10.798700             10.6135 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401492              21         10.676286              9.3540 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 401543              19         13.308789             13.5220 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401565              19         12.125217             11.1600 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 401624              18         10.158611             10.5955 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 401707              28          9.530464              8.2300 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 401761              24         10.298542              8.8475 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 401877              22         10.054000             10.2140 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 402037              20         13.219350             12.1450 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 402132              24         10.494750              9.5595 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 402551              15          6.638733              6.2120 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 402644              24          9.302250              8.3040 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 402659              24          8.374208              7.6175 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 402760              14         14.518804             12.6465 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 402867              18         11.870556             10.7085 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 403316              13         13.124000             11.7680 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 403417              21         10.833381             10.6530 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 403424              25         15.482970             13.9280 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 403425              27         13.875644             11.5170 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 403526              21         13.566958             11.7470 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 403606              21          8.637857              7.4850 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 403640               2         14.161000             14.1610 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 403995              24          7.090875              6.7665 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 404075              28         11.151643             10.3265 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 404136              25         11.374280             11.2560 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 404184              17         15.079706             14.7080 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 404208              20         14.112062             13.0170 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 404224              23         12.650391             12.7380 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 404244              28         14.175549             13.2165 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 404339              18         10.552611              8.8210 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 405103              36         10.642840              9.0890 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 405337              24         13.113250             12.5485 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 405352               7         21.374179             22.6870 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 405373              18          8.488944              8.1555 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 405393              30         12.244333             11.5500 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 405443              13         15.598923             15.4210 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 405480              19         14.598914             12.6380 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 405562              13         12.210856             10.4750 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 405564              21         16.071476             15.6740 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 450004               2         12.238000             12.2380 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 500118              25         12.464935             10.1820 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 500266              28          9.056188              7.1670 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 500271              28         10.494076              8.9870 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 500368              18          8.203444              8.4120 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 500377              27         13.321481             12.8550 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 500457              17         10.328235             10.1340 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 500465              20         10.938650             10.3115 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 500487              21         11.079911              9.9630 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 500504              21          9.453810              9.7820 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 500509              38          9.294895              8.4895 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 500563              25          8.977040              7.7720 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 500975              15         16.165550             15.2630 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 501005              21         11.965571             10.3690 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 501008              28         10.721964              9.2305 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501025              25         11.550440             11.7090 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 501033              19         10.785684              9.7150 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 501081              23          9.136266              8.2980 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501095              29         10.966655             10.2890 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 501154              22         17.620011             18.8735 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 501286              20         17.657913             17.2885 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 501324              15         11.392067              9.6400 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 501335              22          9.949409              8.2445 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501343              17          9.771647              8.4070 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501361              26          9.206077              8.1020 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501364              28         10.448821              7.7870 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501373              17          9.407882              7.3510 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501389              33          9.313428              7.4170 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501427              13          9.911154              8.4900 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501475              14         15.359937             15.7075 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 501610              20          9.725350              8.4680 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501655              25          9.940405              6.7290 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 501661              24          7.581000              6.2350 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 501739              22         15.380920             15.3875 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 501929              12         12.571500             11.6700 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 502045              17         10.643412              9.6140 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 502072              29         10.250935              8.3690 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 502145              20         14.805712             13.4430 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 502165              16         11.947437             10.9185 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 502168              16         12.156625             11.2755 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 502261              31         11.344262             10.4480 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 502367              23         15.407973             14.4970 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 502395              30          6.920071              5.5695 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 502559              24         13.200458             12.0095 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 502632              16         10.973000              9.1635 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503268              10         14.549000             14.7290 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503310              17         11.363529             11.2670 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503391              16         13.806188             12.8260 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503402              25         14.020770             12.4180 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503490              22          8.836773              7.9110 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 503533              22         11.042545              9.0835 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503539              20          6.774656              5.8990 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 503543              17          6.616471              5.5480 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 503646              21         12.393048             11.4990 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503658              18         13.597722             12.5695 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503734              29         16.653832             18.3220 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 503890              26         10.579923              9.2835 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 503902              16         13.668437             14.6960 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 503911              24         11.420583             11.0530 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504246              19         11.749697             10.2520 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504253              18         11.787729             10.8515 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504298              20         11.964200             10.7280 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504337              23         11.685880              9.4660 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504400              23         12.986913             12.1120 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504401              27         10.816852              9.5660 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504452              25         13.033680             13.7390 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504457              19         10.406947             10.1920 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 504500              22         12.475233             10.5870 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 504544              12         11.462000             11.0070 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 505077              19         13.214434             10.5700 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 505085              14         11.133143             10.7395 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 505173              18          8.795722              7.6520 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 550047              28         10.370643              8.9875 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 550074              25         12.622565             11.0240 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 550112              15         15.509292             15.3270 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 550140              24         12.937302             11.4160 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 550178              18         10.163444              8.9760 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 550182              21         13.791952             13.7210 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 550192              17         10.828765             10.1950 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 550194              14         10.228571              8.8860 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 550235              25         12.201280             11.0780 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 550321              35          6.922000              5.4760 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Bus Stop 550431              19         16.346178             15.2850 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 550467              22         14.802500             15.0330 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 550503               4         20.272281             20.4050 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 550522              21         14.994577             14.6120 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 550537              17         13.374949             12.0090 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 550672              18          8.681778              8.0055 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 550943              19          8.845895              7.7010 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 550980              24         11.035130             10.0965 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551021              15         12.674883              9.5580 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551023              19         11.829474             11.2150 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551024              22         10.052324              7.8620 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 551044               4         12.272750             10.9380 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551073              21         12.107762             10.1070 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551088              12         11.630917             10.6075 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551112              19         12.892105             11.9160 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551212              27         10.852148             10.4410 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551310              14         13.711437             12.5175 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551354              17         12.882831             11.5160 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551548              11          8.931182              8.3830 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 551590              18         11.536278             10.6930 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551661              20         11.470150             10.9525 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551692              28         10.863143             10.9070 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551800              18         13.043896             12.6840 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 551825              19         10.167586              8.1790 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 551916              26         12.450692             10.9590 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552029              23         14.857832             14.1820 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552131              13         15.095538             15.3780 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Bus Stop 552190              15         13.604067             14.7620 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552214              20         11.110050              9.7850 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552216              22         10.774500              9.0980 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 552231              31         10.738387              9.8560 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 552249              22         12.793233             13.7710 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552315              32         12.980941             11.7075 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552326              17         12.451235             12.5770 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552356              21         11.421238             10.9450 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552378              20         13.869013             12.8960 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552380              17         12.593059             11.7000 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552381              24         12.018839             11.0665 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552393              23         12.651478             10.1640 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552484              22         14.035227             12.5725 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552960              28         12.538906             10.1165 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552994              18         12.886222             12.9150 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 552995              14         12.067500             10.3140 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 553025              31          9.672871              9.7790 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 553058              27         10.139593              9.1410 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 553218              32          8.862875              8.4770 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 553262              10         13.852700             13.4080 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 553264              15         14.070617             13.3480 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 553295              35         11.388000             10.9160 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 553349              19         14.637375             14.4960 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 553359              19         13.354105             13.3800 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 802104              14         10.469643             10.1785 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Bus Stop 903235              26         10.959923             10.4085 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 905196               1         13.828000             13.8280 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Bus Stop 930032              27          9.460671              7.6800 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
   Time of Day           Afternoon            1222         10.723957              9.6620 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
   Time of Day             Evening            1639         11.168894             10.1790 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Time of Day              Midday            1640         11.033445             10.2695 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Time of Day             Morning            1817         10.530724              9.6070 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
   Time of Day               Night            1682         15.541770             15.0280 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
   Day of Week              Friday            1159         11.601895             10.4790 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week              Monday            1130         11.336646             10.1670 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week            Saturday            1138         12.572669             11.8185 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week              Sunday            1016         13.465435             12.6450 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week            Thursday            1189         11.301813             10.2180 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week             Tuesday            1176         11.503827             10.2765 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week           Wednesday            1192         11.383374             10.3670 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
 Month of Year                July            2636         11.975031             10.9405 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
 Month of Year               March            2705         11.539848             10.4400 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
 Month of Year             October            2659         12.034394             11.0350 8.01675 10.7745 14.9065 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
```

- Negative predictions keep their raw value in evaluation; only the classification input is floored at zero.
- Label distribution across the 2000 test observations:

```text
Overall Station Classification  Observations
                Moderate Delay          1639
                   Minor Delay           227
                  Severe Delay           134
```

- Unresolved observations (Requires Researcher Decision): 0. They stay in the denominator and their reasons are exported per observation.
- Classification agreement check: each test observation is classified twice, once with the Enhanced MLR predicted wait and once with its actual wait; the other six factors are identical. This shows how prediction error changes the station condition. It does not validate the thresholds against operational standards.

```text
                                 Measure       Value                                                                                Note
                       Test observations 2000.000000                                                                                    
 Observations resolved under both labels 2000.000000        Agreement is computed only where both labels are one of the four conditions.
                     Exact agreement (%)   92.950000                                                                                    
Agreement within one condition level (%)  100.000000                                                                                    
                           Cohen's kappa    0.772818               Chance-corrected agreement; undefined when only one condition occurs.
           Linear-weighted Cohen's kappa    0.783162                                             Partial credit for adjacent conditions.
       Waiting-time factor agreement (%)   64.350000 Agreement of the predicted-wait severity score alone, across all test observations.
```

- Rows: label from the actual wait. Columns: label from the predicted wait.

```text
Label from actual wait  Predicted-wait label: Normal Operation  Predicted-wait label: Minor Delay  Predicted-wait label: Moderate Delay  Predicted-wait label: Severe Delay  Predicted-wait label: Pending configuration
      Normal Operation                                       0                                  0                                     0                                   0                                            0
           Minor Delay                                       0                                182                                    60                                   0                                            0
        Moderate Delay                                       0                                 45                                  1569                                  26                                            0
          Severe Delay                                       0                                  0                                    10                                 108                                            0
 Pending configuration                                       0                                  0                                     0                                   0                                            0
```

- Station summary grouped by `Station / Stop`: 392 stations, 0 test rows without an identifier. It averages classifiable scores for the test period only and is not a real-time station state.

## 7. Environment and reproducibility

- Python 3.13.7; numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, scipy 1.18.1, matplotlib 3.11.2, openpyxl 3.1.5, joblib 1.6.0.
- The bundle stores the source hash, configuration hash, source-code hashes, split membership, review decisions, fitted models, and classification rules.

## 8. Limitations recorded for this run

- Enhanced MLR: at least one term has VIF above 10; individual coefficients are imprecise even if predictions are stable.
- Passenger Volume and Vehicle Frequency must be recorded in windows ending no later than the prediction time; full future-hour totals would leak future information.
- NYC subway: Vehicle Frequency is station-complex service, potentially across multiple platforms; it is not necessarily service on the passenger's platform.
- AC Transit APC: counts may cover only counter-equipped buses. They must not be described as complete fleet service frequency.
- SUNT: repeated vehicle-presence counts are not distinct hourly bus arrivals. Identify service events before calculating Vehicle Frequency.
- Random split placed 392 Station / Stop value(s) in both the training and test partitions. Select the grouped split if repeated Station / Stop observations are dependent.
- Held-out evaluation uses one fixed random holdout of 2000 observations. Paired tests and repeated cross-validation describe variability within this dataset only; they do not establish real-world validity.

These statements describe software behavior on the supplied dataset. They do not establish operational validity of the thresholds or real-world predictive performance.
