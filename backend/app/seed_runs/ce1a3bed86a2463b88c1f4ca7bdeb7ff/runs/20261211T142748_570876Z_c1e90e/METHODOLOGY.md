# Methodology as implemented

Run `20261211T142748_570876Z_c1e90e`, generated 2026-12-11T14:27:56.276069+00:00. Every value below describes this run only.
Use it to align the manuscript with the software; it is not evidence of real-world validity.

## 1. Dataset and provenance

- Source: `C:\Users\clarence\Downloads\MLR-thesis-main\MLR-thesis-main\backend\app\seed_runs\ce1a3bed86a2463b88c1f4ca7bdeb7ff\source.csv` (SHA-256 `d1d59e93dd638e7b…`)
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
- Flagged training observations: 1008.
- Recorded decisions: cap = 1008. `retain_unreviewed` means the observation was kept without an individual decision.
`cap` means the value was automatically capped at the training IQR fence (not a researcher decision).
- Flagged rows are never deleted automatically, and the held-out partition is never reviewed.

```text
             Factor     Q1      Q3    IQR  Lower Bound  Upper Bound
   Passenger Volume 40.000 397.000 357.00      -495.50       932.50
  Vehicle Frequency 10.000  25.000  15.00       -12.50        47.50
Actual Waiting Time  4.425   8.835   4.41        -2.19        15.45
```

## 4. Model specification and estimation

- Both models keep all six predictors as main effects and are estimated by Ordinary Least Squares with an intercept.
- Categorical predictors use training-only reference-category indicators:

```text
     Predictor               Category  Reference                           Encoded Column
Station / Stop   MTA Subway Complex 1       True          (reference; all contrasts zero)
Station / Stop  MTA Subway Complex 10      False  Station / Stop["MTA Subway Complex 10"]
Station / Stop MTA Subway Complex 100      False Station / Stop["MTA Subway Complex 100"]
Station / Stop MTA Subway Complex 101      False Station / Stop["MTA Subway Complex 101"]
Station / Stop MTA Subway Complex 103      False Station / Stop["MTA Subway Complex 103"]
Station / Stop MTA Subway Complex 107      False Station / Stop["MTA Subway Complex 107"]
Station / Stop MTA Subway Complex 108      False Station / Stop["MTA Subway Complex 108"]
Station / Stop MTA Subway Complex 109      False Station / Stop["MTA Subway Complex 109"]
Station / Stop MTA Subway Complex 110      False Station / Stop["MTA Subway Complex 110"]
Station / Stop MTA Subway Complex 111      False Station / Stop["MTA Subway Complex 111"]
Station / Stop MTA Subway Complex 113      False Station / Stop["MTA Subway Complex 113"]
Station / Stop MTA Subway Complex 114      False Station / Stop["MTA Subway Complex 114"]
Station / Stop MTA Subway Complex 118      False Station / Stop["MTA Subway Complex 118"]
Station / Stop MTA Subway Complex 119      False Station / Stop["MTA Subway Complex 119"]
Station / Stop MTA Subway Complex 120      False Station / Stop["MTA Subway Complex 120"]
Station / Stop MTA Subway Complex 122      False Station / Stop["MTA Subway Complex 122"]
Station / Stop MTA Subway Complex 123      False Station / Stop["MTA Subway Complex 123"]
Station / Stop MTA Subway Complex 124      False Station / Stop["MTA Subway Complex 124"]
Station / Stop MTA Subway Complex 125      False Station / Stop["MTA Subway Complex 125"]
Station / Stop MTA Subway Complex 126      False Station / Stop["MTA Subway Complex 126"]
Station / Stop MTA Subway Complex 127      False Station / Stop["MTA Subway Complex 127"]
Station / Stop MTA Subway Complex 129      False Station / Stop["MTA Subway Complex 129"]
Station / Stop  MTA Subway Complex 13      False  Station / Stop["MTA Subway Complex 13"]
Station / Stop MTA Subway Complex 130      False Station / Stop["MTA Subway Complex 130"]
Station / Stop MTA Subway Complex 131      False Station / Stop["MTA Subway Complex 131"]
Station / Stop MTA Subway Complex 133      False Station / Stop["MTA Subway Complex 133"]
Station / Stop MTA Subway Complex 134      False Station / Stop["MTA Subway Complex 134"]
Station / Stop MTA Subway Complex 135      False Station / Stop["MTA Subway Complex 135"]
Station / Stop MTA Subway Complex 136      False Station / Stop["MTA Subway Complex 136"]
Station / Stop MTA Subway Complex 137      False Station / Stop["MTA Subway Complex 137"]
Station / Stop MTA Subway Complex 138      False Station / Stop["MTA Subway Complex 138"]
Station / Stop  MTA Subway Complex 14      False  Station / Stop["MTA Subway Complex 14"]
Station / Stop MTA Subway Complex 141      False Station / Stop["MTA Subway Complex 141"]
Station / Stop MTA Subway Complex 143      False Station / Stop["MTA Subway Complex 143"]
Station / Stop MTA Subway Complex 144      False Station / Stop["MTA Subway Complex 144"]
Station / Stop MTA Subway Complex 145      False Station / Stop["MTA Subway Complex 145"]
Station / Stop MTA Subway Complex 146      False Station / Stop["MTA Subway Complex 146"]
Station / Stop MTA Subway Complex 147      False Station / Stop["MTA Subway Complex 147"]
Station / Stop MTA Subway Complex 149      False Station / Stop["MTA Subway Complex 149"]
Station / Stop MTA Subway Complex 150      False Station / Stop["MTA Subway Complex 150"]
Station / Stop MTA Subway Complex 151      False Station / Stop["MTA Subway Complex 151"]
Station / Stop MTA Subway Complex 152      False Station / Stop["MTA Subway Complex 152"]
Station / Stop MTA Subway Complex 153      False Station / Stop["MTA Subway Complex 153"]
Station / Stop MTA Subway Complex 154      False Station / Stop["MTA Subway Complex 154"]
Station / Stop MTA Subway Complex 155      False Station / Stop["MTA Subway Complex 155"]
Station / Stop MTA Subway Complex 156      False Station / Stop["MTA Subway Complex 156"]
Station / Stop MTA Subway Complex 157      False Station / Stop["MTA Subway Complex 157"]
Station / Stop MTA Subway Complex 158      False Station / Stop["MTA Subway Complex 158"]
Station / Stop MTA Subway Complex 159      False Station / Stop["MTA Subway Complex 159"]
Station / Stop  MTA Subway Complex 16      False  Station / Stop["MTA Subway Complex 16"]
Station / Stop MTA Subway Complex 160      False Station / Stop["MTA Subway Complex 160"]
Station / Stop MTA Subway Complex 162      False Station / Stop["MTA Subway Complex 162"]
Station / Stop MTA Subway Complex 164      False Station / Stop["MTA Subway Complex 164"]
Station / Stop MTA Subway Complex 165      False Station / Stop["MTA Subway Complex 165"]
Station / Stop MTA Subway Complex 167      False Station / Stop["MTA Subway Complex 167"]
Station / Stop MTA Subway Complex 168      False Station / Stop["MTA Subway Complex 168"]
Station / Stop MTA Subway Complex 169      False Station / Stop["MTA Subway Complex 169"]
Station / Stop  MTA Subway Complex 17      False  Station / Stop["MTA Subway Complex 17"]
Station / Stop MTA Subway Complex 173      False Station / Stop["MTA Subway Complex 173"]
Station / Stop MTA Subway Complex 175      False Station / Stop["MTA Subway Complex 175"]
Station / Stop MTA Subway Complex 176      False Station / Stop["MTA Subway Complex 176"]
Station / Stop MTA Subway Complex 177      False Station / Stop["MTA Subway Complex 177"]
Station / Stop MTA Subway Complex 179      False Station / Stop["MTA Subway Complex 179"]
Station / Stop MTA Subway Complex 180      False Station / Stop["MTA Subway Complex 180"]
Station / Stop MTA Subway Complex 181      False Station / Stop["MTA Subway Complex 181"]
Station / Stop MTA Subway Complex 182      False Station / Stop["MTA Subway Complex 182"]
Station / Stop MTA Subway Complex 183      False Station / Stop["MTA Subway Complex 183"]
Station / Stop MTA Subway Complex 185      False Station / Stop["MTA Subway Complex 185"]
Station / Stop MTA Subway Complex 186      False Station / Stop["MTA Subway Complex 186"]
Station / Stop MTA Subway Complex 187      False Station / Stop["MTA Subway Complex 187"]
Station / Stop MTA Subway Complex 188      False Station / Stop["MTA Subway Complex 188"]
Station / Stop MTA Subway Complex 189      False Station / Stop["MTA Subway Complex 189"]
Station / Stop MTA Subway Complex 190      False Station / Stop["MTA Subway Complex 190"]
Station / Stop MTA Subway Complex 191      False Station / Stop["MTA Subway Complex 191"]
Station / Stop MTA Subway Complex 192      False Station / Stop["MTA Subway Complex 192"]
Station / Stop MTA Subway Complex 193      False Station / Stop["MTA Subway Complex 193"]
Station / Stop MTA Subway Complex 194      False Station / Stop["MTA Subway Complex 194"]
Station / Stop MTA Subway Complex 195      False Station / Stop["MTA Subway Complex 195"]
Station / Stop MTA Subway Complex 196      False Station / Stop["MTA Subway Complex 196"]
Station / Stop MTA Subway Complex 197      False Station / Stop["MTA Subway Complex 197"]
Station / Stop MTA Subway Complex 198      False Station / Stop["MTA Subway Complex 198"]
Station / Stop MTA Subway Complex 199      False Station / Stop["MTA Subway Complex 199"]
Station / Stop   MTA Subway Complex 2      False   Station / Stop["MTA Subway Complex 2"]
Station / Stop  MTA Subway Complex 20      False  Station / Stop["MTA Subway Complex 20"]
Station / Stop MTA Subway Complex 200      False Station / Stop["MTA Subway Complex 200"]
Station / Stop MTA Subway Complex 201      False Station / Stop["MTA Subway Complex 201"]
Station / Stop MTA Subway Complex 202      False Station / Stop["MTA Subway Complex 202"]
Station / Stop MTA Subway Complex 203      False Station / Stop["MTA Subway Complex 203"]
Station / Stop MTA Subway Complex 204      False Station / Stop["MTA Subway Complex 204"]
Station / Stop MTA Subway Complex 205      False Station / Stop["MTA Subway Complex 205"]
Station / Stop MTA Subway Complex 206      False Station / Stop["MTA Subway Complex 206"]
Station / Stop MTA Subway Complex 207      False Station / Stop["MTA Subway Complex 207"]
Station / Stop MTA Subway Complex 208      False Station / Stop["MTA Subway Complex 208"]
Station / Stop MTA Subway Complex 209      False Station / Stop["MTA Subway Complex 209"]
Station / Stop MTA Subway Complex 210      False Station / Stop["MTA Subway Complex 210"]
Station / Stop MTA Subway Complex 211      False Station / Stop["MTA Subway Complex 211"]
Station / Stop MTA Subway Complex 212      False Station / Stop["MTA Subway Complex 212"]
Station / Stop MTA Subway Complex 213      False Station / Stop["MTA Subway Complex 213"]
Station / Stop MTA Subway Complex 214      False Station / Stop["MTA Subway Complex 214"]
Station / Stop MTA Subway Complex 215      False Station / Stop["MTA Subway Complex 215"]
Station / Stop MTA Subway Complex 216      False Station / Stop["MTA Subway Complex 216"]
Station / Stop MTA Subway Complex 217      False Station / Stop["MTA Subway Complex 217"]
Station / Stop MTA Subway Complex 218      False Station / Stop["MTA Subway Complex 218"]
Station / Stop  MTA Subway Complex 22      False  Station / Stop["MTA Subway Complex 22"]
Station / Stop MTA Subway Complex 220      False Station / Stop["MTA Subway Complex 220"]
Station / Stop MTA Subway Complex 221      False Station / Stop["MTA Subway Complex 221"]
Station / Stop MTA Subway Complex 222      False Station / Stop["MTA Subway Complex 222"]
Station / Stop MTA Subway Complex 223      False Station / Stop["MTA Subway Complex 223"]
Station / Stop MTA Subway Complex 224      False Station / Stop["MTA Subway Complex 224"]
Station / Stop MTA Subway Complex 225      False Station / Stop["MTA Subway Complex 225"]
Station / Stop MTA Subway Complex 228      False Station / Stop["MTA Subway Complex 228"]
Station / Stop MTA Subway Complex 231      False Station / Stop["MTA Subway Complex 231"]
Station / Stop MTA Subway Complex 232      False Station / Stop["MTA Subway Complex 232"]
Station / Stop MTA Subway Complex 234      False Station / Stop["MTA Subway Complex 234"]
Station / Stop MTA Subway Complex 235      False Station / Stop["MTA Subway Complex 235"]
Station / Stop MTA Subway Complex 236      False Station / Stop["MTA Subway Complex 236"]
Station / Stop MTA Subway Complex 237      False Station / Stop["MTA Subway Complex 237"]
Station / Stop MTA Subway Complex 238      False Station / Stop["MTA Subway Complex 238"]
Station / Stop MTA Subway Complex 240      False Station / Stop["MTA Subway Complex 240"]
Station / Stop MTA Subway Complex 241      False Station / Stop["MTA Subway Complex 241"]
Station / Stop MTA Subway Complex 242      False Station / Stop["MTA Subway Complex 242"]
Station / Stop MTA Subway Complex 243      False Station / Stop["MTA Subway Complex 243"]
Station / Stop MTA Subway Complex 244      False Station / Stop["MTA Subway Complex 244"]
Station / Stop MTA Subway Complex 245      False Station / Stop["MTA Subway Complex 245"]
Station / Stop MTA Subway Complex 246      False Station / Stop["MTA Subway Complex 246"]
Station / Stop MTA Subway Complex 247      False Station / Stop["MTA Subway Complex 247"]
Station / Stop MTA Subway Complex 248      False Station / Stop["MTA Subway Complex 248"]
Station / Stop MTA Subway Complex 249      False Station / Stop["MTA Subway Complex 249"]
Station / Stop MTA Subway Complex 250      False Station / Stop["MTA Subway Complex 250"]
Station / Stop MTA Subway Complex 251      False Station / Stop["MTA Subway Complex 251"]
Station / Stop MTA Subway Complex 252      False Station / Stop["MTA Subway Complex 252"]
Station / Stop MTA Subway Complex 253      False Station / Stop["MTA Subway Complex 253"]
Station / Stop MTA Subway Complex 254      False Station / Stop["MTA Subway Complex 254"]
Station / Stop MTA Subway Complex 255      False Station / Stop["MTA Subway Complex 255"]
Station / Stop MTA Subway Complex 256      False Station / Stop["MTA Subway Complex 256"]
Station / Stop MTA Subway Complex 257      False Station / Stop["MTA Subway Complex 257"]
Station / Stop MTA Subway Complex 258      False Station / Stop["MTA Subway Complex 258"]
Station / Stop MTA Subway Complex 259      False Station / Stop["MTA Subway Complex 259"]
Station / Stop  MTA Subway Complex 26      False  Station / Stop["MTA Subway Complex 26"]
Station / Stop MTA Subway Complex 260      False Station / Stop["MTA Subway Complex 260"]
Station / Stop MTA Subway Complex 261      False Station / Stop["MTA Subway Complex 261"]
Station / Stop MTA Subway Complex 262      False Station / Stop["MTA Subway Complex 262"]
Station / Stop MTA Subway Complex 263      False Station / Stop["MTA Subway Complex 263"]
Station / Stop MTA Subway Complex 264      False Station / Stop["MTA Subway Complex 264"]
Station / Stop MTA Subway Complex 265      False Station / Stop["MTA Subway Complex 265"]
Station / Stop MTA Subway Complex 266      False Station / Stop["MTA Subway Complex 266"]
Station / Stop MTA Subway Complex 268      False Station / Stop["MTA Subway Complex 268"]
Station / Stop MTA Subway Complex 269      False Station / Stop["MTA Subway Complex 269"]
Station / Stop MTA Subway Complex 270      False Station / Stop["MTA Subway Complex 270"]
Station / Stop MTA Subway Complex 271      False Station / Stop["MTA Subway Complex 271"]
Station / Stop MTA Subway Complex 272      False Station / Stop["MTA Subway Complex 272"]
Station / Stop MTA Subway Complex 273      False Station / Stop["MTA Subway Complex 273"]
Station / Stop MTA Subway Complex 276      False Station / Stop["MTA Subway Complex 276"]
Station / Stop MTA Subway Complex 277      False Station / Stop["MTA Subway Complex 277"]
Station / Stop MTA Subway Complex 278      False Station / Stop["MTA Subway Complex 278"]
Station / Stop MTA Subway Complex 279      False Station / Stop["MTA Subway Complex 279"]
Station / Stop  MTA Subway Complex 28      False  Station / Stop["MTA Subway Complex 28"]
Station / Stop MTA Subway Complex 280      False Station / Stop["MTA Subway Complex 280"]
Station / Stop MTA Subway Complex 282      False Station / Stop["MTA Subway Complex 282"]
Station / Stop MTA Subway Complex 283      False Station / Stop["MTA Subway Complex 283"]
Station / Stop MTA Subway Complex 284      False Station / Stop["MTA Subway Complex 284"]
Station / Stop MTA Subway Complex 286      False Station / Stop["MTA Subway Complex 286"]
Station / Stop MTA Subway Complex 287      False Station / Stop["MTA Subway Complex 287"]
Station / Stop MTA Subway Complex 288      False Station / Stop["MTA Subway Complex 288"]
Station / Stop MTA Subway Complex 289      False Station / Stop["MTA Subway Complex 289"]
Station / Stop MTA Subway Complex 290      False Station / Stop["MTA Subway Complex 290"]
Station / Stop MTA Subway Complex 291      False Station / Stop["MTA Subway Complex 291"]
Station / Stop MTA Subway Complex 292      False Station / Stop["MTA Subway Complex 292"]
Station / Stop MTA Subway Complex 293      False Station / Stop["MTA Subway Complex 293"]
Station / Stop MTA Subway Complex 294      False Station / Stop["MTA Subway Complex 294"]
Station / Stop MTA Subway Complex 295      False Station / Stop["MTA Subway Complex 295"]
Station / Stop MTA Subway Complex 296      False Station / Stop["MTA Subway Complex 296"]
Station / Stop MTA Subway Complex 297      False Station / Stop["MTA Subway Complex 297"]
Station / Stop MTA Subway Complex 298      False Station / Stop["MTA Subway Complex 298"]
Station / Stop MTA Subway Complex 299      False Station / Stop["MTA Subway Complex 299"]
Station / Stop   MTA Subway Complex 3      False   Station / Stop["MTA Subway Complex 3"]
Station / Stop  MTA Subway Complex 30      False  Station / Stop["MTA Subway Complex 30"]
Station / Stop MTA Subway Complex 300      False Station / Stop["MTA Subway Complex 300"]
Station / Stop MTA Subway Complex 301      False Station / Stop["MTA Subway Complex 301"]
Station / Stop MTA Subway Complex 303      False Station / Stop["MTA Subway Complex 303"]
Station / Stop MTA Subway Complex 304      False Station / Stop["MTA Subway Complex 304"]
Station / Stop MTA Subway Complex 305      False Station / Stop["MTA Subway Complex 305"]
Station / Stop MTA Subway Complex 306      False Station / Stop["MTA Subway Complex 306"]
Station / Stop MTA Subway Complex 307      False Station / Stop["MTA Subway Complex 307"]
Station / Stop MTA Subway Complex 308      False Station / Stop["MTA Subway Complex 308"]
Station / Stop MTA Subway Complex 309      False Station / Stop["MTA Subway Complex 309"]
Station / Stop  MTA Subway Complex 31      False  Station / Stop["MTA Subway Complex 31"]
Station / Stop MTA Subway Complex 310      False Station / Stop["MTA Subway Complex 310"]
Station / Stop MTA Subway Complex 311      False Station / Stop["MTA Subway Complex 311"]
Station / Stop MTA Subway Complex 312      False Station / Stop["MTA Subway Complex 312"]
Station / Stop MTA Subway Complex 313      False Station / Stop["MTA Subway Complex 313"]
Station / Stop MTA Subway Complex 314      False Station / Stop["MTA Subway Complex 314"]
Station / Stop MTA Subway Complex 316      False Station / Stop["MTA Subway Complex 316"]
Station / Stop MTA Subway Complex 318      False Station / Stop["MTA Subway Complex 318"]
Station / Stop MTA Subway Complex 319      False Station / Stop["MTA Subway Complex 319"]
Station / Stop  MTA Subway Complex 32      False  Station / Stop["MTA Subway Complex 32"]
Station / Stop MTA Subway Complex 320      False Station / Stop["MTA Subway Complex 320"]
Station / Stop MTA Subway Complex 321      False Station / Stop["MTA Subway Complex 321"]
Station / Stop MTA Subway Complex 323      False Station / Stop["MTA Subway Complex 323"]
Station / Stop MTA Subway Complex 324      False Station / Stop["MTA Subway Complex 324"]
Station / Stop MTA Subway Complex 325      False Station / Stop["MTA Subway Complex 325"]
Station / Stop MTA Subway Complex 326      False Station / Stop["MTA Subway Complex 326"]
Station / Stop MTA Subway Complex 327      False Station / Stop["MTA Subway Complex 327"]
Station / Stop MTA Subway Complex 328      False Station / Stop["MTA Subway Complex 328"]
Station / Stop MTA Subway Complex 329      False Station / Stop["MTA Subway Complex 329"]
Station / Stop  MTA Subway Complex 33      False  Station / Stop["MTA Subway Complex 33"]
Station / Stop MTA Subway Complex 333      False Station / Stop["MTA Subway Complex 333"]
Station / Stop MTA Subway Complex 334      False Station / Stop["MTA Subway Complex 334"]
Station / Stop MTA Subway Complex 336      False Station / Stop["MTA Subway Complex 336"]
Station / Stop MTA Subway Complex 337      False Station / Stop["MTA Subway Complex 337"]
Station / Stop MTA Subway Complex 339      False Station / Stop["MTA Subway Complex 339"]
Station / Stop  MTA Subway Complex 34      False  Station / Stop["MTA Subway Complex 34"]
Station / Stop MTA Subway Complex 340      False Station / Stop["MTA Subway Complex 340"]
Station / Stop MTA Subway Complex 341      False Station / Stop["MTA Subway Complex 341"]
Station / Stop MTA Subway Complex 343      False Station / Stop["MTA Subway Complex 343"]
Station / Stop MTA Subway Complex 344      False Station / Stop["MTA Subway Complex 344"]
Station / Stop MTA Subway Complex 345      False Station / Stop["MTA Subway Complex 345"]
Station / Stop MTA Subway Complex 346      False Station / Stop["MTA Subway Complex 346"]
Station / Stop MTA Subway Complex 347      False Station / Stop["MTA Subway Complex 347"]
Station / Stop MTA Subway Complex 348      False Station / Stop["MTA Subway Complex 348"]
Station / Stop MTA Subway Complex 349      False Station / Stop["MTA Subway Complex 349"]
Station / Stop  MTA Subway Complex 35      False  Station / Stop["MTA Subway Complex 35"]
Station / Stop MTA Subway Complex 350      False Station / Stop["MTA Subway Complex 350"]
Station / Stop MTA Subway Complex 351      False Station / Stop["MTA Subway Complex 351"]
Station / Stop MTA Subway Complex 352      False Station / Stop["MTA Subway Complex 352"]
Station / Stop MTA Subway Complex 353      False Station / Stop["MTA Subway Complex 353"]
Station / Stop MTA Subway Complex 354      False Station / Stop["MTA Subway Complex 354"]
Station / Stop MTA Subway Complex 355      False Station / Stop["MTA Subway Complex 355"]
Station / Stop MTA Subway Complex 356      False Station / Stop["MTA Subway Complex 356"]
Station / Stop MTA Subway Complex 357      False Station / Stop["MTA Subway Complex 357"]
Station / Stop MTA Subway Complex 358      False Station / Stop["MTA Subway Complex 358"]
Station / Stop MTA Subway Complex 359      False Station / Stop["MTA Subway Complex 359"]
Station / Stop  MTA Subway Complex 36      False  Station / Stop["MTA Subway Complex 36"]
Station / Stop MTA Subway Complex 360      False Station / Stop["MTA Subway Complex 360"]
Station / Stop MTA Subway Complex 361      False Station / Stop["MTA Subway Complex 361"]
Station / Stop MTA Subway Complex 362      False Station / Stop["MTA Subway Complex 362"]
Station / Stop MTA Subway Complex 363      False Station / Stop["MTA Subway Complex 363"]
Station / Stop MTA Subway Complex 364      False Station / Stop["MTA Subway Complex 364"]
Station / Stop MTA Subway Complex 365      False Station / Stop["MTA Subway Complex 365"]
Station / Stop MTA Subway Complex 366      False Station / Stop["MTA Subway Complex 366"]
Station / Stop MTA Subway Complex 367      False Station / Stop["MTA Subway Complex 367"]
Station / Stop MTA Subway Complex 368      False Station / Stop["MTA Subway Complex 368"]
Station / Stop MTA Subway Complex 369      False Station / Stop["MTA Subway Complex 369"]
Station / Stop  MTA Subway Complex 37      False  Station / Stop["MTA Subway Complex 37"]
Station / Stop MTA Subway Complex 370      False Station / Stop["MTA Subway Complex 370"]
Station / Stop MTA Subway Complex 371      False Station / Stop["MTA Subway Complex 371"]
Station / Stop MTA Subway Complex 372      False Station / Stop["MTA Subway Complex 372"]
Station / Stop MTA Subway Complex 373      False Station / Stop["MTA Subway Complex 373"]
Station / Stop MTA Subway Complex 374      False Station / Stop["MTA Subway Complex 374"]
Station / Stop MTA Subway Complex 375      False Station / Stop["MTA Subway Complex 375"]
Station / Stop MTA Subway Complex 376      False Station / Stop["MTA Subway Complex 376"]
Station / Stop MTA Subway Complex 377      False Station / Stop["MTA Subway Complex 377"]
Station / Stop MTA Subway Complex 378      False Station / Stop["MTA Subway Complex 378"]
Station / Stop MTA Subway Complex 379      False Station / Stop["MTA Subway Complex 379"]
Station / Stop  MTA Subway Complex 38      False  Station / Stop["MTA Subway Complex 38"]
Station / Stop MTA Subway Complex 380      False Station / Stop["MTA Subway Complex 380"]
Station / Stop MTA Subway Complex 381      False Station / Stop["MTA Subway Complex 381"]
Station / Stop MTA Subway Complex 382      False Station / Stop["MTA Subway Complex 382"]
Station / Stop MTA Subway Complex 383      False Station / Stop["MTA Subway Complex 383"]
Station / Stop MTA Subway Complex 384      False Station / Stop["MTA Subway Complex 384"]
Station / Stop MTA Subway Complex 385      False Station / Stop["MTA Subway Complex 385"]
Station / Stop MTA Subway Complex 386      False Station / Stop["MTA Subway Complex 386"]
Station / Stop MTA Subway Complex 387      False Station / Stop["MTA Subway Complex 387"]
Station / Stop MTA Subway Complex 388      False Station / Stop["MTA Subway Complex 388"]
Station / Stop  MTA Subway Complex 39      False  Station / Stop["MTA Subway Complex 39"]
Station / Stop MTA Subway Complex 391      False Station / Stop["MTA Subway Complex 391"]
Station / Stop MTA Subway Complex 392      False Station / Stop["MTA Subway Complex 392"]
Station / Stop MTA Subway Complex 393      False Station / Stop["MTA Subway Complex 393"]
Station / Stop MTA Subway Complex 394      False Station / Stop["MTA Subway Complex 394"]
Station / Stop MTA Subway Complex 395      False Station / Stop["MTA Subway Complex 395"]
Station / Stop MTA Subway Complex 396      False Station / Stop["MTA Subway Complex 396"]
Station / Stop MTA Subway Complex 397      False Station / Stop["MTA Subway Complex 397"]
Station / Stop MTA Subway Complex 398      False Station / Stop["MTA Subway Complex 398"]
Station / Stop MTA Subway Complex 399      False Station / Stop["MTA Subway Complex 399"]
Station / Stop   MTA Subway Complex 4      False   Station / Stop["MTA Subway Complex 4"]
Station / Stop MTA Subway Complex 403      False Station / Stop["MTA Subway Complex 403"]
Station / Stop MTA Subway Complex 404      False Station / Stop["MTA Subway Complex 404"]
Station / Stop MTA Subway Complex 405      False Station / Stop["MTA Subway Complex 405"]
Station / Stop MTA Subway Complex 407      False Station / Stop["MTA Subway Complex 407"]
Station / Stop MTA Subway Complex 409      False Station / Stop["MTA Subway Complex 409"]
Station / Stop  MTA Subway Complex 41      False  Station / Stop["MTA Subway Complex 41"]
Station / Stop MTA Subway Complex 413      False Station / Stop["MTA Subway Complex 413"]
Station / Stop MTA Subway Complex 414      False Station / Stop["MTA Subway Complex 414"]
Station / Stop MTA Subway Complex 416      False Station / Stop["MTA Subway Complex 416"]
Station / Stop MTA Subway Complex 417      False Station / Stop["MTA Subway Complex 417"]
Station / Stop MTA Subway Complex 418      False Station / Stop["MTA Subway Complex 418"]
Station / Stop MTA Subway Complex 419      False Station / Stop["MTA Subway Complex 419"]
Station / Stop  MTA Subway Complex 42      False  Station / Stop["MTA Subway Complex 42"]
Station / Stop MTA Subway Complex 420      False Station / Stop["MTA Subway Complex 420"]
Station / Stop MTA Subway Complex 421      False Station / Stop["MTA Subway Complex 421"]
Station / Stop MTA Subway Complex 422      False Station / Stop["MTA Subway Complex 422"]
Station / Stop MTA Subway Complex 423      False Station / Stop["MTA Subway Complex 423"]
Station / Stop MTA Subway Complex 424      False Station / Stop["MTA Subway Complex 424"]
Station / Stop MTA Subway Complex 425      False Station / Stop["MTA Subway Complex 425"]
Station / Stop MTA Subway Complex 426      False Station / Stop["MTA Subway Complex 426"]
Station / Stop MTA Subway Complex 427      False Station / Stop["MTA Subway Complex 427"]
Station / Stop MTA Subway Complex 428      False Station / Stop["MTA Subway Complex 428"]
Station / Stop MTA Subway Complex 429      False Station / Stop["MTA Subway Complex 429"]
Station / Stop  MTA Subway Complex 43      False  Station / Stop["MTA Subway Complex 43"]
Station / Stop MTA Subway Complex 430      False Station / Stop["MTA Subway Complex 430"]
Station / Stop MTA Subway Complex 431      False Station / Stop["MTA Subway Complex 431"]
Station / Stop MTA Subway Complex 432      False Station / Stop["MTA Subway Complex 432"]
Station / Stop MTA Subway Complex 433      False Station / Stop["MTA Subway Complex 433"]
Station / Stop MTA Subway Complex 434      False Station / Stop["MTA Subway Complex 434"]
Station / Stop MTA Subway Complex 436      False Station / Stop["MTA Subway Complex 436"]
Station / Stop MTA Subway Complex 437      False Station / Stop["MTA Subway Complex 437"]
Station / Stop MTA Subway Complex 438      False Station / Stop["MTA Subway Complex 438"]
Station / Stop MTA Subway Complex 439      False Station / Stop["MTA Subway Complex 439"]
Station / Stop  MTA Subway Complex 44      False  Station / Stop["MTA Subway Complex 44"]
Station / Stop MTA Subway Complex 440      False Station / Stop["MTA Subway Complex 440"]
Station / Stop MTA Subway Complex 441      False Station / Stop["MTA Subway Complex 441"]
Station / Stop MTA Subway Complex 442      False Station / Stop["MTA Subway Complex 442"]
Station / Stop MTA Subway Complex 443      False Station / Stop["MTA Subway Complex 443"]
Station / Stop MTA Subway Complex 444      False Station / Stop["MTA Subway Complex 444"]
Station / Stop MTA Subway Complex 445      False Station / Stop["MTA Subway Complex 445"]
Station / Stop MTA Subway Complex 446      False Station / Stop["MTA Subway Complex 446"]
Station / Stop MTA Subway Complex 447      False Station / Stop["MTA Subway Complex 447"]
Station / Stop MTA Subway Complex 448      False Station / Stop["MTA Subway Complex 448"]
Station / Stop MTA Subway Complex 449      False Station / Stop["MTA Subway Complex 449"]
Station / Stop  MTA Subway Complex 45      False  Station / Stop["MTA Subway Complex 45"]
Station / Stop MTA Subway Complex 450      False Station / Stop["MTA Subway Complex 450"]
Station / Stop MTA Subway Complex 451      False Station / Stop["MTA Subway Complex 451"]
Station / Stop MTA Subway Complex 452      False Station / Stop["MTA Subway Complex 452"]
Station / Stop MTA Subway Complex 453      False Station / Stop["MTA Subway Complex 453"]
Station / Stop MTA Subway Complex 455      False Station / Stop["MTA Subway Complex 455"]
Station / Stop MTA Subway Complex 456      False Station / Stop["MTA Subway Complex 456"]
Station / Stop MTA Subway Complex 457      False Station / Stop["MTA Subway Complex 457"]
Station / Stop MTA Subway Complex 458      False Station / Stop["MTA Subway Complex 458"]
Station / Stop MTA Subway Complex 459      False Station / Stop["MTA Subway Complex 459"]
Station / Stop  MTA Subway Complex 46      False  Station / Stop["MTA Subway Complex 46"]
Station / Stop MTA Subway Complex 460      False Station / Stop["MTA Subway Complex 460"]
Station / Stop MTA Subway Complex 461      False Station / Stop["MTA Subway Complex 461"]
Station / Stop MTA Subway Complex 463      False Station / Stop["MTA Subway Complex 463"]
Station / Stop MTA Subway Complex 464      False Station / Stop["MTA Subway Complex 464"]
Station / Stop  MTA Subway Complex 47      False  Station / Stop["MTA Subway Complex 47"]
Station / Stop MTA Subway Complex 471      False Station / Stop["MTA Subway Complex 471"]
Station / Stop MTA Subway Complex 475      False Station / Stop["MTA Subway Complex 475"]
Station / Stop MTA Subway Complex 476      False Station / Stop["MTA Subway Complex 476"]
Station / Stop MTA Subway Complex 477      False Station / Stop["MTA Subway Complex 477"]
Station / Stop  MTA Subway Complex 48      False  Station / Stop["MTA Subway Complex 48"]
Station / Stop  MTA Subway Complex 49      False  Station / Stop["MTA Subway Complex 49"]
Station / Stop   MTA Subway Complex 5      False   Station / Stop["MTA Subway Complex 5"]
Station / Stop  MTA Subway Complex 50      False  Station / Stop["MTA Subway Complex 50"]
Station / Stop  MTA Subway Complex 51      False  Station / Stop["MTA Subway Complex 51"]
Station / Stop  MTA Subway Complex 52      False  Station / Stop["MTA Subway Complex 52"]
Station / Stop  MTA Subway Complex 53      False  Station / Stop["MTA Subway Complex 53"]
Station / Stop  MTA Subway Complex 54      False  Station / Stop["MTA Subway Complex 54"]
Station / Stop  MTA Subway Complex 55      False  Station / Stop["MTA Subway Complex 55"]
Station / Stop  MTA Subway Complex 56      False  Station / Stop["MTA Subway Complex 56"]
Station / Stop  MTA Subway Complex 57      False  Station / Stop["MTA Subway Complex 57"]
Station / Stop  MTA Subway Complex 58      False  Station / Stop["MTA Subway Complex 58"]
Station / Stop  MTA Subway Complex 59      False  Station / Stop["MTA Subway Complex 59"]
Station / Stop   MTA Subway Complex 6      False   Station / Stop["MTA Subway Complex 6"]
Station / Stop  MTA Subway Complex 60      False  Station / Stop["MTA Subway Complex 60"]
Station / Stop MTA Subway Complex 601      False Station / Stop["MTA Subway Complex 601"]
Station / Stop MTA Subway Complex 602      False Station / Stop["MTA Subway Complex 602"]
Station / Stop MTA Subway Complex 603      False Station / Stop["MTA Subway Complex 603"]
Station / Stop MTA Subway Complex 604      False Station / Stop["MTA Subway Complex 604"]
Station / Stop MTA Subway Complex 605      False Station / Stop["MTA Subway Complex 605"]
Station / Stop MTA Subway Complex 606      False Station / Stop["MTA Subway Complex 606"]
Station / Stop MTA Subway Complex 607      False Station / Stop["MTA Subway Complex 607"]
Station / Stop MTA Subway Complex 608      False Station / Stop["MTA Subway Complex 608"]
Station / Stop MTA Subway Complex 609      False Station / Stop["MTA Subway Complex 609"]
Station / Stop  MTA Subway Complex 61      False  Station / Stop["MTA Subway Complex 61"]
Station / Stop MTA Subway Complex 610      False Station / Stop["MTA Subway Complex 610"]
Station / Stop MTA Subway Complex 611      False Station / Stop["MTA Subway Complex 611"]
Station / Stop MTA Subway Complex 612      False Station / Stop["MTA Subway Complex 612"]
Station / Stop MTA Subway Complex 613      False Station / Stop["MTA Subway Complex 613"]
Station / Stop MTA Subway Complex 614      False Station / Stop["MTA Subway Complex 614"]
Station / Stop MTA Subway Complex 615      False Station / Stop["MTA Subway Complex 615"]
Station / Stop MTA Subway Complex 616      False Station / Stop["MTA Subway Complex 616"]
Station / Stop MTA Subway Complex 617      False Station / Stop["MTA Subway Complex 617"]
Station / Stop MTA Subway Complex 618      False Station / Stop["MTA Subway Complex 618"]
Station / Stop MTA Subway Complex 619      False Station / Stop["MTA Subway Complex 619"]
Station / Stop  MTA Subway Complex 62      False  Station / Stop["MTA Subway Complex 62"]
Station / Stop MTA Subway Complex 620      False Station / Stop["MTA Subway Complex 620"]
Station / Stop MTA Subway Complex 621      False Station / Stop["MTA Subway Complex 621"]
Station / Stop MTA Subway Complex 622      False Station / Stop["MTA Subway Complex 622"]
Station / Stop MTA Subway Complex 623      False Station / Stop["MTA Subway Complex 623"]
Station / Stop MTA Subway Complex 624      False Station / Stop["MTA Subway Complex 624"]
Station / Stop MTA Subway Complex 625      False Station / Stop["MTA Subway Complex 625"]
Station / Stop MTA Subway Complex 626      False Station / Stop["MTA Subway Complex 626"]
Station / Stop MTA Subway Complex 627      False Station / Stop["MTA Subway Complex 627"]
Station / Stop MTA Subway Complex 628      False Station / Stop["MTA Subway Complex 628"]
Station / Stop MTA Subway Complex 629      False Station / Stop["MTA Subway Complex 629"]
Station / Stop MTA Subway Complex 630      False Station / Stop["MTA Subway Complex 630"]
Station / Stop MTA Subway Complex 635      False Station / Stop["MTA Subway Complex 635"]
Station / Stop MTA Subway Complex 636      False Station / Stop["MTA Subway Complex 636"]
Station / Stop  MTA Subway Complex 64      False  Station / Stop["MTA Subway Complex 64"]
Station / Stop  MTA Subway Complex 65      False  Station / Stop["MTA Subway Complex 65"]
Station / Stop  MTA Subway Complex 66      False  Station / Stop["MTA Subway Complex 66"]
Station / Stop  MTA Subway Complex 67      False  Station / Stop["MTA Subway Complex 67"]
Station / Stop  MTA Subway Complex 68      False  Station / Stop["MTA Subway Complex 68"]
Station / Stop  MTA Subway Complex 69      False  Station / Stop["MTA Subway Complex 69"]
Station / Stop  MTA Subway Complex 70      False  Station / Stop["MTA Subway Complex 70"]
Station / Stop  MTA Subway Complex 71      False  Station / Stop["MTA Subway Complex 71"]
Station / Stop  MTA Subway Complex 72      False  Station / Stop["MTA Subway Complex 72"]
Station / Stop  MTA Subway Complex 74      False  Station / Stop["MTA Subway Complex 74"]
Station / Stop  MTA Subway Complex 75      False  Station / Stop["MTA Subway Complex 75"]
Station / Stop  MTA Subway Complex 76      False  Station / Stop["MTA Subway Complex 76"]
Station / Stop  MTA Subway Complex 77      False  Station / Stop["MTA Subway Complex 77"]
Station / Stop  MTA Subway Complex 78      False  Station / Stop["MTA Subway Complex 78"]
Station / Stop  MTA Subway Complex 79      False  Station / Stop["MTA Subway Complex 79"]
Station / Stop   MTA Subway Complex 8      False   Station / Stop["MTA Subway Complex 8"]
Station / Stop  MTA Subway Complex 80      False  Station / Stop["MTA Subway Complex 80"]
Station / Stop  MTA Subway Complex 81      False  Station / Stop["MTA Subway Complex 81"]
Station / Stop  MTA Subway Complex 82      False  Station / Stop["MTA Subway Complex 82"]
Station / Stop  MTA Subway Complex 83      False  Station / Stop["MTA Subway Complex 83"]
Station / Stop  MTA Subway Complex 84      False  Station / Stop["MTA Subway Complex 84"]
Station / Stop  MTA Subway Complex 85      False  Station / Stop["MTA Subway Complex 85"]
Station / Stop  MTA Subway Complex 86      False  Station / Stop["MTA Subway Complex 86"]
Station / Stop  MTA Subway Complex 87      False  Station / Stop["MTA Subway Complex 87"]
Station / Stop  MTA Subway Complex 88      False  Station / Stop["MTA Subway Complex 88"]
Station / Stop  MTA Subway Complex 89      False  Station / Stop["MTA Subway Complex 89"]
Station / Stop   MTA Subway Complex 9      False   Station / Stop["MTA Subway Complex 9"]
Station / Stop  MTA Subway Complex 90      False  Station / Stop["MTA Subway Complex 90"]
Station / Stop  MTA Subway Complex 91      False  Station / Stop["MTA Subway Complex 91"]
Station / Stop  MTA Subway Complex 93      False  Station / Stop["MTA Subway Complex 93"]
Station / Stop  MTA Subway Complex 94      False  Station / Stop["MTA Subway Complex 94"]
Station / Stop  MTA Subway Complex 95      False  Station / Stop["MTA Subway Complex 95"]
Station / Stop  MTA Subway Complex 96      False  Station / Stop["MTA Subway Complex 96"]
Station / Stop  MTA Subway Complex 97      False  Station / Stop["MTA Subway Complex 97"]
Station / Stop  MTA Subway Complex 98      False  Station / Stop["MTA Subway Complex 98"]
Station / Stop  MTA Subway Complex 99      False  Station / Stop["MTA Subway Complex 99"]
   Time of Day              Afternoon       True          (reference; all contrasts zero)
   Time of Day                Evening      False                   Time of Day["Evening"]
   Time of Day                 Midday      False                    Time of Day["Midday"]
   Time of Day                Morning      False                   Time of Day["Morning"]
   Time of Day                  Night      False                     Time of Day["Night"]
   Day of Week                 Friday       True          (reference; all contrasts zero)
   Day of Week                 Monday      False                    Day of Week["Monday"]
   Day of Week               Saturday      False                  Day of Week["Saturday"]
   Day of Week                 Sunday      False                    Day of Week["Sunday"]
   Day of Week               Thursday      False                  Day of Week["Thursday"]
   Day of Week                Tuesday      False                   Day of Week["Tuesday"]
   Day of Week              Wednesday      False                 Day of Week["Wednesday"]
 Month of Year                   July       True          (reference; all contrasts zero)
 Month of Year                  March      False                   Month of Year["March"]
 Month of Year               November      False                Month of Year["November"]
```

- Enhanced-model interaction terms (2): Passenger Volume × Vehicle Frequency (pairwise); Passenger Volume × Vehicle Frequency × Time of Day (higher-order)
- Hierarchy principle: lower-order components of each higher-order term are included automatically (Passenger Volume × Time of Day; Vehicle Frequency × Time of Day). With every lower-order term present, centering only reparametrizes the model, so predictions do not depend on where each variable's zero lies.
- Numerical factors are centered at their training means before interaction products are formed (main effects stay in original units). Main-effect coefficients of the enhanced model therefore describe the effect at the training mean of the interacting predictors.

```text
        Predictor  Training Mean Used for Centering
 Passenger Volume                        271.635187
Vehicle Frequency                         18.745625
```

- Fitted design diagnostics:

```text
       Model  Training Rows  Feature Count  Centered Design Rank  Residual Degrees of Freedom  Condition Number  Interaction Factors Centered  Maximum VIF
Baseline MLR           8000            437                   437                         7562      1.651976e+05                         False     4.745680
Enhanced MLR           8000            450                   449                         7550      2.759283e+06                          True    26.978769
```

- Variance inflation factors (VIF = 1 / (1 − R²) of each term regressed on the others; above 10 indicates strong multicollinearity):

```text
       Model                                                          Term       VIF            Note
Baseline MLR                                              Passenger Volume  3.711458                
Baseline MLR                                             Vehicle Frequency  4.745680                
Baseline MLR                       Station / Stop["MTA Subway Complex 10"]  2.741479                
Baseline MLR                      Station / Stop["MTA Subway Complex 100"]  2.285136                
Baseline MLR                      Station / Stop["MTA Subway Complex 101"]  3.274533                
Baseline MLR                      Station / Stop["MTA Subway Complex 103"]  2.916971                
Baseline MLR                      Station / Stop["MTA Subway Complex 107"]  2.913377                
Baseline MLR                      Station / Stop["MTA Subway Complex 108"]  2.737285                
Baseline MLR                      Station / Stop["MTA Subway Complex 109"]  2.185610                
Baseline MLR                      Station / Stop["MTA Subway Complex 110"]  2.550663                
Baseline MLR                      Station / Stop["MTA Subway Complex 111"]  2.371348                
Baseline MLR                      Station / Stop["MTA Subway Complex 113"]  2.369463                
Baseline MLR                      Station / Stop["MTA Subway Complex 114"]  3.099055                
Baseline MLR                      Station / Stop["MTA Subway Complex 118"]  3.373705                
Baseline MLR                      Station / Stop["MTA Subway Complex 119"]  2.277093                
Baseline MLR                      Station / Stop["MTA Subway Complex 120"]  2.734520                
Baseline MLR                      Station / Stop["MTA Subway Complex 122"]  2.829479                
Baseline MLR                      Station / Stop["MTA Subway Complex 123"]  2.284852                
Baseline MLR                      Station / Stop["MTA Subway Complex 124"]  3.373661                
Baseline MLR                      Station / Stop["MTA Subway Complex 125"]  2.826546                
Baseline MLR                      Station / Stop["MTA Subway Complex 126"]  1.821523                
Baseline MLR                      Station / Stop["MTA Subway Complex 127"]  2.551386                
Baseline MLR                      Station / Stop["MTA Subway Complex 129"]  3.199981                
Baseline MLR                       Station / Stop["MTA Subway Complex 13"]  2.279344                
Baseline MLR                      Station / Stop["MTA Subway Complex 130"]  2.378780                
Baseline MLR                      Station / Stop["MTA Subway Complex 131"]  2.661933                
Baseline MLR                      Station / Stop["MTA Subway Complex 133"]  2.012957                
Baseline MLR                      Station / Stop["MTA Subway Complex 134"]  2.744254                
Baseline MLR                      Station / Stop["MTA Subway Complex 135"]  2.109116                
Baseline MLR                      Station / Stop["MTA Subway Complex 136"]  2.008400                
Baseline MLR                      Station / Stop["MTA Subway Complex 137"]  2.468417                
Baseline MLR                      Station / Stop["MTA Subway Complex 138"]  2.824321                
Baseline MLR                       Station / Stop["MTA Subway Complex 14"]  2.821109                
Baseline MLR                      Station / Stop["MTA Subway Complex 141"]  1.825523                
Baseline MLR                      Station / Stop["MTA Subway Complex 143"]  2.639041                
Baseline MLR                      Station / Stop["MTA Subway Complex 144"]  2.734059                
Baseline MLR                      Station / Stop["MTA Subway Complex 145"]  2.553562                
Baseline MLR                      Station / Stop["MTA Subway Complex 146"]  2.819808                
Baseline MLR                      Station / Stop["MTA Subway Complex 147"]  2.730736                
Baseline MLR                      Station / Stop["MTA Subway Complex 149"]  2.278637                
Baseline MLR                      Station / Stop["MTA Subway Complex 150"]  3.009189                
Baseline MLR                      Station / Stop["MTA Subway Complex 151"]  2.019230                
Baseline MLR                      Station / Stop["MTA Subway Complex 152"]  2.554389                
Baseline MLR                      Station / Stop["MTA Subway Complex 153"]  3.388647                
Baseline MLR                      Station / Stop["MTA Subway Complex 154"]  2.824631                
Baseline MLR                      Station / Stop["MTA Subway Complex 155"]  2.368902                
Baseline MLR                      Station / Stop["MTA Subway Complex 156"]  3.194873                
Baseline MLR                      Station / Stop["MTA Subway Complex 157"]  3.003017                
Baseline MLR                      Station / Stop["MTA Subway Complex 158"]  2.821329                
Baseline MLR                      Station / Stop["MTA Subway Complex 159"]  2.909680                
Baseline MLR                       Station / Stop["MTA Subway Complex 16"]  3.272210                
Baseline MLR                      Station / Stop["MTA Subway Complex 160"]  2.734708                
Baseline MLR                      Station / Stop["MTA Subway Complex 162"]  2.366339                
Baseline MLR                      Station / Stop["MTA Subway Complex 164"]  2.660955                
Baseline MLR                      Station / Stop["MTA Subway Complex 165"]  2.731661                
Baseline MLR                      Station / Stop["MTA Subway Complex 167"]  2.862777                
Baseline MLR                      Station / Stop["MTA Subway Complex 168"]  2.550293                
Baseline MLR                      Station / Stop["MTA Subway Complex 169"]  2.935624                
Baseline MLR                       Station / Stop["MTA Subway Complex 17"]  2.457933                
Baseline MLR                      Station / Stop["MTA Subway Complex 173"]  2.277423                
Baseline MLR                      Station / Stop["MTA Subway Complex 175"]  3.120660                
Baseline MLR                      Station / Stop["MTA Subway Complex 176"]  2.738278                
Baseline MLR                      Station / Stop["MTA Subway Complex 177"]  3.188665                
Baseline MLR                      Station / Stop["MTA Subway Complex 179"]  3.275653                
Baseline MLR                      Station / Stop["MTA Subway Complex 180"]  2.278355                
Baseline MLR                      Station / Stop["MTA Subway Complex 181"]  2.732611                
Baseline MLR                      Station / Stop["MTA Subway Complex 182"]  2.550144                
Baseline MLR                      Station / Stop["MTA Subway Complex 183"]  2.734661                
Baseline MLR                      Station / Stop["MTA Subway Complex 185"]  2.282196                
Baseline MLR                      Station / Stop["MTA Subway Complex 186"]  2.832707                
Baseline MLR                      Station / Stop["MTA Subway Complex 187"]  3.102267                
Baseline MLR                      Station / Stop["MTA Subway Complex 188"]  2.474096                
Baseline MLR                      Station / Stop["MTA Subway Complex 189"]  3.275443                
Baseline MLR                      Station / Stop["MTA Subway Complex 190"]  2.551605                
Baseline MLR                      Station / Stop["MTA Subway Complex 191"]  2.831132                
Baseline MLR                      Station / Stop["MTA Subway Complex 192"]  2.642251                
Baseline MLR                      Station / Stop["MTA Subway Complex 193"]  2.552173                
Baseline MLR                      Station / Stop["MTA Subway Complex 194"]  2.738321                
Baseline MLR                      Station / Stop["MTA Subway Complex 195"]  2.644920                
Baseline MLR                      Station / Stop["MTA Subway Complex 196"]  2.285129                
Baseline MLR                      Station / Stop["MTA Subway Complex 197"]  3.195624                
Baseline MLR                      Station / Stop["MTA Subway Complex 198"]  2.917038                
Baseline MLR                      Station / Stop["MTA Subway Complex 199"]  2.473123                
Baseline MLR                        Station / Stop["MTA Subway Complex 2"]  2.091997                
Baseline MLR                       Station / Stop["MTA Subway Complex 20"]  2.557200                
Baseline MLR                      Station / Stop["MTA Subway Complex 200"]  2.561103                
Baseline MLR                      Station / Stop["MTA Subway Complex 201"]  2.009829                
Baseline MLR                      Station / Stop["MTA Subway Complex 202"]  1.552494                
Baseline MLR                      Station / Stop["MTA Subway Complex 203"]  2.102856                
Baseline MLR                      Station / Stop["MTA Subway Complex 204"]  2.646899                
Baseline MLR                      Station / Stop["MTA Subway Complex 205"]  2.376789                
Baseline MLR                      Station / Stop["MTA Subway Complex 206"]  2.007383                
Baseline MLR                      Station / Stop["MTA Subway Complex 207"]  2.008165                
Baseline MLR                      Station / Stop["MTA Subway Complex 208"]  2.192828                
Baseline MLR                      Station / Stop["MTA Subway Complex 209"]  2.466006                
Baseline MLR                      Station / Stop["MTA Subway Complex 210"]  3.000601                
Baseline MLR                      Station / Stop["MTA Subway Complex 211"]  2.191287                
Baseline MLR                      Station / Stop["MTA Subway Complex 212"]  3.010159                
Baseline MLR                      Station / Stop["MTA Subway Complex 213"]  3.005402                
Baseline MLR                      Station / Stop["MTA Subway Complex 214"]  2.829084                
Baseline MLR                      Station / Stop["MTA Subway Complex 215"]  4.189989                
Baseline MLR                      Station / Stop["MTA Subway Complex 216"]  2.925182                
Baseline MLR                      Station / Stop["MTA Subway Complex 217"]  2.373000                
Baseline MLR                      Station / Stop["MTA Subway Complex 218"]  3.097059                
Baseline MLR                       Station / Stop["MTA Subway Complex 22"]  3.106834                
Baseline MLR                      Station / Stop["MTA Subway Complex 220"]  3.291941                
Baseline MLR                      Station / Stop["MTA Subway Complex 221"]  3.183626                
Baseline MLR                      Station / Stop["MTA Subway Complex 222"]  2.728959                
Baseline MLR                      Station / Stop["MTA Subway Complex 223"]  3.289410                
Baseline MLR                      Station / Stop["MTA Subway Complex 224"]  3.180210                
Baseline MLR                      Station / Stop["MTA Subway Complex 225"]  2.842993                
Baseline MLR                      Station / Stop["MTA Subway Complex 228"]  3.180788                
Baseline MLR                      Station / Stop["MTA Subway Complex 231"]  3.271445                
Baseline MLR                      Station / Stop["MTA Subway Complex 232"]  3.096365                
Baseline MLR                      Station / Stop["MTA Subway Complex 234"]  2.182973                
Baseline MLR                      Station / Stop["MTA Subway Complex 235"]  3.001751                
Baseline MLR                      Station / Stop["MTA Subway Complex 236"]  2.737456                
Baseline MLR                      Station / Stop["MTA Subway Complex 237"]  2.462220                
Baseline MLR                      Station / Stop["MTA Subway Complex 238"]  2.663907                
Baseline MLR                      Station / Stop["MTA Subway Complex 240"]  3.104270                
Baseline MLR                      Station / Stop["MTA Subway Complex 241"]  3.843358                
Baseline MLR                      Station / Stop["MTA Subway Complex 242"]  3.844947                
Baseline MLR                      Station / Stop["MTA Subway Complex 243"]  2.561829                
Baseline MLR                      Station / Stop["MTA Subway Complex 244"]  2.916873                
Baseline MLR                      Station / Stop["MTA Subway Complex 245"]  2.924959                
Baseline MLR                      Station / Stop["MTA Subway Complex 246"]  2.286053                
Baseline MLR                      Station / Stop["MTA Subway Complex 247"]  2.284338                
Baseline MLR                      Station / Stop["MTA Subway Complex 248"]  2.740592                
Baseline MLR                      Station / Stop["MTA Subway Complex 249"]  2.739287                
Baseline MLR                      Station / Stop["MTA Subway Complex 250"]  2.739998                
Baseline MLR                      Station / Stop["MTA Subway Complex 251"]  3.015778                
Baseline MLR                      Station / Stop["MTA Subway Complex 252"]  3.554873                
Baseline MLR                      Station / Stop["MTA Subway Complex 253"]  3.470310                
Baseline MLR                      Station / Stop["MTA Subway Complex 254"]  2.637616                
Baseline MLR                      Station / Stop["MTA Subway Complex 255"]  2.097180                
Baseline MLR                      Station / Stop["MTA Subway Complex 256"]  3.187596                
Baseline MLR                      Station / Stop["MTA Subway Complex 257"]  3.557764                
Baseline MLR                      Station / Stop["MTA Subway Complex 258"]  2.474552                
Baseline MLR                      Station / Stop["MTA Subway Complex 259"]  2.741396                
Baseline MLR                       Station / Stop["MTA Subway Complex 26"]  2.100138                
Baseline MLR                      Station / Stop["MTA Subway Complex 260"]  2.382073                
Baseline MLR                      Station / Stop["MTA Subway Complex 261"]  2.471193                
Baseline MLR                      Station / Stop["MTA Subway Complex 262"]  3.380853                
Baseline MLR                      Station / Stop["MTA Subway Complex 263"]  3.458426                
Baseline MLR                      Station / Stop["MTA Subway Complex 264"]  2.638069                
Baseline MLR                      Station / Stop["MTA Subway Complex 265"]  2.909476                
Baseline MLR                      Station / Stop["MTA Subway Complex 266"]  2.916291                
Baseline MLR                      Station / Stop["MTA Subway Complex 268"]  2.379220                
Baseline MLR                      Station / Stop["MTA Subway Complex 269"]  2.280852                
Baseline MLR                      Station / Stop["MTA Subway Complex 270"]  2.737398                
Baseline MLR                      Station / Stop["MTA Subway Complex 271"]  2.369608                
Baseline MLR                      Station / Stop["MTA Subway Complex 272"]  3.018964                
Baseline MLR                      Station / Stop["MTA Subway Complex 273"]  2.658385                
Baseline MLR                      Station / Stop["MTA Subway Complex 276"]  2.825533                
Baseline MLR                      Station / Stop["MTA Subway Complex 277"]  2.382587                
Baseline MLR                      Station / Stop["MTA Subway Complex 278"]  3.004036                
Baseline MLR                      Station / Stop["MTA Subway Complex 279"]  3.012569                
Baseline MLR                       Station / Stop["MTA Subway Complex 28"]  2.730349                
Baseline MLR                      Station / Stop["MTA Subway Complex 280"]  2.551986                
Baseline MLR                      Station / Stop["MTA Subway Complex 282"]  3.010702                
Baseline MLR                      Station / Stop["MTA Subway Complex 283"]  2.821666                
Baseline MLR                      Station / Stop["MTA Subway Complex 284"]  3.901454                
Baseline MLR                      Station / Stop["MTA Subway Complex 286"]  2.641531                
Baseline MLR                      Station / Stop["MTA Subway Complex 287"]  2.555831                
Baseline MLR                      Station / Stop["MTA Subway Complex 288"]  3.008070                
Baseline MLR                      Station / Stop["MTA Subway Complex 289"]  2.910854                
Baseline MLR                      Station / Stop["MTA Subway Complex 290"]  2.916309                
Baseline MLR                      Station / Stop["MTA Subway Complex 291"]  3.279313                
Baseline MLR                      Station / Stop["MTA Subway Complex 292"]  2.913837                
Baseline MLR                      Station / Stop["MTA Subway Complex 293"]  2.187328                
Baseline MLR                      Station / Stop["MTA Subway Complex 294"]  2.376560                
Baseline MLR                      Station / Stop["MTA Subway Complex 295"]  3.278505                
Baseline MLR                      Station / Stop["MTA Subway Complex 296"]  3.103649                
Baseline MLR                      Station / Stop["MTA Subway Complex 297"]  2.196541                
Baseline MLR                      Station / Stop["MTA Subway Complex 298"]  1.916882                
Baseline MLR                      Station / Stop["MTA Subway Complex 299"]  2.646891                
Baseline MLR                        Station / Stop["MTA Subway Complex 3"]  1.910793                
Baseline MLR                       Station / Stop["MTA Subway Complex 30"]  3.097349                
Baseline MLR                      Station / Stop["MTA Subway Complex 300"]  2.644983                
Baseline MLR                      Station / Stop["MTA Subway Complex 301"]  2.459796                
Baseline MLR                      Station / Stop["MTA Subway Complex 303"]  2.916187                
Baseline MLR                      Station / Stop["MTA Subway Complex 304"]  2.095900                
Baseline MLR                      Station / Stop["MTA Subway Complex 305"]  3.091378                
Baseline MLR                      Station / Stop["MTA Subway Complex 306"]  2.189434                
Baseline MLR                      Station / Stop["MTA Subway Complex 307"]  2.365532                
Baseline MLR                      Station / Stop["MTA Subway Complex 308"]  2.635478                
Baseline MLR                      Station / Stop["MTA Subway Complex 309"]  2.819475                
Baseline MLR                       Station / Stop["MTA Subway Complex 31"]  2.746470                
Baseline MLR                      Station / Stop["MTA Subway Complex 310"]  3.042344                
Baseline MLR                      Station / Stop["MTA Subway Complex 311"]  2.999779                
Baseline MLR                      Station / Stop["MTA Subway Complex 312"]  2.819071                
Baseline MLR                      Station / Stop["MTA Subway Complex 313"]  3.027851                
Baseline MLR                      Station / Stop["MTA Subway Complex 314"]  2.913343                
Baseline MLR                      Station / Stop["MTA Subway Complex 316"]  2.548215                
Baseline MLR                      Station / Stop["MTA Subway Complex 318"]  3.032266                
Baseline MLR                      Station / Stop["MTA Subway Complex 319"]  2.456897                
Baseline MLR                       Station / Stop["MTA Subway Complex 32"]  2.659640                
Baseline MLR                      Station / Stop["MTA Subway Complex 320"]  2.914679                
Baseline MLR                      Station / Stop["MTA Subway Complex 321"]  2.370447                
Baseline MLR                      Station / Stop["MTA Subway Complex 323"]  2.824556                
Baseline MLR                      Station / Stop["MTA Subway Complex 324"]  3.093974                
Baseline MLR                      Station / Stop["MTA Subway Complex 325"]  2.739001                
Baseline MLR                      Station / Stop["MTA Subway Complex 326"]  2.556680                
Baseline MLR                      Station / Stop["MTA Subway Complex 327"]  2.499838                
Baseline MLR                      Station / Stop["MTA Subway Complex 328"]  3.091256                
Baseline MLR                      Station / Stop["MTA Subway Complex 329"]  2.370767                
Baseline MLR                       Station / Stop["MTA Subway Complex 33"]  2.909591                
Baseline MLR                      Station / Stop["MTA Subway Complex 333"]  2.915082                
Baseline MLR                      Station / Stop["MTA Subway Complex 334"]  2.377473                
Baseline MLR                      Station / Stop["MTA Subway Complex 336"]  2.652065                
Baseline MLR                      Station / Stop["MTA Subway Complex 337"]  2.770657                
Baseline MLR                      Station / Stop["MTA Subway Complex 339"]  3.028059                
Baseline MLR                       Station / Stop["MTA Subway Complex 34"]  2.642254                
Baseline MLR                      Station / Stop["MTA Subway Complex 340"]  2.839849                
Baseline MLR                      Station / Stop["MTA Subway Complex 341"]  2.661984                
Baseline MLR                      Station / Stop["MTA Subway Complex 343"]  2.827298                
Baseline MLR                      Station / Stop["MTA Subway Complex 344"]  2.458930                
Baseline MLR                      Station / Stop["MTA Subway Complex 345"]  3.276006                
Baseline MLR                      Station / Stop["MTA Subway Complex 346"]  3.273547                
Baseline MLR                      Station / Stop["MTA Subway Complex 347"]  2.920742                
Baseline MLR                      Station / Stop["MTA Subway Complex 348"]  2.553829                
Baseline MLR                      Station / Stop["MTA Subway Complex 349"]  2.922227                
Baseline MLR                       Station / Stop["MTA Subway Complex 35"]  2.550372                
Baseline MLR                      Station / Stop["MTA Subway Complex 350"]  3.013335                
Baseline MLR                      Station / Stop["MTA Subway Complex 351"]  2.829739                
Baseline MLR                      Station / Stop["MTA Subway Complex 352"]  2.465847                
Baseline MLR                      Station / Stop["MTA Subway Complex 353"]  2.377245                
Baseline MLR                      Station / Stop["MTA Subway Complex 354"]  2.651754                
Baseline MLR                      Station / Stop["MTA Subway Complex 355"]  2.464769                
Baseline MLR                      Station / Stop["MTA Subway Complex 356"]  3.188616                
Baseline MLR                      Station / Stop["MTA Subway Complex 357"]  3.017423                
Baseline MLR                      Station / Stop["MTA Subway Complex 358"]  2.648747                
Baseline MLR                      Station / Stop["MTA Subway Complex 359"]  2.182796                
Baseline MLR                       Station / Stop["MTA Subway Complex 36"]  3.365099                
Baseline MLR                      Station / Stop["MTA Subway Complex 360"]  2.464036                
Baseline MLR                      Station / Stop["MTA Subway Complex 361"]  2.560722                
Baseline MLR                      Station / Stop["MTA Subway Complex 362"]  2.653345                
Baseline MLR                      Station / Stop["MTA Subway Complex 363"]  2.645012                
Baseline MLR                      Station / Stop["MTA Subway Complex 364"]  2.740536                
Baseline MLR                      Station / Stop["MTA Subway Complex 365"]  2.550854                
Baseline MLR                      Station / Stop["MTA Subway Complex 366"]  2.916443                
Baseline MLR                      Station / Stop["MTA Subway Complex 367"]  2.922511                
Baseline MLR                      Station / Stop["MTA Subway Complex 368"]  2.551341                
Baseline MLR                      Station / Stop["MTA Subway Complex 369"]  2.734375                
Baseline MLR                       Station / Stop["MTA Subway Complex 37"]  2.825026                
Baseline MLR                      Station / Stop["MTA Subway Complex 370"]  2.650423                
Baseline MLR                      Station / Stop["MTA Subway Complex 371"]  2.547226                
Baseline MLR                      Station / Stop["MTA Subway Complex 372"]  1.918012                
Baseline MLR                      Station / Stop["MTA Subway Complex 373"]  2.282692                
Baseline MLR                      Station / Stop["MTA Subway Complex 374"]  2.742495                
Baseline MLR                      Station / Stop["MTA Subway Complex 375"]  2.561795                
Baseline MLR                      Station / Stop["MTA Subway Complex 376"]  2.918518                
Baseline MLR                      Station / Stop["MTA Subway Complex 377"]  2.463401                
Baseline MLR                      Station / Stop["MTA Subway Complex 378"]  2.186010                
Baseline MLR                      Station / Stop["MTA Subway Complex 379"]  2.549070                
Baseline MLR                       Station / Stop["MTA Subway Complex 38"]  2.910091                
Baseline MLR                      Station / Stop["MTA Subway Complex 380"]  2.464879                
Baseline MLR                      Station / Stop["MTA Subway Complex 381"]  2.278077                
Baseline MLR                      Station / Stop["MTA Subway Complex 382"]  2.455088                
Baseline MLR                      Station / Stop["MTA Subway Complex 383"]  2.462336                
Baseline MLR                      Station / Stop["MTA Subway Complex 384"]  2.461873                
Baseline MLR                      Station / Stop["MTA Subway Complex 385"]  2.919362                
Baseline MLR                      Station / Stop["MTA Subway Complex 386"]  2.735111                
Baseline MLR                      Station / Stop["MTA Subway Complex 387"]  3.189093                
Baseline MLR                      Station / Stop["MTA Subway Complex 388"]  2.637962                
Baseline MLR                       Station / Stop["MTA Subway Complex 39"]  3.006685                
Baseline MLR                      Station / Stop["MTA Subway Complex 391"]  2.469251                
Baseline MLR                      Station / Stop["MTA Subway Complex 392"]  2.672186                
Baseline MLR                      Station / Stop["MTA Subway Complex 393"]  2.912427                
Baseline MLR                      Station / Stop["MTA Subway Complex 394"]  2.642716                
Baseline MLR                      Station / Stop["MTA Subway Complex 395"]  2.916873                
Baseline MLR                      Station / Stop["MTA Subway Complex 396"]  2.729631                
Baseline MLR                      Station / Stop["MTA Subway Complex 397"]  1.929684                
Baseline MLR                      Station / Stop["MTA Subway Complex 398"]  2.275327                
Baseline MLR                      Station / Stop["MTA Subway Complex 399"]  3.001947                
Baseline MLR                        Station / Stop["MTA Subway Complex 4"]  3.181139                
Baseline MLR                      Station / Stop["MTA Subway Complex 403"]  2.549537                
Baseline MLR                      Station / Stop["MTA Subway Complex 404"]  2.370371                
Baseline MLR                      Station / Stop["MTA Subway Complex 405"]  2.274892                
Baseline MLR                      Station / Stop["MTA Subway Complex 407"]  2.366664                
Baseline MLR                      Station / Stop["MTA Subway Complex 409"]  3.189132                
Baseline MLR                       Station / Stop["MTA Subway Complex 41"]  2.733407                
Baseline MLR                      Station / Stop["MTA Subway Complex 413"]  2.101626                
Baseline MLR                      Station / Stop["MTA Subway Complex 414"]  2.738341                
Baseline MLR                      Station / Stop["MTA Subway Complex 416"]  2.737547                
Baseline MLR                      Station / Stop["MTA Subway Complex 417"]  3.286258                
Baseline MLR                      Station / Stop["MTA Subway Complex 418"]  2.827853                
Baseline MLR                      Station / Stop["MTA Subway Complex 419"]  1.917415                
Baseline MLR                       Station / Stop["MTA Subway Complex 42"]  3.377145                
Baseline MLR                      Station / Stop["MTA Subway Complex 420"]  2.646948                
Baseline MLR                      Station / Stop["MTA Subway Complex 421"]  2.914446                
Baseline MLR                      Station / Stop["MTA Subway Complex 422"]  2.827265                
Baseline MLR                      Station / Stop["MTA Subway Complex 423"]  2.733606                
Baseline MLR                      Station / Stop["MTA Subway Complex 424"]  2.821114                
Baseline MLR                      Station / Stop["MTA Subway Complex 425"]  2.647137                
Baseline MLR                      Station / Stop["MTA Subway Complex 426"]  2.287616                
Baseline MLR                      Station / Stop["MTA Subway Complex 427"]  2.376478                
Baseline MLR                      Station / Stop["MTA Subway Complex 428"]  2.649528                
Baseline MLR                      Station / Stop["MTA Subway Complex 429"]  2.651215                
Baseline MLR                       Station / Stop["MTA Subway Complex 43"]  2.820763                
Baseline MLR                      Station / Stop["MTA Subway Complex 430"]  3.196600                
Baseline MLR                      Station / Stop["MTA Subway Complex 431"]  2.745871                
Baseline MLR                      Station / Stop["MTA Subway Complex 432"]  2.558380                
Baseline MLR                      Station / Stop["MTA Subway Complex 433"]  2.285197                
Baseline MLR                      Station / Stop["MTA Subway Complex 434"]  2.733505                
Baseline MLR                      Station / Stop["MTA Subway Complex 436"]  2.828342                
Baseline MLR                      Station / Stop["MTA Subway Complex 437"]  2.645628                
Baseline MLR                      Station / Stop["MTA Subway Complex 438"]  2.648108                
Baseline MLR                      Station / Stop["MTA Subway Complex 439"]  2.921120                
Baseline MLR                       Station / Stop["MTA Subway Complex 44"]  2.186117                
Baseline MLR                      Station / Stop["MTA Subway Complex 440"]  2.647725                
Baseline MLR                      Station / Stop["MTA Subway Complex 441"]  3.474827                
Baseline MLR                      Station / Stop["MTA Subway Complex 442"]  2.464243                
Baseline MLR                      Station / Stop["MTA Subway Complex 443"]  2.648712                
Baseline MLR                      Station / Stop["MTA Subway Complex 444"]  2.280347                
Baseline MLR                      Station / Stop["MTA Subway Complex 445"]  2.923251                
Baseline MLR                      Station / Stop["MTA Subway Complex 446"]  2.551967                
Baseline MLR                      Station / Stop["MTA Subway Complex 447"]  2.911735                
Baseline MLR                      Station / Stop["MTA Subway Complex 448"]  2.829517                
Baseline MLR                      Station / Stop["MTA Subway Complex 449"]  3.010949                
Baseline MLR                       Station / Stop["MTA Subway Complex 45"]  3.193444                
Baseline MLR                      Station / Stop["MTA Subway Complex 450"]  2.637208                
Baseline MLR                      Station / Stop["MTA Subway Complex 451"]  2.274984                
Baseline MLR                      Station / Stop["MTA Subway Complex 452"]  2.731780                
Baseline MLR                      Station / Stop["MTA Subway Complex 453"]  3.454727                
Baseline MLR                      Station / Stop["MTA Subway Complex 455"]  3.009696                
Baseline MLR                      Station / Stop["MTA Subway Complex 456"]  3.100035                
Baseline MLR                      Station / Stop["MTA Subway Complex 457"]  2.921214                
Baseline MLR                      Station / Stop["MTA Subway Complex 458"]  2.456510                
Baseline MLR                      Station / Stop["MTA Subway Complex 459"]  2.190390                
Baseline MLR                       Station / Stop["MTA Subway Complex 46"]  2.460296                
Baseline MLR                      Station / Stop["MTA Subway Complex 460"]  2.828082                
Baseline MLR                      Station / Stop["MTA Subway Complex 461"]  2.666134                
Baseline MLR                      Station / Stop["MTA Subway Complex 463"]  2.559645                
Baseline MLR                      Station / Stop["MTA Subway Complex 464"]  3.274560                
Baseline MLR                       Station / Stop["MTA Subway Complex 47"]  2.823140                
Baseline MLR                      Station / Stop["MTA Subway Complex 471"]  3.183119                
Baseline MLR                      Station / Stop["MTA Subway Complex 475"]  2.548918                
Baseline MLR                      Station / Stop["MTA Subway Complex 476"]  3.089653                
Baseline MLR                      Station / Stop["MTA Subway Complex 477"]  3.095074                
Baseline MLR                       Station / Stop["MTA Subway Complex 48"]  2.919556                
Baseline MLR                       Station / Stop["MTA Subway Complex 49"]  2.734131                
Baseline MLR                        Station / Stop["MTA Subway Complex 5"]  3.097025                
Baseline MLR                       Station / Stop["MTA Subway Complex 50"]  2.554523                
Baseline MLR                       Station / Stop["MTA Subway Complex 51"]  2.545007                
Baseline MLR                       Station / Stop["MTA Subway Complex 52"]  3.189491                
Baseline MLR                       Station / Stop["MTA Subway Complex 53"]  2.005377                
Baseline MLR                       Station / Stop["MTA Subway Complex 54"]  2.370777                
Baseline MLR                       Station / Stop["MTA Subway Complex 55"]  2.725551                
Baseline MLR                       Station / Stop["MTA Subway Complex 56"]  2.647917                
Baseline MLR                       Station / Stop["MTA Subway Complex 57"]  2.195854                
Baseline MLR                       Station / Stop["MTA Subway Complex 58"]  3.343776                
Baseline MLR                       Station / Stop["MTA Subway Complex 59"]  2.733769                
Baseline MLR                        Station / Stop["MTA Subway Complex 6"]  1.918008                
Baseline MLR                       Station / Stop["MTA Subway Complex 60"]  2.370548                
Baseline MLR                      Station / Stop["MTA Subway Complex 601"]  3.146144                
Baseline MLR                      Station / Stop["MTA Subway Complex 602"]  2.881650                
Baseline MLR                      Station / Stop["MTA Subway Complex 603"]  2.668645                
Baseline MLR                      Station / Stop["MTA Subway Complex 604"]  2.561826                
Baseline MLR                      Station / Stop["MTA Subway Complex 605"]  2.018256                
Baseline MLR                      Station / Stop["MTA Subway Complex 606"]  2.845230                
Baseline MLR                      Station / Stop["MTA Subway Complex 607"]  2.869488                
Baseline MLR                      Station / Stop["MTA Subway Complex 608"]  3.414924                
Baseline MLR                      Station / Stop["MTA Subway Complex 609"]  2.664800                
Baseline MLR                       Station / Stop["MTA Subway Complex 61"]  3.104751                
Baseline MLR                      Station / Stop["MTA Subway Complex 610"]  2.293051                
Baseline MLR                      Station / Stop["MTA Subway Complex 611"]  3.065543                
Baseline MLR                      Station / Stop["MTA Subway Complex 612"]  2.377401                
Baseline MLR                      Station / Stop["MTA Subway Complex 613"]  3.873216                
Baseline MLR                      Station / Stop["MTA Subway Complex 614"]  2.300516                
Baseline MLR                      Station / Stop["MTA Subway Complex 615"]  2.392689                
Baseline MLR                      Station / Stop["MTA Subway Complex 616"]  2.870991                
Baseline MLR                      Station / Stop["MTA Subway Complex 617"]  2.975359                
Baseline MLR                      Station / Stop["MTA Subway Complex 618"]  2.485884                
Baseline MLR                      Station / Stop["MTA Subway Complex 619"]  2.944597                
Baseline MLR                       Station / Stop["MTA Subway Complex 62"]  2.649753                
Baseline MLR                      Station / Stop["MTA Subway Complex 620"]  2.955619                
Baseline MLR                      Station / Stop["MTA Subway Complex 621"]  2.604144                
Baseline MLR                      Station / Stop["MTA Subway Complex 622"]  3.139036                
Baseline MLR                      Station / Stop["MTA Subway Complex 623"]  3.528000                
Baseline MLR                      Station / Stop["MTA Subway Complex 624"]  2.865771                
Baseline MLR                      Station / Stop["MTA Subway Complex 625"]  3.302158                
Baseline MLR                      Station / Stop["MTA Subway Complex 626"]  3.137597                
Baseline MLR                      Station / Stop["MTA Subway Complex 627"]  2.556570                
Baseline MLR                      Station / Stop["MTA Subway Complex 628"]  3.330443                
Baseline MLR                      Station / Stop["MTA Subway Complex 629"]  3.204876                
Baseline MLR                      Station / Stop["MTA Subway Complex 630"]  2.748166                
Baseline MLR                      Station / Stop["MTA Subway Complex 635"]  2.929437                
Baseline MLR                      Station / Stop["MTA Subway Complex 636"]  2.392290                
Baseline MLR                       Station / Stop["MTA Subway Complex 64"]  3.005546                
Baseline MLR                       Station / Stop["MTA Subway Complex 65"]  3.468062                
Baseline MLR                       Station / Stop["MTA Subway Complex 66"]  2.641677                
Baseline MLR                       Station / Stop["MTA Subway Complex 67"]  2.465661                
Baseline MLR                       Station / Stop["MTA Subway Complex 68"]  2.367936                
Baseline MLR                       Station / Stop["MTA Subway Complex 69"]  3.103557                
Baseline MLR                       Station / Stop["MTA Subway Complex 70"]  2.193476                
Baseline MLR                       Station / Stop["MTA Subway Complex 71"]  2.820168                
Baseline MLR                       Station / Stop["MTA Subway Complex 72"]  2.642966                
Baseline MLR                       Station / Stop["MTA Subway Complex 74"]  2.824420                
Baseline MLR                       Station / Stop["MTA Subway Complex 75"]  2.917141                
Baseline MLR                       Station / Stop["MTA Subway Complex 76"]  2.821551                
Baseline MLR                       Station / Stop["MTA Subway Complex 77"]  2.374360                
Baseline MLR                       Station / Stop["MTA Subway Complex 78"]  2.555860                
Baseline MLR                       Station / Stop["MTA Subway Complex 79"]  3.102280                
Baseline MLR                        Station / Stop["MTA Subway Complex 8"]  2.470962                
Baseline MLR                       Station / Stop["MTA Subway Complex 80"]  2.099726                
Baseline MLR                       Station / Stop["MTA Subway Complex 81"]  2.372599                
Baseline MLR                       Station / Stop["MTA Subway Complex 82"]  2.739651                
Baseline MLR                       Station / Stop["MTA Subway Complex 83"]  2.829096                
Baseline MLR                       Station / Stop["MTA Subway Complex 84"]  1.824994                
Baseline MLR                       Station / Stop["MTA Subway Complex 85"]  3.005757                
Baseline MLR                       Station / Stop["MTA Subway Complex 86"]  2.558022                
Baseline MLR                       Station / Stop["MTA Subway Complex 87"]  2.371554                
Baseline MLR                       Station / Stop["MTA Subway Complex 88"]  2.373733                
Baseline MLR                       Station / Stop["MTA Subway Complex 89"]  3.470210                
Baseline MLR                        Station / Stop["MTA Subway Complex 9"]  3.491161                
Baseline MLR                       Station / Stop["MTA Subway Complex 90"]  2.282412                
Baseline MLR                       Station / Stop["MTA Subway Complex 91"]  2.555565                
Baseline MLR                       Station / Stop["MTA Subway Complex 93"]  3.559678                
Baseline MLR                       Station / Stop["MTA Subway Complex 94"]  2.644745                
Baseline MLR                       Station / Stop["MTA Subway Complex 95"]  3.277377                
Baseline MLR                       Station / Stop["MTA Subway Complex 96"]  2.640564                
Baseline MLR                       Station / Stop["MTA Subway Complex 97"]  2.735454                
Baseline MLR                       Station / Stop["MTA Subway Complex 98"]  3.736155                
Baseline MLR                       Station / Stop["MTA Subway Complex 99"]  2.376354                
Baseline MLR                                        Time of Day["Evening"]  2.083272                
Baseline MLR                                         Time of Day["Midday"]  2.068381                
Baseline MLR                                        Time of Day["Morning"]  2.227324                
Baseline MLR                                          Time of Day["Night"]  3.533548                
Baseline MLR                                         Day of Week["Monday"]  2.042831                
Baseline MLR                                       Day of Week["Saturday"]  1.862720                
Baseline MLR                                         Day of Week["Sunday"]  1.931718                
Baseline MLR                                       Day of Week["Thursday"]  1.992643                
Baseline MLR                                        Day of Week["Tuesday"]  2.041870                
Baseline MLR                                      Day of Week["Wednesday"]  1.986116                
Baseline MLR                                        Month of Year["March"]  1.369677                
Baseline MLR                                     Month of Year["November"]  1.332818                
Enhanced MLR                                              Passenger Volume 18.424961     High (> 10)
Enhanced MLR                                             Vehicle Frequency 26.978769     High (> 10)
Enhanced MLR                       Station / Stop["MTA Subway Complex 10"]  2.765594                
Enhanced MLR                      Station / Stop["MTA Subway Complex 100"]  2.289782                
Enhanced MLR                      Station / Stop["MTA Subway Complex 101"]  3.289009                
Enhanced MLR                      Station / Stop["MTA Subway Complex 103"]  2.933092                
Enhanced MLR                      Station / Stop["MTA Subway Complex 107"]  2.928703                
Enhanced MLR                      Station / Stop["MTA Subway Complex 108"]  2.746880                
Enhanced MLR                      Station / Stop["MTA Subway Complex 109"]  2.188584                
Enhanced MLR                      Station / Stop["MTA Subway Complex 110"]  2.556405                
Enhanced MLR                      Station / Stop["MTA Subway Complex 111"]  2.378878                
Enhanced MLR                      Station / Stop["MTA Subway Complex 113"]  2.374299                
Enhanced MLR                      Station / Stop["MTA Subway Complex 114"]  3.110382                
Enhanced MLR                      Station / Stop["MTA Subway Complex 118"]  3.387015                
Enhanced MLR                      Station / Stop["MTA Subway Complex 119"]  2.295110                
Enhanced MLR                      Station / Stop["MTA Subway Complex 120"]  2.770822                
Enhanced MLR                      Station / Stop["MTA Subway Complex 122"]  2.837509                
Enhanced MLR                      Station / Stop["MTA Subway Complex 123"]  2.288929                
Enhanced MLR                      Station / Stop["MTA Subway Complex 124"]  3.388979                
Enhanced MLR                      Station / Stop["MTA Subway Complex 125"]  2.835265                
Enhanced MLR                      Station / Stop["MTA Subway Complex 126"]  1.825463                
Enhanced MLR                      Station / Stop["MTA Subway Complex 127"]  2.558293                
Enhanced MLR                      Station / Stop["MTA Subway Complex 129"]  3.206676                
Enhanced MLR                       Station / Stop["MTA Subway Complex 13"]  2.294201                
Enhanced MLR                      Station / Stop["MTA Subway Complex 130"]  2.384898                
Enhanced MLR                      Station / Stop["MTA Subway Complex 131"]  2.667732                
Enhanced MLR                      Station / Stop["MTA Subway Complex 133"]  2.016214                
Enhanced MLR                      Station / Stop["MTA Subway Complex 134"]  2.756727                
Enhanced MLR                      Station / Stop["MTA Subway Complex 135"]  2.114561                
Enhanced MLR                      Station / Stop["MTA Subway Complex 136"]  2.013909                
Enhanced MLR                      Station / Stop["MTA Subway Complex 137"]  2.476203                
Enhanced MLR                      Station / Stop["MTA Subway Complex 138"]  2.828340                
Enhanced MLR                       Station / Stop["MTA Subway Complex 14"]  2.845291                
Enhanced MLR                      Station / Stop["MTA Subway Complex 141"]  1.832250                
Enhanced MLR                      Station / Stop["MTA Subway Complex 143"]  2.643113                
Enhanced MLR                      Station / Stop["MTA Subway Complex 144"]  2.740509                
Enhanced MLR                      Station / Stop["MTA Subway Complex 145"]  2.561493                
Enhanced MLR                      Station / Stop["MTA Subway Complex 146"]  2.827708                
Enhanced MLR                      Station / Stop["MTA Subway Complex 147"]  2.737701                
Enhanced MLR                      Station / Stop["MTA Subway Complex 149"]  2.284734                
Enhanced MLR                      Station / Stop["MTA Subway Complex 150"]  3.020433                
Enhanced MLR                      Station / Stop["MTA Subway Complex 151"]  2.029752                
Enhanced MLR                      Station / Stop["MTA Subway Complex 152"]  2.559854                
Enhanced MLR                      Station / Stop["MTA Subway Complex 153"]  3.424184                
Enhanced MLR                      Station / Stop["MTA Subway Complex 154"]  2.831482                
Enhanced MLR                      Station / Stop["MTA Subway Complex 155"]  2.374563                
Enhanced MLR                      Station / Stop["MTA Subway Complex 156"]  3.202076                
Enhanced MLR                      Station / Stop["MTA Subway Complex 157"]  3.018331                
Enhanced MLR                      Station / Stop["MTA Subway Complex 158"]  2.830413                
Enhanced MLR                      Station / Stop["MTA Subway Complex 159"]  2.926616                
Enhanced MLR                       Station / Stop["MTA Subway Complex 16"]  3.289824                
Enhanced MLR                      Station / Stop["MTA Subway Complex 160"]  2.747925                
Enhanced MLR                      Station / Stop["MTA Subway Complex 162"]  2.382865                
Enhanced MLR                      Station / Stop["MTA Subway Complex 164"]  2.698078                
Enhanced MLR                      Station / Stop["MTA Subway Complex 165"]  2.746937                
Enhanced MLR                      Station / Stop["MTA Subway Complex 167"]  2.908824                
Enhanced MLR                      Station / Stop["MTA Subway Complex 168"]  2.565523                
Enhanced MLR                      Station / Stop["MTA Subway Complex 169"]  2.955744                
Enhanced MLR                       Station / Stop["MTA Subway Complex 17"]  2.473064                
Enhanced MLR                      Station / Stop["MTA Subway Complex 173"]  2.287005                
Enhanced MLR                      Station / Stop["MTA Subway Complex 175"]  3.137600                
Enhanced MLR                      Station / Stop["MTA Subway Complex 176"]  2.750713                
Enhanced MLR                      Station / Stop["MTA Subway Complex 177"]  3.201548                
Enhanced MLR                      Station / Stop["MTA Subway Complex 179"]  3.289217                
Enhanced MLR                      Station / Stop["MTA Subway Complex 180"]  2.284734                
Enhanced MLR                      Station / Stop["MTA Subway Complex 181"]  2.738886                
Enhanced MLR                      Station / Stop["MTA Subway Complex 182"]  2.556902                
Enhanced MLR                      Station / Stop["MTA Subway Complex 183"]  2.741077                
Enhanced MLR                      Station / Stop["MTA Subway Complex 185"]  2.292194                
Enhanced MLR                      Station / Stop["MTA Subway Complex 186"]  2.845535                
Enhanced MLR                      Station / Stop["MTA Subway Complex 187"]  3.115659                
Enhanced MLR                      Station / Stop["MTA Subway Complex 188"]  2.476939                
Enhanced MLR                      Station / Stop["MTA Subway Complex 189"]  3.283197                
Enhanced MLR                      Station / Stop["MTA Subway Complex 190"]  2.557333                
Enhanced MLR                      Station / Stop["MTA Subway Complex 191"]  2.840290                
Enhanced MLR                      Station / Stop["MTA Subway Complex 192"]  2.645893                
Enhanced MLR                      Station / Stop["MTA Subway Complex 193"]  2.564601                
Enhanced MLR                      Station / Stop["MTA Subway Complex 194"]  2.757099                
Enhanced MLR                      Station / Stop["MTA Subway Complex 195"]  2.663028                
Enhanced MLR                      Station / Stop["MTA Subway Complex 196"]  2.309741                
Enhanced MLR                      Station / Stop["MTA Subway Complex 197"]  3.214702                
Enhanced MLR                      Station / Stop["MTA Subway Complex 198"]  2.931092                
Enhanced MLR                      Station / Stop["MTA Subway Complex 199"]  2.483428                
Enhanced MLR                        Station / Stop["MTA Subway Complex 2"]  2.098520                
Enhanced MLR                       Station / Stop["MTA Subway Complex 20"]  2.564693                
Enhanced MLR                      Station / Stop["MTA Subway Complex 200"]  2.587861                
Enhanced MLR                      Station / Stop["MTA Subway Complex 201"]  2.029584                
Enhanced MLR                      Station / Stop["MTA Subway Complex 202"]  1.559409                
Enhanced MLR                      Station / Stop["MTA Subway Complex 203"]  2.118497                
Enhanced MLR                      Station / Stop["MTA Subway Complex 204"]  2.661670                
Enhanced MLR                      Station / Stop["MTA Subway Complex 205"]  2.395157                
Enhanced MLR                      Station / Stop["MTA Subway Complex 206"]  2.017112                
Enhanced MLR                      Station / Stop["MTA Subway Complex 207"]  2.021038                
Enhanced MLR                      Station / Stop["MTA Subway Complex 208"]  2.210216                
Enhanced MLR                      Station / Stop["MTA Subway Complex 209"]  2.480028                
Enhanced MLR                      Station / Stop["MTA Subway Complex 210"]  3.007444                
Enhanced MLR                      Station / Stop["MTA Subway Complex 211"]  2.196922                
Enhanced MLR                      Station / Stop["MTA Subway Complex 212"]  3.017963                
Enhanced MLR                      Station / Stop["MTA Subway Complex 213"]  3.012010                
Enhanced MLR                      Station / Stop["MTA Subway Complex 214"]  2.835725                
Enhanced MLR                      Station / Stop["MTA Subway Complex 215"]  4.201958                
Enhanced MLR                      Station / Stop["MTA Subway Complex 216"]  2.931496                
Enhanced MLR                      Station / Stop["MTA Subway Complex 217"]  2.378671                
Enhanced MLR                      Station / Stop["MTA Subway Complex 218"]  3.102280                
Enhanced MLR                       Station / Stop["MTA Subway Complex 22"]  3.116095                
Enhanced MLR                      Station / Stop["MTA Subway Complex 220"]  3.304110                
Enhanced MLR                      Station / Stop["MTA Subway Complex 221"]  3.192977                
Enhanced MLR                      Station / Stop["MTA Subway Complex 222"]  2.737033                
Enhanced MLR                      Station / Stop["MTA Subway Complex 223"]  3.309527                
Enhanced MLR                      Station / Stop["MTA Subway Complex 224"]  3.211506                
Enhanced MLR                      Station / Stop["MTA Subway Complex 225"]  2.884271                
Enhanced MLR                      Station / Stop["MTA Subway Complex 228"]  3.202185                
Enhanced MLR                      Station / Stop["MTA Subway Complex 231"]  3.300014                
Enhanced MLR                      Station / Stop["MTA Subway Complex 232"]  3.145446                
Enhanced MLR                      Station / Stop["MTA Subway Complex 234"]  2.188447                
Enhanced MLR                      Station / Stop["MTA Subway Complex 235"]  3.028375                
Enhanced MLR                      Station / Stop["MTA Subway Complex 236"]  2.748360                
Enhanced MLR                      Station / Stop["MTA Subway Complex 237"]  2.470466                
Enhanced MLR                      Station / Stop["MTA Subway Complex 238"]  2.670755                
Enhanced MLR                      Station / Stop["MTA Subway Complex 240"]  3.112156                
Enhanced MLR                      Station / Stop["MTA Subway Complex 241"]  3.854473                
Enhanced MLR                      Station / Stop["MTA Subway Complex 242"]  3.852397                
Enhanced MLR                      Station / Stop["MTA Subway Complex 243"]  2.569798                
Enhanced MLR                      Station / Stop["MTA Subway Complex 244"]  2.925627                
Enhanced MLR                      Station / Stop["MTA Subway Complex 245"]  2.933470                
Enhanced MLR                      Station / Stop["MTA Subway Complex 246"]  2.295985                
Enhanced MLR                      Station / Stop["MTA Subway Complex 247"]  2.294649                
Enhanced MLR                      Station / Stop["MTA Subway Complex 248"]  2.748144                
Enhanced MLR                      Station / Stop["MTA Subway Complex 249"]  2.750986                
Enhanced MLR                      Station / Stop["MTA Subway Complex 250"]  2.758011                
Enhanced MLR                      Station / Stop["MTA Subway Complex 251"]  3.031246                
Enhanced MLR                      Station / Stop["MTA Subway Complex 252"]  3.576875                
Enhanced MLR                      Station / Stop["MTA Subway Complex 253"]  3.486487                
Enhanced MLR                      Station / Stop["MTA Subway Complex 254"]  2.644813                
Enhanced MLR                      Station / Stop["MTA Subway Complex 255"]  2.101523                
Enhanced MLR                      Station / Stop["MTA Subway Complex 256"]  3.195029                
Enhanced MLR                      Station / Stop["MTA Subway Complex 257"]  3.567226                
Enhanced MLR                      Station / Stop["MTA Subway Complex 258"]  2.478319                
Enhanced MLR                      Station / Stop["MTA Subway Complex 259"]  2.753660                
Enhanced MLR                       Station / Stop["MTA Subway Complex 26"]  2.113910                
Enhanced MLR                      Station / Stop["MTA Subway Complex 260"]  2.386799                
Enhanced MLR                      Station / Stop["MTA Subway Complex 261"]  2.489759                
Enhanced MLR                      Station / Stop["MTA Subway Complex 262"]  3.389136                
Enhanced MLR                      Station / Stop["MTA Subway Complex 263"]  3.465988                
Enhanced MLR                      Station / Stop["MTA Subway Complex 264"]  2.643904                
Enhanced MLR                      Station / Stop["MTA Subway Complex 265"]  2.917386                
Enhanced MLR                      Station / Stop["MTA Subway Complex 266"]  2.923409                
Enhanced MLR                      Station / Stop["MTA Subway Complex 268"]  2.383942                
Enhanced MLR                      Station / Stop["MTA Subway Complex 269"]  2.287574                
Enhanced MLR                      Station / Stop["MTA Subway Complex 270"]  2.742243                
Enhanced MLR                      Station / Stop["MTA Subway Complex 271"]  2.375992                
Enhanced MLR                      Station / Stop["MTA Subway Complex 272"]  3.027281                
Enhanced MLR                      Station / Stop["MTA Subway Complex 273"]  2.679470                
Enhanced MLR                      Station / Stop["MTA Subway Complex 276"]  2.849069                
Enhanced MLR                      Station / Stop["MTA Subway Complex 277"]  2.398116                
Enhanced MLR                      Station / Stop["MTA Subway Complex 278"]  3.017701                
Enhanced MLR                      Station / Stop["MTA Subway Complex 279"]  3.039870                
Enhanced MLR                       Station / Stop["MTA Subway Complex 28"]  2.739002                
Enhanced MLR                      Station / Stop["MTA Subway Complex 280"]  2.562037                
Enhanced MLR                      Station / Stop["MTA Subway Complex 282"]  3.024429                
Enhanced MLR                      Station / Stop["MTA Subway Complex 283"]  2.833249                
Enhanced MLR                      Station / Stop["MTA Subway Complex 284"]  3.915402                
Enhanced MLR                      Station / Stop["MTA Subway Complex 286"]  2.650140                
Enhanced MLR                      Station / Stop["MTA Subway Complex 287"]  2.565077                
Enhanced MLR                      Station / Stop["MTA Subway Complex 288"]  3.019081                
Enhanced MLR                      Station / Stop["MTA Subway Complex 289"]  2.918510                
Enhanced MLR                      Station / Stop["MTA Subway Complex 290"]  2.927214                
Enhanced MLR                      Station / Stop["MTA Subway Complex 291"]  3.291538                
Enhanced MLR                      Station / Stop["MTA Subway Complex 292"]  2.924893                
Enhanced MLR                      Station / Stop["MTA Subway Complex 293"]  2.190505                
Enhanced MLR                      Station / Stop["MTA Subway Complex 294"]  2.382161                
Enhanced MLR                      Station / Stop["MTA Subway Complex 295"]  3.283164                
Enhanced MLR                      Station / Stop["MTA Subway Complex 296"]  3.112119                
Enhanced MLR                      Station / Stop["MTA Subway Complex 297"]  2.201242                
Enhanced MLR                      Station / Stop["MTA Subway Complex 298"]  1.921130                
Enhanced MLR                      Station / Stop["MTA Subway Complex 299"]  2.650669                
Enhanced MLR                        Station / Stop["MTA Subway Complex 3"]  1.914452                
Enhanced MLR                       Station / Stop["MTA Subway Complex 30"]  3.106423                
Enhanced MLR                      Station / Stop["MTA Subway Complex 300"]  2.649849                
Enhanced MLR                      Station / Stop["MTA Subway Complex 301"]  2.465660                
Enhanced MLR                      Station / Stop["MTA Subway Complex 303"]  2.922435                
Enhanced MLR                      Station / Stop["MTA Subway Complex 304"]  2.099592                
Enhanced MLR                      Station / Stop["MTA Subway Complex 305"]  3.097122                
Enhanced MLR                      Station / Stop["MTA Subway Complex 306"]  2.193802                
Enhanced MLR                      Station / Stop["MTA Subway Complex 307"]  2.383690                
Enhanced MLR                      Station / Stop["MTA Subway Complex 308"]  2.641522                
Enhanced MLR                      Station / Stop["MTA Subway Complex 309"]  2.826710                
Enhanced MLR                       Station / Stop["MTA Subway Complex 31"]  2.755337                
Enhanced MLR                      Station / Stop["MTA Subway Complex 310"]  3.088215                
Enhanced MLR                      Station / Stop["MTA Subway Complex 311"]  3.012929                
Enhanced MLR                      Station / Stop["MTA Subway Complex 312"]  2.838425                
Enhanced MLR                      Station / Stop["MTA Subway Complex 313"]  3.057856                
Enhanced MLR                      Station / Stop["MTA Subway Complex 314"]  2.934245                
Enhanced MLR                      Station / Stop["MTA Subway Complex 316"]  2.570207                
Enhanced MLR                      Station / Stop["MTA Subway Complex 318"]  3.071116                
Enhanced MLR                      Station / Stop["MTA Subway Complex 319"]  2.470021                
Enhanced MLR                       Station / Stop["MTA Subway Complex 32"]  2.670835                
Enhanced MLR                      Station / Stop["MTA Subway Complex 320"]  2.931138                
Enhanced MLR                      Station / Stop["MTA Subway Complex 321"]  2.380096                
Enhanced MLR                      Station / Stop["MTA Subway Complex 323"]  2.852292                
Enhanced MLR                      Station / Stop["MTA Subway Complex 324"]  3.113276                
Enhanced MLR                      Station / Stop["MTA Subway Complex 325"]  2.747276                
Enhanced MLR                      Station / Stop["MTA Subway Complex 326"]  2.563666                
Enhanced MLR                      Station / Stop["MTA Subway Complex 327"]  2.519849                
Enhanced MLR                      Station / Stop["MTA Subway Complex 328"]  3.104666                
Enhanced MLR                      Station / Stop["MTA Subway Complex 329"]  2.378894                
Enhanced MLR                       Station / Stop["MTA Subway Complex 33"]  2.913995                
Enhanced MLR                      Station / Stop["MTA Subway Complex 333"]  2.928874                
Enhanced MLR                      Station / Stop["MTA Subway Complex 334"]  2.383015                
Enhanced MLR                      Station / Stop["MTA Subway Complex 336"]  2.657317                
Enhanced MLR                      Station / Stop["MTA Subway Complex 337"]  2.780348                
Enhanced MLR                      Station / Stop["MTA Subway Complex 339"]  3.033707                
Enhanced MLR                       Station / Stop["MTA Subway Complex 34"]  2.651436                
Enhanced MLR                      Station / Stop["MTA Subway Complex 340"]  2.846620                
Enhanced MLR                      Station / Stop["MTA Subway Complex 341"]  2.666058                
Enhanced MLR                      Station / Stop["MTA Subway Complex 343"]  2.836932                
Enhanced MLR                      Station / Stop["MTA Subway Complex 344"]  2.465826                
Enhanced MLR                      Station / Stop["MTA Subway Complex 345"]  3.290037                
Enhanced MLR                      Station / Stop["MTA Subway Complex 346"]  3.280742                
Enhanced MLR                      Station / Stop["MTA Subway Complex 347"]  2.934739                
Enhanced MLR                      Station / Stop["MTA Subway Complex 348"]  2.561554                
Enhanced MLR                      Station / Stop["MTA Subway Complex 349"]  2.931946                
Enhanced MLR                       Station / Stop["MTA Subway Complex 35"]  2.555190                
Enhanced MLR                      Station / Stop["MTA Subway Complex 350"]  3.024101                
Enhanced MLR                      Station / Stop["MTA Subway Complex 351"]  2.841382                
Enhanced MLR                      Station / Stop["MTA Subway Complex 352"]  2.472698                
Enhanced MLR                      Station / Stop["MTA Subway Complex 353"]  2.384659                
Enhanced MLR                      Station / Stop["MTA Subway Complex 354"]  2.658223                
Enhanced MLR                      Station / Stop["MTA Subway Complex 355"]  2.471838                
Enhanced MLR                      Station / Stop["MTA Subway Complex 356"]  3.199423                
Enhanced MLR                      Station / Stop["MTA Subway Complex 357"]  3.023988                
Enhanced MLR                      Station / Stop["MTA Subway Complex 358"]  2.654144                
Enhanced MLR                      Station / Stop["MTA Subway Complex 359"]  2.186390                
Enhanced MLR                       Station / Stop["MTA Subway Complex 36"]  3.373405                
Enhanced MLR                      Station / Stop["MTA Subway Complex 360"]  2.470867                
Enhanced MLR                      Station / Stop["MTA Subway Complex 361"]  2.569553                
Enhanced MLR                      Station / Stop["MTA Subway Complex 362"]  2.659689                
Enhanced MLR                      Station / Stop["MTA Subway Complex 363"]  2.652819                
Enhanced MLR                      Station / Stop["MTA Subway Complex 364"]  2.747822                
Enhanced MLR                      Station / Stop["MTA Subway Complex 365"]  2.554915                
Enhanced MLR                      Station / Stop["MTA Subway Complex 366"]  2.922539                
Enhanced MLR                      Station / Stop["MTA Subway Complex 367"]  2.930279                
Enhanced MLR                      Station / Stop["MTA Subway Complex 368"]  2.555376                
Enhanced MLR                      Station / Stop["MTA Subway Complex 369"]  2.740235                
Enhanced MLR                       Station / Stop["MTA Subway Complex 37"]  2.833847                
Enhanced MLR                      Station / Stop["MTA Subway Complex 370"]  2.658707                
Enhanced MLR                      Station / Stop["MTA Subway Complex 371"]  2.551822                
Enhanced MLR                      Station / Stop["MTA Subway Complex 372"]  1.921484                
Enhanced MLR                      Station / Stop["MTA Subway Complex 373"]  2.288676                
Enhanced MLR                      Station / Stop["MTA Subway Complex 374"]  2.750917                
Enhanced MLR                      Station / Stop["MTA Subway Complex 375"]  2.567326                
Enhanced MLR                      Station / Stop["MTA Subway Complex 376"]  2.924627                
Enhanced MLR                      Station / Stop["MTA Subway Complex 377"]  2.468458                
Enhanced MLR                      Station / Stop["MTA Subway Complex 378"]  2.190250                
Enhanced MLR                      Station / Stop["MTA Subway Complex 379"]  2.554539                
Enhanced MLR                       Station / Stop["MTA Subway Complex 38"]  2.915877                
Enhanced MLR                      Station / Stop["MTA Subway Complex 380"]  2.470239                
Enhanced MLR                      Station / Stop["MTA Subway Complex 381"]  2.283047                
Enhanced MLR                      Station / Stop["MTA Subway Complex 382"]  2.459140                
Enhanced MLR                      Station / Stop["MTA Subway Complex 383"]  2.468329                
Enhanced MLR                      Station / Stop["MTA Subway Complex 384"]  2.466617                
Enhanced MLR                      Station / Stop["MTA Subway Complex 385"]  2.928184                
Enhanced MLR                      Station / Stop["MTA Subway Complex 386"]  2.742877                
Enhanced MLR                      Station / Stop["MTA Subway Complex 387"]  3.200818                
Enhanced MLR                      Station / Stop["MTA Subway Complex 388"]  2.641260                
Enhanced MLR                       Station / Stop["MTA Subway Complex 39"]  3.017099                
Enhanced MLR                      Station / Stop["MTA Subway Complex 391"]  2.475821                
Enhanced MLR                      Station / Stop["MTA Subway Complex 392"]  2.695222                
Enhanced MLR                      Station / Stop["MTA Subway Complex 393"]  2.921784                
Enhanced MLR                      Station / Stop["MTA Subway Complex 394"]  2.648551                
Enhanced MLR                      Station / Stop["MTA Subway Complex 395"]  2.927145                
Enhanced MLR                      Station / Stop["MTA Subway Complex 396"]  2.742918                
Enhanced MLR                      Station / Stop["MTA Subway Complex 397"]  1.957914                
Enhanced MLR                      Station / Stop["MTA Subway Complex 398"]  2.291749                
Enhanced MLR                      Station / Stop["MTA Subway Complex 399"]  3.027680                
Enhanced MLR                        Station / Stop["MTA Subway Complex 4"]  3.188180                
Enhanced MLR                      Station / Stop["MTA Subway Complex 403"]  2.567153                
Enhanced MLR                      Station / Stop["MTA Subway Complex 404"]  2.388341                
Enhanced MLR                      Station / Stop["MTA Subway Complex 405"]  2.285381                
Enhanced MLR                      Station / Stop["MTA Subway Complex 407"]  2.374928                
Enhanced MLR                      Station / Stop["MTA Subway Complex 409"]  3.208853                
Enhanced MLR                       Station / Stop["MTA Subway Complex 41"]  2.741248                
Enhanced MLR                      Station / Stop["MTA Subway Complex 413"]  2.115691                
Enhanced MLR                      Station / Stop["MTA Subway Complex 414"]  2.754504                
Enhanced MLR                      Station / Stop["MTA Subway Complex 416"]  2.745596                
Enhanced MLR                      Station / Stop["MTA Subway Complex 417"]  3.297944                
Enhanced MLR                      Station / Stop["MTA Subway Complex 418"]  2.836133                
Enhanced MLR                      Station / Stop["MTA Subway Complex 419"]  1.931365                
Enhanced MLR                       Station / Stop["MTA Subway Complex 42"]  3.389330                
Enhanced MLR                      Station / Stop["MTA Subway Complex 420"]  2.661473                
Enhanced MLR                      Station / Stop["MTA Subway Complex 421"]  2.922540                
Enhanced MLR                      Station / Stop["MTA Subway Complex 422"]  2.842976                
Enhanced MLR                      Station / Stop["MTA Subway Complex 423"]  2.745873                
Enhanced MLR                      Station / Stop["MTA Subway Complex 424"]  2.830032                
Enhanced MLR                      Station / Stop["MTA Subway Complex 425"]  2.658081                
Enhanced MLR                      Station / Stop["MTA Subway Complex 426"]  2.291106                
Enhanced MLR                      Station / Stop["MTA Subway Complex 427"]  2.381839                
Enhanced MLR                      Station / Stop["MTA Subway Complex 428"]  2.653685                
Enhanced MLR                      Station / Stop["MTA Subway Complex 429"]  2.655096                
Enhanced MLR                       Station / Stop["MTA Subway Complex 43"]  2.827367                
Enhanced MLR                      Station / Stop["MTA Subway Complex 430"]  3.203230                
Enhanced MLR                      Station / Stop["MTA Subway Complex 431"]  2.752283                
Enhanced MLR                      Station / Stop["MTA Subway Complex 432"]  2.563989                
Enhanced MLR                      Station / Stop["MTA Subway Complex 433"]  2.288195                
Enhanced MLR                      Station / Stop["MTA Subway Complex 434"]  2.741651                
Enhanced MLR                      Station / Stop["MTA Subway Complex 436"]  2.839059                
Enhanced MLR                      Station / Stop["MTA Subway Complex 437"]  2.657747                
Enhanced MLR                      Station / Stop["MTA Subway Complex 438"]  2.653505                
Enhanced MLR                      Station / Stop["MTA Subway Complex 439"]  2.931514                
Enhanced MLR                       Station / Stop["MTA Subway Complex 44"]  2.190975                
Enhanced MLR                      Station / Stop["MTA Subway Complex 440"]  2.654577                
Enhanced MLR                      Station / Stop["MTA Subway Complex 441"]  3.482389                
Enhanced MLR                      Station / Stop["MTA Subway Complex 442"]  2.472056                
Enhanced MLR                      Station / Stop["MTA Subway Complex 443"]  2.659068                
Enhanced MLR                      Station / Stop["MTA Subway Complex 444"]  2.285254                
Enhanced MLR                      Station / Stop["MTA Subway Complex 445"]  2.935062                
Enhanced MLR                      Station / Stop["MTA Subway Complex 446"]  2.561337                
Enhanced MLR                      Station / Stop["MTA Subway Complex 447"]  2.919802                
Enhanced MLR                      Station / Stop["MTA Subway Complex 448"]  2.841102                
Enhanced MLR                      Station / Stop["MTA Subway Complex 449"]  3.015999                
Enhanced MLR                       Station / Stop["MTA Subway Complex 45"]  3.205546                
Enhanced MLR                      Station / Stop["MTA Subway Complex 450"]  2.641978                
Enhanced MLR                      Station / Stop["MTA Subway Complex 451"]  2.278243                
Enhanced MLR                      Station / Stop["MTA Subway Complex 452"]  2.738058                
Enhanced MLR                      Station / Stop["MTA Subway Complex 453"]  3.471659                
Enhanced MLR                      Station / Stop["MTA Subway Complex 455"]  3.020890                
Enhanced MLR                      Station / Stop["MTA Subway Complex 456"]  3.110340                
Enhanced MLR                      Station / Stop["MTA Subway Complex 457"]  2.931907                
Enhanced MLR                      Station / Stop["MTA Subway Complex 458"]  2.462354                
Enhanced MLR                      Station / Stop["MTA Subway Complex 459"]  2.194976                
Enhanced MLR                       Station / Stop["MTA Subway Complex 46"]  2.466461                
Enhanced MLR                      Station / Stop["MTA Subway Complex 460"]  2.841941                
Enhanced MLR                      Station / Stop["MTA Subway Complex 461"]  2.690020                
Enhanced MLR                      Station / Stop["MTA Subway Complex 463"]  2.566468                
Enhanced MLR                      Station / Stop["MTA Subway Complex 464"]  3.288159                
Enhanced MLR                       Station / Stop["MTA Subway Complex 47"]  2.829430                
Enhanced MLR                      Station / Stop["MTA Subway Complex 471"]  3.213766                
Enhanced MLR                      Station / Stop["MTA Subway Complex 475"]  2.573519                
Enhanced MLR                      Station / Stop["MTA Subway Complex 476"]  3.113167                
Enhanced MLR                      Station / Stop["MTA Subway Complex 477"]  3.132168                
Enhanced MLR                       Station / Stop["MTA Subway Complex 48"]  2.930182                
Enhanced MLR                       Station / Stop["MTA Subway Complex 49"]  2.741541                
Enhanced MLR                        Station / Stop["MTA Subway Complex 5"]  3.106395                
Enhanced MLR                       Station / Stop["MTA Subway Complex 50"]  2.562473                
Enhanced MLR                       Station / Stop["MTA Subway Complex 51"]  2.552167                
Enhanced MLR                       Station / Stop["MTA Subway Complex 52"]  3.198556                
Enhanced MLR                       Station / Stop["MTA Subway Complex 53"]  2.008983                
Enhanced MLR                       Station / Stop["MTA Subway Complex 54"]  2.376888                
Enhanced MLR                       Station / Stop["MTA Subway Complex 55"]  2.730871                
Enhanced MLR                       Station / Stop["MTA Subway Complex 56"]  2.657648                
Enhanced MLR                       Station / Stop["MTA Subway Complex 57"]  2.199705                
Enhanced MLR                       Station / Stop["MTA Subway Complex 58"]  3.357891                
Enhanced MLR                       Station / Stop["MTA Subway Complex 59"]  2.741012                
Enhanced MLR                        Station / Stop["MTA Subway Complex 6"]  1.921004                
Enhanced MLR                       Station / Stop["MTA Subway Complex 60"]  2.378236                
Enhanced MLR                      Station / Stop["MTA Subway Complex 601"]  3.196753                
Enhanced MLR                      Station / Stop["MTA Subway Complex 602"]  2.948666                
Enhanced MLR                      Station / Stop["MTA Subway Complex 603"]  2.677773                
Enhanced MLR                      Station / Stop["MTA Subway Complex 604"]  2.584299                
Enhanced MLR                      Station / Stop["MTA Subway Complex 605"]  2.032094                
Enhanced MLR                      Station / Stop["MTA Subway Complex 606"]  2.871156                
Enhanced MLR                      Station / Stop["MTA Subway Complex 607"]  2.926582                
Enhanced MLR                      Station / Stop["MTA Subway Complex 608"]  3.428868                
Enhanced MLR                      Station / Stop["MTA Subway Complex 609"]  2.697626                
Enhanced MLR                       Station / Stop["MTA Subway Complex 61"]  3.117776                
Enhanced MLR                      Station / Stop["MTA Subway Complex 610"]  2.314061                
Enhanced MLR                      Station / Stop["MTA Subway Complex 611"]  3.131863                
Enhanced MLR                      Station / Stop["MTA Subway Complex 612"]  2.401393                
Enhanced MLR                      Station / Stop["MTA Subway Complex 613"]  3.932788                
Enhanced MLR                      Station / Stop["MTA Subway Complex 614"]  2.327974                
Enhanced MLR                      Station / Stop["MTA Subway Complex 615"]  2.397820                
Enhanced MLR                      Station / Stop["MTA Subway Complex 616"]  2.926899                
Enhanced MLR                      Station / Stop["MTA Subway Complex 617"]  3.039428                
Enhanced MLR                      Station / Stop["MTA Subway Complex 618"]  2.519420                
Enhanced MLR                      Station / Stop["MTA Subway Complex 619"]  2.989792                
Enhanced MLR                       Station / Stop["MTA Subway Complex 62"]  2.659885                
Enhanced MLR                      Station / Stop["MTA Subway Complex 620"]  2.992399                
Enhanced MLR                      Station / Stop["MTA Subway Complex 621"]  2.611065                
Enhanced MLR                      Station / Stop["MTA Subway Complex 622"]  3.174205                
Enhanced MLR                      Station / Stop["MTA Subway Complex 623"]  3.592015                
Enhanced MLR                      Station / Stop["MTA Subway Complex 624"]  2.906982                
Enhanced MLR                      Station / Stop["MTA Subway Complex 625"]  3.351945                
Enhanced MLR                      Station / Stop["MTA Subway Complex 626"]  3.156378                
Enhanced MLR                      Station / Stop["MTA Subway Complex 627"]  2.563190                
Enhanced MLR                      Station / Stop["MTA Subway Complex 628"]  3.393415                
Enhanced MLR                      Station / Stop["MTA Subway Complex 629"]  3.227827                
Enhanced MLR                      Station / Stop["MTA Subway Complex 630"]  2.760706                
Enhanced MLR                      Station / Stop["MTA Subway Complex 635"]  2.953016                
Enhanced MLR                      Station / Stop["MTA Subway Complex 636"]  2.417117                
Enhanced MLR                       Station / Stop["MTA Subway Complex 64"]  3.011542                
Enhanced MLR                       Station / Stop["MTA Subway Complex 65"]  3.478131                
Enhanced MLR                       Station / Stop["MTA Subway Complex 66"]  2.646812                
Enhanced MLR                       Station / Stop["MTA Subway Complex 67"]  2.471626                
Enhanced MLR                       Station / Stop["MTA Subway Complex 68"]  2.371633                
Enhanced MLR                       Station / Stop["MTA Subway Complex 69"]  3.111704                
Enhanced MLR                       Station / Stop["MTA Subway Complex 70"]  2.199758                
Enhanced MLR                       Station / Stop["MTA Subway Complex 71"]  2.832459                
Enhanced MLR                       Station / Stop["MTA Subway Complex 72"]  2.650984                
Enhanced MLR                       Station / Stop["MTA Subway Complex 74"]  2.833465                
Enhanced MLR                       Station / Stop["MTA Subway Complex 75"]  2.924573                
Enhanced MLR                       Station / Stop["MTA Subway Complex 76"]  2.828412                
Enhanced MLR                       Station / Stop["MTA Subway Complex 77"]  2.382460                
Enhanced MLR                       Station / Stop["MTA Subway Complex 78"]  2.565330                
Enhanced MLR                       Station / Stop["MTA Subway Complex 79"]  3.113629                
Enhanced MLR                        Station / Stop["MTA Subway Complex 8"]  2.497504                
Enhanced MLR                       Station / Stop["MTA Subway Complex 80"]  2.106263                
Enhanced MLR                       Station / Stop["MTA Subway Complex 81"]  2.382258                
Enhanced MLR                       Station / Stop["MTA Subway Complex 82"]  2.751276                
Enhanced MLR                       Station / Stop["MTA Subway Complex 83"]  2.839849                
Enhanced MLR                       Station / Stop["MTA Subway Complex 84"]  1.830334                
Enhanced MLR                       Station / Stop["MTA Subway Complex 85"]  3.014649                
Enhanced MLR                       Station / Stop["MTA Subway Complex 86"]  2.571153                
Enhanced MLR                       Station / Stop["MTA Subway Complex 87"]  2.379981                
Enhanced MLR                       Station / Stop["MTA Subway Complex 88"]  2.382375                
Enhanced MLR                       Station / Stop["MTA Subway Complex 89"]  3.486031                
Enhanced MLR                        Station / Stop["MTA Subway Complex 9"]  3.542069                
Enhanced MLR                       Station / Stop["MTA Subway Complex 90"]  2.289818                
Enhanced MLR                       Station / Stop["MTA Subway Complex 91"]  2.565910                
Enhanced MLR                       Station / Stop["MTA Subway Complex 93"]  3.574491                
Enhanced MLR                       Station / Stop["MTA Subway Complex 94"]  2.652904                
Enhanced MLR                       Station / Stop["MTA Subway Complex 95"]  3.288061                
Enhanced MLR                       Station / Stop["MTA Subway Complex 96"]  2.647347                
Enhanced MLR                       Station / Stop["MTA Subway Complex 97"]  2.742899                
Enhanced MLR                       Station / Stop["MTA Subway Complex 98"]  3.747451                
Enhanced MLR                       Station / Stop["MTA Subway Complex 99"]  2.380951                
Enhanced MLR                                        Time of Day["Evening"]  2.771479                
Enhanced MLR                                         Time of Day["Midday"]  2.652070                
Enhanced MLR                                        Time of Day["Morning"]  3.076585                
Enhanced MLR                                          Time of Day["Night"]  6.524146 Moderate (5–10)
Enhanced MLR                                         Day of Week["Monday"]  2.051767                
Enhanced MLR                                       Day of Week["Saturday"]  1.876284                
Enhanced MLR                                         Day of Week["Sunday"]  1.952579                
Enhanced MLR                                       Day of Week["Thursday"]  1.998686                
Enhanced MLR                                        Day of Week["Tuesday"]  2.049181                
Enhanced MLR                                      Day of Week["Wednesday"]  1.993811                
Enhanced MLR                                        Month of Year["March"]  1.374150                
Enhanced MLR                                     Month of Year["November"]  1.334685                
Enhanced MLR                          Passenger Volume × Vehicle Frequency 16.196023     High (> 10)
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Evening"]  7.686681 Moderate (5–10)
Enhanced MLR  Passenger Volume × Vehicle Frequency × Time of Day["Midday"]  6.823817 Moderate (5–10)
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Morning"]  5.654174 Moderate (5–10)
Enhanced MLR   Passenger Volume × Vehicle Frequency × Time of Day["Night"]  4.523496                
Enhanced MLR                     Passenger Volume × Time of Day["Evening"]  6.083523 Moderate (5–10)
Enhanced MLR                      Passenger Volume × Time of Day["Midday"]  4.945720                
Enhanced MLR                     Passenger Volume × Time of Day["Morning"]  5.711514 Moderate (5–10)
Enhanced MLR                       Passenger Volume × Time of Day["Night"]  7.567233 Moderate (5–10)
Enhanced MLR                    Vehicle Frequency × Time of Day["Evening"]  6.917532 Moderate (5–10)
Enhanced MLR                     Vehicle Frequency × Time of Day["Midday"]  6.773800 Moderate (5–10)
Enhanced MLR                    Vehicle Frequency × Time of Day["Morning"]  7.304875 Moderate (5–10)
Enhanced MLR                      Vehicle Frequency × Time of Day["Night"]  9.252703 Moderate (5–10)
```

- OLS coefficients with classical standard errors, t statistics, two-sided p-values, and 95% confidence intervals (valid under the usual OLS assumptions of independent, constant-variance errors):

```text
       Model                                                          Term         Type  Added for Hierarchy  Coefficient  Std. Error  t Statistic      p-value  95% CI Lower  95% CI Upper
Baseline MLR                                                     Intercept    intercept                False     9.240920    0.561047    16.470844 6.512841e-60      8.141112     10.340728
Baseline MLR                                              Passenger Volume  main effect                False    -0.000664    0.000132    -5.011746 5.516276e-07     -0.000923     -0.000404
Baseline MLR                                             Vehicle Frequency  main effect                False    -0.185811    0.003779   -49.169867 0.000000e+00     -0.193219     -0.178404
Baseline MLR                       Station / Stop["MTA Subway Complex 10"]  main effect                False     3.122614    0.693238     4.504389 6.756356e-06      1.763675      4.481554
Baseline MLR                      Station / Stop["MTA Subway Complex 100"]  main effect                False    -0.260100    0.737094    -0.352872 7.241943e-01     -1.705009      1.184809
Baseline MLR                      Station / Stop["MTA Subway Complex 101"]  main effect                False     0.531102    0.660746     0.803791 4.215427e-01     -0.764144      1.826349
Baseline MLR                      Station / Stop["MTA Subway Complex 103"]  main effect                False    -1.030111    0.680264    -1.514281 1.299963e-01     -2.363618      0.303395
Baseline MLR                      Station / Stop["MTA Subway Complex 107"]  main effect                False    -0.865828    0.679845    -1.273566 2.028564e-01     -2.198513      0.466858
Baseline MLR                      Station / Stop["MTA Subway Complex 108"]  main effect                False    -0.714723    0.692708    -1.031781 3.022075e-01     -2.072622      0.643177
Baseline MLR                      Station / Stop["MTA Subway Complex 109"]  main effect                False    -1.797529    0.748029    -2.403022 1.628415e-02     -3.263873     -0.331185
Baseline MLR                      Station / Stop["MTA Subway Complex 110"]  main effect                False    -1.324692    0.706829    -1.874134 6.095051e-02     -2.710274      0.060889
Baseline MLR                      Station / Stop["MTA Subway Complex 111"]  main effect                False    -1.456366    0.725454    -2.007523 4.472948e-02     -2.878458     -0.034275
Baseline MLR                      Station / Stop["MTA Subway Complex 113"]  main effect                False    -1.540950    0.725166    -2.124962 3.362216e-02     -2.962476     -0.119423
Baseline MLR                      Station / Stop["MTA Subway Complex 114"]  main effect                False    -1.279345    0.670080    -1.909243 5.626857e-02     -2.592887      0.034197
Baseline MLR                      Station / Stop["MTA Subway Complex 118"]  main effect                False    -1.745884    0.657695    -2.654551 7.958024e-03     -3.035148     -0.456620
Baseline MLR                      Station / Stop["MTA Subway Complex 119"]  main effect                False    -0.942875    0.735796    -1.281436 2.000797e-01     -2.385239      0.499488
Baseline MLR                      Station / Stop["MTA Subway Complex 120"]  main effect                False    -1.590786    0.692358    -2.297636 2.160970e-02     -2.947999     -0.233572
Baseline MLR                      Station / Stop["MTA Subway Complex 122"]  main effect                False    -1.348254    0.686487    -1.963990 4.956779e-02     -2.693958     -0.002549
Baseline MLR                      Station / Stop["MTA Subway Complex 123"]  main effect                False    -1.445336    0.737048    -1.960979 4.991815e-02     -2.890155     -0.000517
Baseline MLR                      Station / Stop["MTA Subway Complex 124"]  main effect                False    -1.554795    0.657690    -2.364023 1.810283e-02     -2.844050     -0.265539
Baseline MLR                      Station / Stop["MTA Subway Complex 125"]  main effect                False    -1.469094    0.686131    -2.141128 3.229560e-02     -2.814102     -0.124087
Baseline MLR                      Station / Stop["MTA Subway Complex 126"]  main effect                False    -0.661345    0.820523    -0.806003 4.202663e-01     -2.269798      0.947109
Baseline MLR                      Station / Stop["MTA Subway Complex 127"]  main effect                False    -1.315646    0.706929    -1.861072 6.277281e-02     -2.701424      0.070132
Baseline MLR                      Station / Stop["MTA Subway Complex 129"]  main effect                False    -1.633218    0.666609    -2.450040 1.430653e-02     -2.939956     -0.326480
Baseline MLR                       Station / Stop["MTA Subway Complex 13"]  main effect                False     0.749973    0.736159     1.018765 3.083472e-01     -0.693103      2.193050
Baseline MLR                      Station / Stop["MTA Subway Complex 130"]  main effect                False    -0.205729    0.726590    -0.283144 7.770746e-01     -1.630048      1.218589
Baseline MLR                      Station / Stop["MTA Subway Complex 131"]  main effect                False    -1.398313    0.701782    -1.992519 4.635004e-02     -2.774000     -0.022626
Baseline MLR                      Station / Stop["MTA Subway Complex 133"]  main effect                False    -0.965203    0.780315    -1.236940 2.161479e-01     -2.494838      0.564432
Baseline MLR                      Station / Stop["MTA Subway Complex 134"]  main effect                False    -0.703165    0.693589    -1.013807 3.107072e-01     -2.062792      0.656461
Baseline MLR                      Station / Stop["MTA Subway Complex 135"]  main effect                False    -1.210146    0.764779    -1.582347 1.136123e-01     -2.709325      0.289034
Baseline MLR                      Station / Stop["MTA Subway Complex 136"]  main effect                False    -0.611900    0.779432    -0.785059 4.324436e-01     -2.139802      0.916003
Baseline MLR                      Station / Stop["MTA Subway Complex 137"]  main effect                False    -1.341154    0.716695    -1.871304 6.134156e-02     -2.746076      0.063767
Baseline MLR                      Station / Stop["MTA Subway Complex 138"]  main effect                False    -0.772602    0.685861    -1.126470 2.600024e-01     -2.117079      0.571876
Baseline MLR                       Station / Stop["MTA Subway Complex 14"]  main effect                False     1.140065    0.685471     1.663186 9.631671e-02     -0.203648      2.483778
Baseline MLR                      Station / Stop["MTA Subway Complex 141"]  main effect                False     0.022503    0.821424     0.027395 9.781454e-01     -1.587716      1.632722
Baseline MLR                      Station / Stop["MTA Subway Complex 143"]  main effect                False    -1.198439    0.698757    -1.715100 8.636789e-02     -2.568197      0.171320
Baseline MLR                      Station / Stop["MTA Subway Complex 144"]  main effect                False    -1.244581    0.692299    -1.797749 7.225661e-02     -2.601680      0.112518
Baseline MLR                      Station / Stop["MTA Subway Complex 145"]  main effect                False    -1.088821    0.707231    -1.539556 1.237105e-01     -2.475190      0.297548
Baseline MLR                      Station / Stop["MTA Subway Complex 146"]  main effect                False    -0.855710    0.685313    -1.248641 2.118350e-01     -2.199113      0.487694
Baseline MLR                      Station / Stop["MTA Subway Complex 147"]  main effect                False    -1.067077    0.691879    -1.542290 1.230450e-01     -2.423351      0.289197
Baseline MLR                      Station / Stop["MTA Subway Complex 149"]  main effect                False    -0.408376    0.736045    -0.554825 5.790306e-01     -1.851229      1.034476
Baseline MLR                      Station / Stop["MTA Subway Complex 150"]  main effect                False    -1.591422    0.675090    -2.357347 1.843139e-02     -2.914786     -0.268057
Baseline MLR                      Station / Stop["MTA Subway Complex 151"]  main effect                False     3.624640    0.781530     4.637875 3.579249e-06      2.092623      5.156656
Baseline MLR                      Station / Stop["MTA Subway Complex 152"]  main effect                False     0.197693    0.707345     0.279486 7.798795e-01     -1.188900      1.584286
Baseline MLR                      Station / Stop["MTA Subway Complex 153"]  main effect                False     4.444758    0.659149     6.743173 1.663750e-11      3.152642      5.736874
Baseline MLR                      Station / Stop["MTA Subway Complex 154"]  main effect                False     0.128555    0.685899     0.187425 8.513324e-01     -1.215997      1.473106
Baseline MLR                      Station / Stop["MTA Subway Complex 155"]  main effect                False     0.174344    0.725080     0.240448 8.099893e-01     -1.247014      1.595702
Baseline MLR                      Station / Stop["MTA Subway Complex 156"]  main effect                False     0.351460    0.666076     0.527657 5.977527e-01     -0.954235      1.657155
Baseline MLR                      Station / Stop["MTA Subway Complex 157"]  main effect                False     0.601248    0.674398     0.891533 3.726717e-01     -0.720759      1.923254
Baseline MLR                      Station / Stop["MTA Subway Complex 158"]  main effect                False     1.248981    0.685498     1.822007 6.849348e-02     -0.094785      2.592747
Baseline MLR                      Station / Stop["MTA Subway Complex 159"]  main effect                False     1.053544    0.679414     1.550668 1.210232e-01     -0.278295      2.385384
Baseline MLR                       Station / Stop["MTA Subway Complex 16"]  main effect                False     1.871703    0.660512     2.833715 4.613221e-03      0.576916      3.166490
Baseline MLR                      Station / Stop["MTA Subway Complex 160"]  main effect                False     1.079872    0.692382     1.559648 1.188849e-01     -0.277388      2.437132
Baseline MLR                      Station / Stop["MTA Subway Complex 162"]  main effect                False     2.153825    0.724688     2.972074 2.967269e-03      0.733236      3.574414
Baseline MLR                      Station / Stop["MTA Subway Complex 164"]  main effect                False     3.497765    0.701653     4.985037 6.332703e-07      2.122331      4.873199
Baseline MLR                      Station / Stop["MTA Subway Complex 165"]  main effect                False     1.317606    0.691996     1.904067 5.693940e-02     -0.038898      2.674110
Baseline MLR                      Station / Stop["MTA Subway Complex 167"]  main effect                False     5.257121    0.690514     7.613340 2.994446e-14      3.903521      6.610721
Baseline MLR                      Station / Stop["MTA Subway Complex 168"]  main effect                False     1.481798    0.706778     2.096553 3.606627e-02      0.096317      2.867279
Baseline MLR                      Station / Stop["MTA Subway Complex 169"]  main effect                False     3.411328    0.682436     4.998753 5.899875e-07      2.073564      4.749092
Baseline MLR                       Station / Stop["MTA Subway Complex 17"]  main effect                False     2.369504    0.715172     3.313196 9.266951e-04      0.967569      3.771439
Baseline MLR                      Station / Stop["MTA Subway Complex 173"]  main effect                False     2.191222    0.735849     2.977815 2.912316e-03      0.748754      3.633691
Baseline MLR                      Station / Stop["MTA Subway Complex 175"]  main effect                False     3.114910    0.672411     4.632448 3.674116e-06      1.796798      4.433023
Baseline MLR                      Station / Stop["MTA Subway Complex 176"]  main effect                False    -1.186097    0.692833    -1.711952 8.694659e-02     -2.544243      0.172049
Baseline MLR                      Station / Stop["MTA Subway Complex 177"]  main effect                False    -0.787246    0.665429    -1.183065 2.368205e-01     -2.091671      0.517180
Baseline MLR                      Station / Stop["MTA Subway Complex 179"]  main effect                False     1.603340    0.660859     2.426144 1.528343e-02      0.307872      2.898808
Baseline MLR                      Station / Stop["MTA Subway Complex 180"]  main effect                False    -0.814817    0.735999    -1.107089 2.682908e-01     -2.257580      0.627947
Baseline MLR                      Station / Stop["MTA Subway Complex 181"]  main effect                False     1.169651    0.692116     1.689964 9.107599e-02     -0.187088      2.526391
Baseline MLR                      Station / Stop["MTA Subway Complex 182"]  main effect                False    -0.932949    0.706757    -1.320042 1.868611e-01     -2.318390      0.452492
Baseline MLR                      Station / Stop["MTA Subway Complex 183"]  main effect                False    -0.821989    0.692376    -1.187201 2.351857e-01     -2.179237      0.535260
Baseline MLR                      Station / Stop["MTA Subway Complex 185"]  main effect                False    -1.222002    0.736620    -1.658933 9.717081e-02     -2.665982      0.221977
Baseline MLR                      Station / Stop["MTA Subway Complex 186"]  main effect                False    -0.555146    0.686878    -0.808216 4.189917e-01     -1.901618      0.791326
Baseline MLR                      Station / Stop["MTA Subway Complex 187"]  main effect                False    -0.940233    0.670427    -1.402439 1.608252e-01     -2.254455      0.373990
Baseline MLR                      Station / Stop["MTA Subway Complex 188"]  main effect                False     0.555270    0.717519     0.773875 4.390288e-01     -0.851266      1.961807
Baseline MLR                      Station / Stop["MTA Subway Complex 189"]  main effect                False    -0.806485    0.660838    -1.220397 2.223526e-01     -2.101911      0.488942
Baseline MLR                      Station / Stop["MTA Subway Complex 190"]  main effect                False    -1.007136    0.706960    -1.424602 1.543136e-01     -2.392974      0.378701
Baseline MLR                      Station / Stop["MTA Subway Complex 191"]  main effect                False    -1.562611    0.686687    -2.275577 2.289916e-02     -2.908709     -0.216512
Baseline MLR                      Station / Stop["MTA Subway Complex 192"]  main effect                False    -1.644338    0.699182    -2.351802 1.870823e-02     -3.014930     -0.273747
Baseline MLR                      Station / Stop["MTA Subway Complex 193"]  main effect                False     1.295533    0.707038     1.832337 6.694051e-02     -0.090459      2.681524
Baseline MLR                      Station / Stop["MTA Subway Complex 194"]  main effect                False     1.358223    0.692839     1.960373 4.998885e-02      0.000066      2.716379
Baseline MLR                      Station / Stop["MTA Subway Complex 195"]  main effect                False     1.274306    0.699535     1.821646 6.854816e-02     -0.096978      2.645589
Baseline MLR                      Station / Stop["MTA Subway Complex 196"]  main effect                False     1.235330    0.737093     1.675950 9.378941e-02     -0.209576      2.680237
Baseline MLR                      Station / Stop["MTA Subway Complex 197"]  main effect                False     1.592740    0.666155     2.390946 1.682933e-02      0.286892      2.898588
Baseline MLR                      Station / Stop["MTA Subway Complex 198"]  main effect                False     1.865962    0.680272     2.742965 6.103054e-03      0.532440      3.199485
Baseline MLR                      Station / Stop["MTA Subway Complex 199"]  main effect                False     2.914553    0.717378     4.062786 4.898085e-05      1.508293      4.320813
Baseline MLR                        Station / Stop["MTA Subway Complex 2"]  main effect                False     0.170891    0.761669     0.224364 8.224804e-01     -1.322192      1.663974
Baseline MLR                       Station / Stop["MTA Subway Complex 20"]  main effect                False     0.875495    0.707734     1.237039 2.161108e-01     -0.511861      2.262852
Baseline MLR                      Station / Stop["MTA Subway Complex 200"]  main effect                False     1.299396    0.708274     1.834595 6.660504e-02     -0.089018      2.687810
Baseline MLR                      Station / Stop["MTA Subway Complex 201"]  main effect                False     1.400960    0.779709     1.796774 7.241139e-02     -0.127485      2.929406
Baseline MLR                      Station / Stop["MTA Subway Complex 202"]  main effect                False     1.249481    0.927583     1.347028 1.780115e-01     -0.568840      3.067801
Baseline MLR                      Station / Stop["MTA Subway Complex 203"]  main effect                False     2.114832    0.763643     2.769397 5.629711e-03      0.617878      3.611785
Baseline MLR                      Station / Stop["MTA Subway Complex 204"]  main effect                False     1.635174    0.699797     2.336641 1.948383e-02      0.263378      3.006970
Baseline MLR                      Station / Stop["MTA Subway Complex 205"]  main effect                False     2.065968    0.726286     2.844565 4.459158e-03      0.642245      3.489690
Baseline MLR                      Station / Stop["MTA Subway Complex 206"]  main effect                False     1.158767    0.779234     1.487058 1.370411e-01     -0.368749      2.686282
Baseline MLR                      Station / Stop["MTA Subway Complex 207"]  main effect                False     1.554637    0.779386     1.994694 4.611211e-02      0.026823      3.082450
Baseline MLR                      Station / Stop["MTA Subway Complex 208"]  main effect                False     1.319805    0.749263     1.761471 7.819908e-02     -0.148958      2.788569
Baseline MLR                      Station / Stop["MTA Subway Complex 209"]  main effect                False     1.088469    0.716345     1.519476 1.286846e-01     -0.315766      2.492704
Baseline MLR                      Station / Stop["MTA Subway Complex 210"]  main effect                False     1.668062    0.674126     2.474407 1.336754e-02      0.346588      2.989537
Baseline MLR                      Station / Stop["MTA Subway Complex 211"]  main effect                False     1.167843    0.749000     1.559204 1.189900e-01     -0.300404      2.636090
Baseline MLR                      Station / Stop["MTA Subway Complex 212"]  main effect                False    -0.009349    0.675199    -0.013846 9.889529e-01     -1.332927      1.314229
Baseline MLR                      Station / Stop["MTA Subway Complex 213"]  main effect                False     0.926514    0.674665     1.373294 1.697016e-01     -0.396017      2.249046
Baseline MLR                      Station / Stop["MTA Subway Complex 214"]  main effect                False     0.225646    0.686439     0.328720 7.423762e-01     -1.119965      1.571257
Baseline MLR                      Station / Stop["MTA Subway Complex 215"]  main effect                False     0.886947    0.632084     1.403210 1.605953e-01     -0.352114      2.126008
Baseline MLR                      Station / Stop["MTA Subway Complex 216"]  main effect                False     0.484033    0.681221     0.710537 4.773932e-01     -0.851350      1.819415
Baseline MLR                      Station / Stop["MTA Subway Complex 217"]  main effect                False     0.178684    0.725707     0.246221 8.055177e-01     -1.243903      1.601272
Baseline MLR                      Station / Stop["MTA Subway Complex 218"]  main effect                False     0.295747    0.669864     0.441503 6.588613e-01     -1.017372      1.608866
Baseline MLR                       Station / Stop["MTA Subway Complex 22"]  main effect                False     0.868151    0.670920     1.293970 1.957153e-01     -0.447039      2.183340
Baseline MLR                      Station / Stop["MTA Subway Complex 220"]  main effect                False     0.086522    0.662500     0.130599 8.960956e-01     -1.212163      1.385207
Baseline MLR                      Station / Stop["MTA Subway Complex 221"]  main effect                False    -0.874412    0.664903    -1.315096 1.885174e-01     -2.177806      0.428983
Baseline MLR                      Station / Stop["MTA Subway Complex 222"]  main effect                False    -0.611847    0.691653    -0.884615 3.763923e-01     -1.967680      0.743986
Baseline MLR                      Station / Stop["MTA Subway Complex 223"]  main effect                False     2.428055    0.662246     3.666396 2.476796e-04      1.129870      3.726241
Baseline MLR                      Station / Stop["MTA Subway Complex 224"]  main effect                False    -0.247608    0.664546    -0.372596 7.094593e-01     -1.550303      1.055088
Baseline MLR                      Station / Stop["MTA Subway Complex 225"]  main effect                False     4.028454    0.688124     5.854254 4.991851e-09      2.679539      5.377369
Baseline MLR                      Station / Stop["MTA Subway Complex 228"]  main effect                False     1.691755    0.664607     2.545498 1.093188e-02      0.388941      2.994568
Baseline MLR                      Station / Stop["MTA Subway Complex 231"]  main effect                False     0.156530    0.660435     0.237010 8.126554e-01     -1.138106      1.451165
Baseline MLR                      Station / Stop["MTA Subway Complex 232"]  main effect                False    -0.647477    0.669789    -0.966688 3.337307e-01     -1.960449      0.665495
Baseline MLR                      Station / Stop["MTA Subway Complex 234"]  main effect                False    -0.663937    0.747577    -0.888118 3.745056e-01     -2.129396      0.801523
Baseline MLR                      Station / Stop["MTA Subway Complex 235"]  main effect                False     0.155782    0.674255     0.231044 8.172871e-01     -1.165946      1.477510
Baseline MLR                      Station / Stop["MTA Subway Complex 236"]  main effect                False     1.300130    0.692729     1.876823 6.058083e-02     -0.057812      2.658072
Baseline MLR                      Station / Stop["MTA Subway Complex 237"]  main effect                False     1.755938    0.715795     2.453130 1.418432e-02      0.352781      3.159096
Baseline MLR                      Station / Stop["MTA Subway Complex 238"]  main effect                False     0.926283    0.702042     1.319413 1.870711e-01     -0.449914      2.302479
Baseline MLR                      Station / Stop["MTA Subway Complex 240"]  main effect                False     1.287238    0.670643     1.919409 5.497024e-02     -0.027409      2.601885
Baseline MLR                      Station / Stop["MTA Subway Complex 241"]  main effect                False     1.542788    0.643085     2.399043 1.646202e-02      0.282163      2.803412
Baseline MLR                      Station / Stop["MTA Subway Complex 242"]  main effect                False     0.954349    0.643218     1.483711 1.379272e-01     -0.306536      2.215234
Baseline MLR                      Station / Stop["MTA Subway Complex 243"]  main effect                False     1.639599    0.708375     2.314593 2.066184e-02      0.250988      3.028210
Baseline MLR                      Station / Stop["MTA Subway Complex 244"]  main effect                False    -0.374691    0.680253    -0.550811 5.817793e-01     -1.708175      0.958793
Baseline MLR                      Station / Stop["MTA Subway Complex 245"]  main effect                False    -1.236325    0.681195    -1.814935 6.957349e-02     -2.571656      0.099007
Baseline MLR                      Station / Stop["MTA Subway Complex 246"]  main effect                False    -0.781766    0.737242    -1.060393 2.889996e-01     -2.226965      0.663432
Baseline MLR                      Station / Stop["MTA Subway Complex 247"]  main effect                False    -0.728977    0.736965    -0.989161 3.226161e-01     -2.173633      0.715679
Baseline MLR                      Station / Stop["MTA Subway Complex 248"]  main effect                False    -1.041067    0.693126    -1.501989 1.331418e-01     -2.399787      0.317652
Baseline MLR                      Station / Stop["MTA Subway Complex 249"]  main effect                False    -0.659565    0.692961    -0.951807 3.412253e-01     -2.017961      0.698831
Baseline MLR                      Station / Stop["MTA Subway Complex 250"]  main effect                False    -0.634990    0.693051    -0.916224 3.595785e-01     -1.993562      0.723582
Baseline MLR                      Station / Stop["MTA Subway Complex 251"]  main effect                False    -0.720981    0.675829    -1.066810 2.860916e-01     -2.045794      0.603831
Baseline MLR                      Station / Stop["MTA Subway Complex 252"]  main effect                False    -0.575248    0.650646    -0.884118 3.766605e-01     -1.850695      0.700199
Baseline MLR                      Station / Stop["MTA Subway Complex 253"]  main effect                False    -0.450886    0.654616    -0.688779 4.909837e-01     -1.734116      0.832344
Baseline MLR                      Station / Stop["MTA Subway Complex 254"]  main effect                False    -0.072239    0.698569    -0.103410 9.176406e-01     -1.441628      1.297150
Baseline MLR                      Station / Stop["MTA Subway Complex 255"]  main effect                False    -0.794645    0.762612    -1.042005 2.974428e-01     -2.289577      0.700286
Baseline MLR                      Station / Stop["MTA Subway Complex 256"]  main effect                False    -1.083979    0.665317    -1.629266 1.032983e-01     -2.388186      0.220228
Baseline MLR                      Station / Stop["MTA Subway Complex 257"]  main effect                False    -1.052115    0.650911    -1.616374 1.060552e-01     -2.328081      0.223851
Baseline MLR                      Station / Stop["MTA Subway Complex 258"]  main effect                False     0.580360    0.717585     0.808768 4.186742e-01     -0.826307      1.987026
Baseline MLR                      Station / Stop["MTA Subway Complex 259"]  main effect                False     1.709362    0.693228     2.465802 1.369271e-02      0.350444      3.068281
Baseline MLR                       Station / Stop["MTA Subway Complex 26"]  main effect                False     4.793918    0.763150     6.281754 3.533056e-10      3.297933      6.289903
Baseline MLR                      Station / Stop["MTA Subway Complex 260"]  main effect                False     0.170547    0.727093     0.234561 8.145561e-01     -1.254757      1.595851
Baseline MLR                      Station / Stop["MTA Subway Complex 261"]  main effect                False     3.280050    0.717098     4.574060 4.859819e-06      1.874338      4.685761
Baseline MLR                      Station / Stop["MTA Subway Complex 262"]  main effect                False     1.355556    0.658391     2.058892 3.953876e-02      0.064927      2.646185
Baseline MLR                      Station / Stop["MTA Subway Complex 263"]  main effect                False     1.660538    0.653494     2.541014 1.107297e-02      0.379508      2.941569
Baseline MLR                      Station / Stop["MTA Subway Complex 264"]  main effect                False     1.753816    0.698629     2.510369 1.208120e-02      0.384310      3.123322
Baseline MLR                      Station / Stop["MTA Subway Complex 265"]  main effect                False     1.731475    0.679390     2.548573 1.083605e-02      0.399682      3.063267
Baseline MLR                      Station / Stop["MTA Subway Complex 266"]  main effect                False     1.296900    0.680185     1.906687 5.659902e-02     -0.036452      2.630251
Baseline MLR                      Station / Stop["MTA Subway Complex 268"]  main effect                False     0.944016    0.726657     1.299121 1.939421e-01     -0.480435      2.368466
Baseline MLR                      Station / Stop["MTA Subway Complex 269"]  main effect                False     0.807828    0.736403     1.096993 2.726796e-01     -0.635726      2.251382
Baseline MLR                      Station / Stop["MTA Subway Complex 270"]  main effect                False     1.438002    0.692722     2.075871 3.793959e-02      0.080074      2.795929
Baseline MLR                      Station / Stop["MTA Subway Complex 271"]  main effect                False     1.608151    0.725188     2.217564 2.661416e-02      0.186581      3.029721
Baseline MLR                      Station / Stop["MTA Subway Complex 272"]  main effect                False     0.953108    0.676186     1.409536 1.587180e-01     -0.372404      2.278620
Baseline MLR                      Station / Stop["MTA Subway Complex 273"]  main effect                False     2.961859    0.701314     4.223302 2.435720e-05      1.587090      4.336629
Baseline MLR                      Station / Stop["MTA Subway Complex 276"]  main effect                False     1.559074    0.686008     2.272676 2.307367e-02      0.214307      2.903840
Baseline MLR                      Station / Stop["MTA Subway Complex 277"]  main effect                False     2.895679    0.727171     3.982114 6.894506e-05      1.470221      4.321137
Baseline MLR                      Station / Stop["MTA Subway Complex 278"]  main effect                False     1.886806    0.674512     2.797290 5.166355e-03      0.564575      3.209037
Baseline MLR                      Station / Stop["MTA Subway Complex 279"]  main effect                False     1.223533    0.675469     1.811382 7.012142e-02     -0.100575      2.547640
Baseline MLR                       Station / Stop["MTA Subway Complex 28"]  main effect                False     0.926825    0.691830     1.339672 1.803922e-01     -0.429353      2.283003
Baseline MLR                      Station / Stop["MTA Subway Complex 280"]  main effect                False    -0.967531    0.707013    -1.368478 1.712031e-01     -2.353472      0.418410
Baseline MLR                      Station / Stop["MTA Subway Complex 282"]  main effect                False    -0.738201    0.675260    -1.093210 2.743363e-01     -2.061898      0.585496
Baseline MLR                      Station / Stop["MTA Subway Complex 283"]  main effect                False    -0.609938    0.685538    -0.889721 3.736438e-01     -1.953784      0.733908
Baseline MLR                      Station / Stop["MTA Subway Complex 284"]  main effect                False    -1.298237    0.637763    -2.035612 4.182407e-02     -2.548429     -0.048046
Baseline MLR                      Station / Stop["MTA Subway Complex 286"]  main effect                False    -1.071269    0.699087    -1.532383 1.254698e-01     -2.441674      0.299136
Baseline MLR                      Station / Stop["MTA Subway Complex 287"]  main effect                False    -1.615743    0.707545    -2.283591 2.242319e-02     -3.002727     -0.228759
Baseline MLR                      Station / Stop["MTA Subway Complex 288"]  main effect                False    -1.171564    0.674965    -1.735740 8.265049e-02     -2.494682      0.151555
Baseline MLR                      Station / Stop["MTA Subway Complex 289"]  main effect                False    -1.598092    0.679551    -2.351690 1.871386e-02     -2.930200     -0.265984
Baseline MLR                      Station / Stop["MTA Subway Complex 290"]  main effect                False    -0.310944    0.680187    -0.457145 6.475802e-01     -1.644299      1.022412
Baseline MLR                      Station / Stop["MTA Subway Complex 291"]  main effect                False    -0.545795    0.661228    -0.825426 4.091556e-01     -1.841987      0.750396
Baseline MLR                      Station / Stop["MTA Subway Complex 292"]  main effect                False    -0.218740    0.679899    -0.321725 7.476702e-01     -1.551530      1.114050
Baseline MLR                      Station / Stop["MTA Subway Complex 293"]  main effect                False    -0.447276    0.748323    -0.597705 5.500549e-01     -1.914196      1.019644
Baseline MLR                      Station / Stop["MTA Subway Complex 294"]  main effect                False    -1.292067    0.726251    -1.779092 7.526482e-02     -2.715721      0.131586
Baseline MLR                      Station / Stop["MTA Subway Complex 295"]  main effect                False    -2.022495    0.661147    -3.059070 2.228026e-03     -3.318526     -0.726463
Baseline MLR                      Station / Stop["MTA Subway Complex 296"]  main effect                False    -1.542295    0.670576    -2.299956 2.147784e-02     -2.856811     -0.227780
Baseline MLR                      Station / Stop["MTA Subway Complex 297"]  main effect                False    -1.895881    0.749897    -2.528189 1.148545e-02     -3.365888     -0.425875
Baseline MLR                      Station / Stop["MTA Subway Complex 298"]  main effect                False    -2.341780    0.798582    -2.932421 3.373395e-03     -3.907223     -0.776336
Baseline MLR                      Station / Stop["MTA Subway Complex 299"]  main effect                False    -1.510374    0.699796    -2.158307 3.093535e-02     -2.882169     -0.138580
Baseline MLR                        Station / Stop["MTA Subway Complex 3"]  main effect                False     0.718033    0.797313     0.900565 3.678481e-01     -0.844922      2.280987
Baseline MLR                       Station / Stop["MTA Subway Complex 30"]  main effect                False    -0.039920    0.669895    -0.059591 9.524831e-01     -1.353100      1.273261
Baseline MLR                      Station / Stop["MTA Subway Complex 300"]  main effect                False    -1.933926    0.699544    -2.764554 5.713880e-03     -3.305225     -0.562626
Baseline MLR                      Station / Stop["MTA Subway Complex 301"]  main effect                False    -1.954034    0.715443    -2.731224 6.324594e-03     -3.356500     -0.551568
Baseline MLR                      Station / Stop["MTA Subway Complex 303"]  main effect                False    -1.664904    0.680173    -2.447766 1.439709e-02     -2.998231     -0.331576
Baseline MLR                      Station / Stop["MTA Subway Complex 304"]  main effect                False    -1.195506    0.762379    -1.568125 1.168937e-01     -2.689982      0.298969
Baseline MLR                      Station / Stop["MTA Subway Complex 305"]  main effect                False    -0.858897    0.669249    -1.283374 1.994003e-01     -2.170811      0.453017
Baseline MLR                      Station / Stop["MTA Subway Complex 306"]  main effect                False    -1.517875    0.748683    -2.027394 4.265712e-02     -2.985502     -0.050249
Baseline MLR                      Station / Stop["MTA Subway Complex 307"]  main effect                False    -0.626864    0.724564    -0.865160 3.869784e-01     -2.047211      0.793483
Baseline MLR                      Station / Stop["MTA Subway Complex 308"]  main effect                False    -1.034099    0.698285    -1.480911 1.386718e-01     -2.402932      0.334735
Baseline MLR                      Station / Stop["MTA Subway Complex 309"]  main effect                False    -1.088812    0.685272    -1.588875 1.121304e-01     -2.432136      0.254512
Baseline MLR                       Station / Stop["MTA Subway Complex 31"]  main effect                False     1.100407    0.693869     1.585901 1.128037e-01     -0.259769      2.460583
Baseline MLR                      Station / Stop["MTA Subway Complex 310"]  main effect                False     3.839065    0.678799     5.655672 1.608984e-08      2.508430      5.169700
Baseline MLR                      Station / Stop["MTA Subway Complex 311"]  main effect                False    -0.522312    0.674034    -0.774905 4.384199e-01     -1.843606      0.798981
Baseline MLR                      Station / Stop["MTA Subway Complex 312"]  main effect                False    -0.382211    0.685223    -0.557791 5.770037e-01     -1.725439      0.961016
Baseline MLR                      Station / Stop["MTA Subway Complex 313"]  main effect                False     3.824936    0.677180     5.648327 1.678941e-08      2.497475      5.152398
Baseline MLR                      Station / Stop["MTA Subway Complex 314"]  main effect                False    -0.677491    0.679841    -0.996543 3.190182e-01     -2.010168      0.655186
Baseline MLR                      Station / Stop["MTA Subway Complex 316"]  main effect                False    -0.567528    0.706490    -0.803307 4.218224e-01     -1.952445      0.817388
Baseline MLR                      Station / Stop["MTA Subway Complex 318"]  main effect                False     4.332201    0.677674     6.392752 1.726007e-10      3.003772      5.660631
Baseline MLR                      Station / Stop["MTA Subway Complex 319"]  main effect                False    -1.270966    0.715021    -1.777523 7.552248e-02     -2.672605      0.130674
Baseline MLR                       Station / Stop["MTA Subway Complex 32"]  main effect                False     3.350570    0.701479     4.776435 1.817896e-06      1.975476      4.725664
Baseline MLR                      Station / Stop["MTA Subway Complex 320"]  main effect                False    -0.374215    0.679997    -0.550319 5.821168e-01     -1.707198      0.958768
Baseline MLR                      Station / Stop["MTA Subway Complex 321"]  main effect                False    -1.196939    0.725316    -1.650230 9.893738e-02     -2.618761      0.224883
Baseline MLR                      Station / Stop["MTA Subway Complex 323"]  main effect                False     0.225791    0.685889     0.329195 7.420177e-01     -1.118743      1.570325
Baseline MLR                      Station / Stop["MTA Subway Complex 324"]  main effect                False    -0.565531    0.669530    -0.844668 3.983227e-01     -1.877996      0.746934
Baseline MLR                      Station / Stop["MTA Subway Complex 325"]  main effect                False    -2.230551    0.692925    -3.219038 1.291645e-03     -3.588877     -0.872226
Baseline MLR                      Station / Stop["MTA Subway Complex 326"]  main effect                False    -1.160837    0.707662    -1.640382 1.009674e-01     -2.548052      0.226378
Baseline MLR                      Station / Stop["MTA Subway Complex 327"]  main effect                False     3.438620    0.721242     4.767636 1.898854e-06      2.024785      4.852455
Baseline MLR                      Station / Stop["MTA Subway Complex 328"]  main effect                False    -1.545364    0.669236    -2.309146 2.096230e-02     -2.857252     -0.233475
Baseline MLR                      Station / Stop["MTA Subway Complex 329"]  main effect                False    -1.422237    0.725365    -1.960718 4.994858e-02     -2.844155     -0.000319
Baseline MLR                       Station / Stop["MTA Subway Complex 33"]  main effect                False    -0.268267    0.679403    -0.394856 6.929600e-01     -1.600086      1.063552
Baseline MLR                      Station / Stop["MTA Subway Complex 333"]  main effect                False     1.054245    0.680044     1.550260 1.211210e-01     -0.278830      2.387320
Baseline MLR                      Station / Stop["MTA Subway Complex 334"]  main effect                False     0.671851    0.726390     0.924917 3.550386e-01     -0.752076      2.095778
Baseline MLR                      Station / Stop["MTA Subway Complex 336"]  main effect                False     0.569376    0.700480     0.812838 4.163366e-01     -0.803758      1.942511
Baseline MLR                      Station / Stop["MTA Subway Complex 337"]  main effect                False     3.163146    0.696918     4.538766 5.745924e-06      1.796994      4.529298
Baseline MLR                      Station / Stop["MTA Subway Complex 339"]  main effect                False     1.116665    0.677204     1.648935 9.920247e-02     -0.210842      2.444172
Baseline MLR                       Station / Stop["MTA Subway Complex 34"]  main effect                False    -0.462180    0.699183    -0.661029 5.086140e-01     -1.832772      0.908412
Baseline MLR                      Station / Stop["MTA Subway Complex 340"]  main effect                False     1.479094    0.687744     2.150646 3.153571e-02      0.130925      2.827263
Baseline MLR                      Station / Stop["MTA Subway Complex 341"]  main effect                False     1.903821    0.701788     2.712814 6.686562e-03      0.528121      3.279520
Baseline MLR                      Station / Stop["MTA Subway Complex 343"]  main effect                False    -1.018450    0.686222    -1.484140 1.378134e-01     -2.363636      0.326736
Baseline MLR                      Station / Stop["MTA Subway Complex 344"]  main effect                False    -1.185838    0.715317    -1.657780 9.740331e-02     -2.588057      0.216382
Baseline MLR                      Station / Stop["MTA Subway Complex 345"]  main effect                False     1.591488    0.660895     2.408081 1.606042e-02      0.295951      2.887026
Baseline MLR                      Station / Stop["MTA Subway Complex 346"]  main effect                False    -0.890327    0.660647    -1.347660 1.778082e-01     -2.185379      0.404724
Baseline MLR                      Station / Stop["MTA Subway Complex 347"]  main effect                False    -0.486154    0.680704    -0.714193 4.751296e-01     -1.820523      0.848214
Baseline MLR                      Station / Stop["MTA Subway Complex 348"]  main effect                False    -0.128562    0.707268    -0.181773 8.557655e-01     -1.515003      1.257879
Baseline MLR                      Station / Stop["MTA Subway Complex 349"]  main effect                False    -0.570588    0.680877    -0.838019 4.020467e-01     -1.905295      0.764120
Baseline MLR                       Station / Stop["MTA Subway Complex 35"]  main effect                False     1.215178    0.706789     1.719294 8.560172e-02     -0.170324      2.600680
Baseline MLR                      Station / Stop["MTA Subway Complex 350"]  main effect                False    -0.594820    0.675555    -0.880491 3.786214e-01     -1.919096      0.729456
Baseline MLR                      Station / Stop["MTA Subway Complex 351"]  main effect                False    -0.573549    0.686518    -0.835446 4.034930e-01     -1.919316      0.772218
Baseline MLR                      Station / Stop["MTA Subway Complex 352"]  main effect                False    -0.132467    0.716322    -0.184926 8.532917e-01     -1.536657      1.271723
Baseline MLR                      Station / Stop["MTA Subway Complex 353"]  main effect                False     0.298151    0.726356     0.410476 6.814687e-01     -1.125708      1.722010
Baseline MLR                      Station / Stop["MTA Subway Complex 354"]  main effect                False     1.187642    0.700438     1.695569 9.000865e-02     -0.185412      2.560696
Baseline MLR                      Station / Stop["MTA Subway Complex 355"]  main effect                False     0.523492    0.716165     0.730966 4.648229e-01     -0.880391      1.927375
Baseline MLR                      Station / Stop["MTA Subway Complex 356"]  main effect                False     0.447260    0.665424     0.672143 5.015134e-01     -0.857156      1.751675
Baseline MLR                      Station / Stop["MTA Subway Complex 357"]  main effect                False    -0.039464    0.676013    -0.058377 9.534496e-01     -1.364638      1.285710
Baseline MLR                      Station / Stop["MTA Subway Complex 358"]  main effect                False     0.529094    0.700041     0.755804 4.497904e-01     -0.843181      1.901369
Baseline MLR                      Station / Stop["MTA Subway Complex 359"]  main effect                False     0.899663    0.747547     1.203487 2.288256e-01     -0.565737      2.365063
Baseline MLR                       Station / Stop["MTA Subway Complex 36"]  main effect                False    -0.732015    0.656855    -1.114423 2.651331e-01     -2.019633      0.555604
Baseline MLR                      Station / Stop["MTA Subway Complex 360"]  main effect                False    -1.031405    0.716059    -1.440392 1.497980e-01     -2.435080      0.372269
Baseline MLR                      Station / Stop["MTA Subway Complex 361"]  main effect                False    -1.519952    0.708222    -2.146153 3.189254e-02     -2.908263     -0.131641
Baseline MLR                      Station / Stop["MTA Subway Complex 362"]  main effect                False    -1.125631    0.700649    -1.606556 1.081935e-01     -2.499097      0.247834
Baseline MLR                      Station / Stop["MTA Subway Complex 363"]  main effect                False    -1.660792    0.699547    -2.374095 1.761686e-02     -3.032099     -0.289485
Baseline MLR                      Station / Stop["MTA Subway Complex 364"]  main effect                False    -1.338166    0.693119    -1.930644 5.356442e-02     -2.696871      0.020540
Baseline MLR                      Station / Stop["MTA Subway Complex 365"]  main effect                False    -1.163672    0.706856    -1.646266 9.975059e-02     -2.549306      0.221961
Baseline MLR                      Station / Stop["MTA Subway Complex 366"]  main effect                False    -0.385466    0.680203    -0.566693 5.709398e-01     -1.718852      0.947920
Baseline MLR                      Station / Stop["MTA Subway Complex 367"]  main effect                False    -1.556604    0.680910    -2.286064 2.227802e-02     -2.891377     -0.221831
Baseline MLR                      Station / Stop["MTA Subway Complex 368"]  main effect                False    -0.683261    0.706923    -0.966528 3.338112e-01     -2.069026      0.702505
Baseline MLR                      Station / Stop["MTA Subway Complex 369"]  main effect                False    -1.565381    0.692339    -2.261003 2.378738e-02     -2.922559     -0.208204
Baseline MLR                       Station / Stop["MTA Subway Complex 37"]  main effect                False    -1.323443    0.685947    -1.929367 5.372264e-02     -2.668089      0.021203
Baseline MLR                      Station / Stop["MTA Subway Complex 370"]  main effect                False    -0.823827    0.700263    -1.176454 2.394505e-01     -2.196536      0.548882
Baseline MLR                      Station / Stop["MTA Subway Complex 371"]  main effect                False     0.054441    0.706353     0.077073 9.385672e-01     -1.330207      1.439089
Baseline MLR                      Station / Stop["MTA Subway Complex 372"]  main effect                False    -0.783503    0.798818    -0.980828 3.267089e-01     -2.349408      0.782402
Baseline MLR                      Station / Stop["MTA Subway Complex 373"]  main effect                False    -0.124448    0.736700    -0.168926 8.658593e-01     -1.568583      1.319688
Baseline MLR                      Station / Stop["MTA Subway Complex 374"]  main effect                False    -1.263718    0.693367    -1.822583 6.840603e-02     -2.622910      0.095473
Baseline MLR                      Station / Stop["MTA Subway Complex 375"]  main effect                False    -1.028514    0.708370    -1.451945 1.465584e-01     -2.417116      0.360088
Baseline MLR                      Station / Stop["MTA Subway Complex 376"]  main effect                False    -0.654750    0.680445    -0.962238 3.359609e-01     -1.988610      0.679111
Baseline MLR                      Station / Stop["MTA Subway Complex 377"]  main effect                False     0.262824    0.715967     0.367090 7.135623e-01     -1.140669      1.666318
Baseline MLR                      Station / Stop["MTA Subway Complex 378"]  main effect                False    -1.383469    0.748097    -1.849317 6.445111e-02     -2.849947      0.083010
Baseline MLR                      Station / Stop["MTA Subway Complex 379"]  main effect                False    -0.833187    0.706608    -1.179136 2.383813e-01     -2.218336      0.551962
Baseline MLR                       Station / Stop["MTA Subway Complex 38"]  main effect                False    -0.527103    0.679462    -0.775765 4.379118e-01     -1.859036      0.804831
Baseline MLR                      Station / Stop["MTA Subway Complex 380"]  main effect                False    -1.656281    0.716181    -2.312656 2.076826e-02     -3.060196     -0.252367
Baseline MLR                      Station / Stop["MTA Subway Complex 381"]  main effect                False    -0.379704    0.735955    -0.515935 6.059152e-01     -1.822380      1.062971
Baseline MLR                      Station / Stop["MTA Subway Complex 382"]  main effect                False    -1.613693    0.714758    -2.257679 2.399405e-02     -3.014817     -0.212570
Baseline MLR                      Station / Stop["MTA Subway Complex 383"]  main effect                False    -0.972531    0.715812    -1.358640 1.743011e-01     -2.375721      0.430659
Baseline MLR                      Station / Stop["MTA Subway Complex 384"]  main effect                False    -0.290732    0.715745    -0.406196 6.846103e-01     -1.693790      1.112326
Baseline MLR                      Station / Stop["MTA Subway Complex 385"]  main effect                False    -1.358944    0.680543    -1.996853 4.587689e-02     -2.692998     -0.024891
Baseline MLR                      Station / Stop["MTA Subway Complex 386"]  main effect                False    -1.550699    0.692433    -2.239495 2.515266e-02     -2.908060     -0.193339
Baseline MLR                      Station / Stop["MTA Subway Complex 387"]  main effect                False    -1.227946    0.665474    -1.845220 6.504456e-02     -2.532459      0.076568
Baseline MLR                      Station / Stop["MTA Subway Complex 388"]  main effect                False    -0.522137    0.698615    -0.747389 4.548519e-01     -1.891615      0.847342
Baseline MLR                       Station / Stop["MTA Subway Complex 39"]  main effect                False    -0.691746    0.674809    -1.025099 3.053492e-01     -2.014560      0.631067
Baseline MLR                      Station / Stop["MTA Subway Complex 391"]  main effect                False    -0.648163    0.716816    -0.904225 3.659048e-01     -2.053322      0.756996
Baseline MLR                      Station / Stop["MTA Subway Complex 392"]  main effect                False     2.981411    0.703132     4.240188 2.259910e-05      1.603078      4.359745
Baseline MLR                      Station / Stop["MTA Subway Complex 393"]  main effect                False    -0.517259    0.679734    -0.760973 4.466968e-01     -1.849727      0.815208
Baseline MLR                      Station / Stop["MTA Subway Complex 394"]  main effect                False     0.045892    0.699244     0.065631 9.476733e-01     -1.324820      1.416604
Baseline MLR                      Station / Stop["MTA Subway Complex 395"]  main effect                False     0.141069    0.680253     0.207377 8.357209e-01     -1.192416      1.474553
Baseline MLR                      Station / Stop["MTA Subway Complex 396"]  main effect                False    -1.047121    0.691739    -1.513752 1.301305e-01     -2.403121      0.308879
Baseline MLR                      Station / Stop["MTA Subway Complex 397"]  main effect                False     3.475499    0.801245     4.337626 1.459007e-05      1.904837      5.046161
Baseline MLR                      Station / Stop["MTA Subway Complex 398"]  main effect                False    -0.934343    0.735510    -1.270333 2.040052e-01     -2.376147      0.507462
Baseline MLR                      Station / Stop["MTA Subway Complex 399"]  main effect                False     0.296542    0.674277     0.439792 6.601006e-01     -1.025229      1.618313
Baseline MLR                        Station / Stop["MTA Subway Complex 4"]  main effect                False     0.379560    0.664643     0.571073 5.679673e-01     -0.923326      1.682445
Baseline MLR                      Station / Stop["MTA Subway Complex 403"]  main effect                False    -0.519972    0.706673    -0.735803 4.618734e-01     -1.905248      0.865303
Baseline MLR                      Station / Stop["MTA Subway Complex 404"]  main effect                False    -0.438304    0.725305    -0.604303 5.456602e-01     -1.860103      0.983495
Baseline MLR                      Station / Stop["MTA Subway Complex 405"]  main effect                False     0.737790    0.735440     1.003195 3.157989e-01     -0.703877      2.179456
Baseline MLR                      Station / Stop["MTA Subway Complex 407"]  main effect                False     0.080887    0.724737     0.111609 9.111361e-01     -1.339799      1.501574
Baseline MLR                      Station / Stop["MTA Subway Complex 409"]  main effect                False    -0.703502    0.665478    -1.057138 2.904822e-01     -2.008023      0.601019
Baseline MLR                       Station / Stop["MTA Subway Complex 41"]  main effect                False     0.604353    0.692217     0.873068 3.826535e-01     -0.752585      1.961290
Baseline MLR                      Station / Stop["MTA Subway Complex 413"]  main effect                False     0.960951    0.763420     1.258745 2.081613e-01     -0.535564      2.457466
Baseline MLR                      Station / Stop["MTA Subway Complex 414"]  main effect                False     1.565818    0.692841     2.259995 2.384988e-02      0.207657      2.923979
Baseline MLR                      Station / Stop["MTA Subway Complex 416"]  main effect                False    -1.224111    0.692741    -1.767054 7.725944e-02     -2.582075      0.133854
Baseline MLR                      Station / Stop["MTA Subway Complex 417"]  main effect                False    -0.835736    0.661928    -1.262578 2.067799e-01     -2.133299      0.461827
Baseline MLR                      Station / Stop["MTA Subway Complex 418"]  main effect                False    -0.785900    0.686290    -1.145144 2.521858e-01     -2.131219      0.559418
Baseline MLR                      Station / Stop["MTA Subway Complex 419"]  main effect                False     0.743009    0.798693     0.930280 3.522556e-01     -0.822652      2.308670
Baseline MLR                       Station / Stop["MTA Subway Complex 42"]  main effect                False     3.555756    0.658030     5.403640 6.729189e-08      2.265835      4.845677
Baseline MLR                      Station / Stop["MTA Subway Complex 420"]  main effect                False    -0.409495    0.699803    -0.585157 5.584598e-01     -1.781304      0.962314
Baseline MLR                      Station / Stop["MTA Subway Complex 421"]  main effect                False    -0.762600    0.679970    -1.121521 2.621018e-01     -2.095530      0.570329
Baseline MLR                      Station / Stop["MTA Subway Complex 422"]  main effect                False    -0.803401    0.686218    -1.170765 2.417300e-01     -2.148579      0.541778
Baseline MLR                      Station / Stop["MTA Subway Complex 423"]  main effect                False     0.068546    0.692242     0.099020 9.211252e-01     -1.288441      1.425532
Baseline MLR                      Station / Stop["MTA Subway Complex 424"]  main effect                False    -0.075766    0.685471    -0.110531 9.119911e-01     -1.419480      1.267948
Baseline MLR                      Station / Stop["MTA Subway Complex 425"]  main effect                False    -0.387273    0.699828    -0.553382 5.800180e-01     -1.759131      0.984585
Baseline MLR                      Station / Stop["MTA Subway Complex 426"]  main effect                False     1.389323    0.737494     1.883844 5.962443e-02     -0.056369      2.835016
Baseline MLR                      Station / Stop["MTA Subway Complex 427"]  main effect                False    -0.013976    0.726239    -0.019244 9.846466e-01     -1.437605      1.409653
Baseline MLR                      Station / Stop["MTA Subway Complex 428"]  main effect                False     1.428047    0.700144     2.039646 4.142028e-02      0.055569      2.800524
Baseline MLR                      Station / Stop["MTA Subway Complex 429"]  main effect                False     0.824693    0.700367     1.177515 2.390271e-01     -0.548222      2.197607
Baseline MLR                       Station / Stop["MTA Subway Complex 43"]  main effect                False    -0.735049    0.685429    -1.072393 2.835778e-01     -2.078680      0.608582
Baseline MLR                      Station / Stop["MTA Subway Complex 430"]  main effect                False     1.488300    0.666256     2.233824 2.552379e-02      0.182252      2.794347
Baseline MLR                      Station / Stop["MTA Subway Complex 431"]  main effect                False     1.469343    0.693793     2.117839 3.422121e-02      0.109315      2.829370
Baseline MLR                      Station / Stop["MTA Subway Complex 432"]  main effect                False     0.763579    0.707898     1.078658 2.807748e-01     -0.624097      2.151255
Baseline MLR                      Station / Stop["MTA Subway Complex 433"]  main effect                False     1.457500    0.737104     1.977333 4.804022e-02      0.012572      2.902428
Baseline MLR                      Station / Stop["MTA Subway Complex 434"]  main effect                False     2.064384    0.692229     2.982225 2.870737e-03      0.707422      3.421345
Baseline MLR                      Station / Stop["MTA Subway Complex 436"]  main effect                False    -0.179737    0.686349    -0.261874 7.934255e-01     -1.525172      1.165698
Baseline MLR                      Station / Stop["MTA Subway Complex 437"]  main effect                False    -0.266635    0.699629    -0.381109 7.031332e-01     -1.638102      1.104832
Baseline MLR                      Station / Stop["MTA Subway Complex 438"]  main effect                False     1.382041    0.699957     1.974467 4.836504e-02      0.009932      2.754151
Baseline MLR                      Station / Stop["MTA Subway Complex 439"]  main effect                False     1.594246    0.680748     2.341903 1.921151e-02      0.259791      2.928701
Baseline MLR                       Station / Stop["MTA Subway Complex 44"]  main effect                False     1.394288    0.748116     1.863734 6.239778e-02     -0.072226      2.860803
Baseline MLR                      Station / Stop["MTA Subway Complex 440"]  main effect                False     1.749199    0.699906     2.499190 1.246878e-02      0.377188      3.121209
Baseline MLR                      Station / Stop["MTA Subway Complex 441"]  main effect                False     1.868635    0.655042     2.852695 4.346790e-03      0.584571      3.152700
Baseline MLR                      Station / Stop["MTA Subway Complex 442"]  main effect                False    -0.750345    0.716089    -1.047837 2.947471e-01     -2.154078      0.653389
Baseline MLR                      Station / Stop["MTA Subway Complex 443"]  main effect                False    -0.724893    0.700037    -1.035507 3.004651e-01     -2.097159      0.647373
Baseline MLR                      Station / Stop["MTA Subway Complex 444"]  main effect                False    -0.839131    0.736321    -1.139627 2.544780e-01     -2.282525      0.604263
Baseline MLR                      Station / Stop["MTA Subway Complex 445"]  main effect                False    -1.272150    0.680996    -1.868073 6.179059e-02     -2.607092      0.062791
Baseline MLR                      Station / Stop["MTA Subway Complex 446"]  main effect                False    -1.027066    0.707010    -1.452690 1.463514e-01     -2.413002      0.358870
Baseline MLR                      Station / Stop["MTA Subway Complex 447"]  main effect                False    -0.050462    0.679653    -0.074246 9.408165e-01     -1.382771      1.281848
Baseline MLR                      Station / Stop["MTA Subway Complex 448"]  main effect                False    -0.803944    0.686492    -1.171091 2.415991e-01     -2.149658      0.541770
Baseline MLR                      Station / Stop["MTA Subway Complex 449"]  main effect                False    -1.062935    0.675288    -1.574047 1.155183e-01     -2.386686      0.260817
Baseline MLR                       Station / Stop["MTA Subway Complex 45"]  main effect                False    -1.232954    0.665927    -1.851484 6.413888e-02     -2.538357      0.072449
Baseline MLR                      Station / Stop["MTA Subway Complex 450"]  main effect                False    -1.519904    0.698515    -2.175908 2.959300e-02     -2.889187     -0.150621
Baseline MLR                      Station / Stop["MTA Subway Complex 451"]  main effect                False    -0.743065    0.735455    -1.010348 3.123611e-01     -2.184761      0.698631
Baseline MLR                      Station / Stop["MTA Subway Complex 452"]  main effect                False    -1.111169    0.692011    -1.605711 1.083792e-01     -2.467703      0.245364
Baseline MLR                      Station / Stop["MTA Subway Complex 453"]  main effect                False    -0.727975    0.653145    -1.114569 2.650704e-01     -2.008321      0.552370
Baseline MLR                      Station / Stop["MTA Subway Complex 455"]  main effect                False    -2.322396    0.675147    -3.439837 5.852078e-04     -3.645872     -0.998920
Baseline MLR                      Station / Stop["MTA Subway Complex 456"]  main effect                False    -0.505865    0.670186    -0.754814 4.503841e-01     -1.819615      0.807884
Baseline MLR                      Station / Stop["MTA Subway Complex 457"]  main effect                False    -2.429636    0.680759    -3.569012 3.605517e-04     -3.764112     -1.095160
Baseline MLR                      Station / Stop["MTA Subway Complex 458"]  main effect                False     0.062397    0.714965     0.087272 9.304572e-01     -1.339132      1.463926
Baseline MLR                      Station / Stop["MTA Subway Complex 459"]  main effect                False    -1.212129    0.748846    -1.618662 1.055616e-01     -2.680076      0.255817
Baseline MLR                       Station / Stop["MTA Subway Complex 46"]  main effect                False    -0.791923    0.715515    -1.106787 2.684212e-01     -2.194532      0.610686
Baseline MLR                      Station / Stop["MTA Subway Complex 460"]  main effect                False     0.104219    0.686317     0.151852 8.793073e-01     -1.241154      1.449592
Baseline MLR                      Station / Stop["MTA Subway Complex 461"]  main effect                False     2.622242    0.702335     3.733605 1.901444e-04      1.245470      3.999014
Baseline MLR                      Station / Stop["MTA Subway Complex 463"]  main effect                False    -0.997909    0.708073    -1.409331 1.587785e-01     -2.385928      0.390110
Baseline MLR                      Station / Stop["MTA Subway Complex 464"]  main effect                False    -0.386845    0.660749    -0.585465 5.582528e-01     -1.682097      0.908407
Baseline MLR                       Station / Stop["MTA Subway Complex 47"]  main effect                False     0.783928    0.685718     1.143223 2.529823e-01     -0.560269      2.128125
Baseline MLR                      Station / Stop["MTA Subway Complex 471"]  main effect                False    -1.220840    0.664850    -1.836264 6.635779e-02     -2.524131      0.082450
Baseline MLR                      Station / Stop["MTA Subway Complex 475"]  main effect                False    -0.570703    0.706587    -0.807689 4.192948e-01     -1.955811      0.814404
Baseline MLR                      Station / Stop["MTA Subway Complex 476"]  main effect                False    -0.046280    0.669062    -0.069171 9.448553e-01     -1.357828      1.265268
Baseline MLR                      Station / Stop["MTA Subway Complex 477"]  main effect                False    -0.215521    0.669649    -0.321841 7.475817e-01     -1.528219      1.097177
Baseline MLR                       Station / Stop["MTA Subway Complex 48"]  main effect                False    -0.844879    0.680566    -1.241436 2.144833e-01     -2.178976      0.489219
Baseline MLR                       Station / Stop["MTA Subway Complex 49"]  main effect                False    -1.531591    0.692309    -2.212295 2.697606e-02     -2.888708     -0.174474
Baseline MLR                        Station / Stop["MTA Subway Complex 5"]  main effect                False     0.382687    0.669860     0.571294 5.678177e-01     -0.930425      1.695799
Baseline MLR                       Station / Stop["MTA Subway Complex 50"]  main effect                False    -0.509516    0.707364    -0.720303 4.713608e-01     -1.896146      0.877113
Baseline MLR                       Station / Stop["MTA Subway Complex 51"]  main effect                False     0.538363    0.706045     0.762505 4.457825e-01     -0.845682      1.922407
Baseline MLR                       Station / Stop["MTA Subway Complex 52"]  main effect                False    -0.773407    0.665515    -1.162118 2.452242e-01     -2.078002      0.531188
Baseline MLR                       Station / Stop["MTA Subway Complex 53"]  main effect                False    -1.552205    0.778845    -1.992958 4.630190e-02     -3.078957     -0.025453
Baseline MLR                       Station / Stop["MTA Subway Complex 54"]  main effect                False     0.344952    0.725367     0.475555 6.344049e-01     -1.076968      1.766873
Baseline MLR                       Station / Stop["MTA Subway Complex 55"]  main effect                False    -0.357887    0.691221    -0.517760 6.046411e-01     -1.712873      0.997099
Baseline MLR                       Station / Stop["MTA Subway Complex 56"]  main effect                False    -1.431740    0.699931    -2.045543 4.083587e-02     -2.803800     -0.059680
Baseline MLR                       Station / Stop["MTA Subway Complex 57"]  main effect                False     0.768167    0.749780     1.024524 3.056205e-01     -0.701609      2.237944
Baseline MLR                       Station / Stop["MTA Subway Complex 58"]  main effect                False     4.590644    0.667696     6.875351 6.676391e-12      3.281774      5.899513
Baseline MLR                       Station / Stop["MTA Subway Complex 59"]  main effect                False    -0.238206    0.692263    -0.344098 7.307824e-01     -1.595233      1.118821
Baseline MLR                        Station / Stop["MTA Subway Complex 6"]  main effect                False     0.959822    0.798817     1.201554 2.295741e-01     -0.606082      2.525725
Baseline MLR                       Station / Stop["MTA Subway Complex 60"]  main effect                False    -0.180673    0.725332    -0.249090 8.032982e-01     -1.602525      1.241179
Baseline MLR                      Station / Stop["MTA Subway Complex 601"]  main effect                False     4.448990    0.675151     6.589619 4.705385e-11      3.125506      5.772474
Baseline MLR                      Station / Stop["MTA Subway Complex 602"]  main effect                False     4.989754    0.692787     7.202438 6.484187e-13      3.631700      6.347809
Baseline MLR                      Station / Stop["MTA Subway Complex 603"]  main effect                False     3.398230    0.702666     4.836198 1.349615e-06      2.020810      4.775650
Baseline MLR                      Station / Stop["MTA Subway Complex 604"]  main effect                False     3.296696    0.708374     4.653890 3.312775e-06      1.908085      4.685306
Baseline MLR                      Station / Stop["MTA Subway Complex 605"]  main effect                False     4.435019    0.781342     5.676158 1.428486e-08      2.903372      5.966666
Baseline MLR                      Station / Stop["MTA Subway Complex 606"]  main effect                False     2.811092    0.688395     4.083546 4.481103e-05      1.461647      4.160538
Baseline MLR                      Station / Stop["MTA Subway Complex 607"]  main effect                False     5.534141    0.691323     8.005140 1.371518e-15      4.178955      6.889326
Baseline MLR                      Station / Stop["MTA Subway Complex 608"]  main effect                False     3.786821    0.661700     5.722866 1.087436e-08      2.489705      5.083937
Baseline MLR                      Station / Stop["MTA Subway Complex 609"]  main effect                False     3.506370    0.702159     4.993696 6.056024e-07      2.129943      4.882798
Baseline MLR                       Station / Stop["MTA Subway Complex 61"]  main effect                False    -1.318218    0.670695    -1.965450 4.939870e-02     -2.632966     -0.003469
Baseline MLR                      Station / Stop["MTA Subway Complex 610"]  main effect                False     4.668814    0.738369     6.323141 2.708638e-10      3.221405      6.116223
Baseline MLR                      Station / Stop["MTA Subway Complex 611"]  main effect                False     5.451186    0.681382     8.000188 1.427335e-15      4.115488      6.786884
Baseline MLR                      Station / Stop["MTA Subway Complex 612"]  main effect                False     2.627159    0.726380     3.616785 3.002288e-04      1.203253      4.051064
Baseline MLR                      Station / Stop["MTA Subway Complex 613"]  main effect                False     5.115123    0.645578     7.923326 2.643146e-15      3.849612      6.380635
Baseline MLR                      Station / Stop["MTA Subway Complex 614"]  main effect                False     4.876062    0.739570     6.593101 4.596920e-11      3.426299      6.325825
Baseline MLR                      Station / Stop["MTA Subway Complex 615"]  main effect                False     1.363721    0.728711     1.871414 6.132623e-02     -0.064756      2.792198
Baseline MLR                      Station / Stop["MTA Subway Complex 616"]  main effect                False     4.614272    0.691504     6.672802 2.686767e-11      3.258731      5.969812
Baseline MLR                      Station / Stop["MTA Subway Complex 617"]  main effect                False     5.619016    0.687039     8.178599 3.341104e-16      4.272229      6.965803
Baseline MLR                      Station / Stop["MTA Subway Complex 618"]  main effect                False     3.333100    0.719226     4.634284 3.641755e-06      1.923216      4.742983
Baseline MLR                      Station / Stop["MTA Subway Complex 619"]  main effect                False     4.662944    0.683478     6.822377 9.645967e-12      3.323138      6.002751
Baseline MLR                       Station / Stop["MTA Subway Complex 62"]  main effect                False    -0.841540    0.700174    -1.201901 2.294394e-01     -2.214076      0.530995
Baseline MLR                      Station / Stop["MTA Subway Complex 620"]  main effect                False     4.275429    0.684756     6.243726 4.503500e-10      2.933117      5.617741
Baseline MLR                      Station / Stop["MTA Subway Complex 621"]  main effect                False     3.586745    0.714201     5.022040 5.229541e-07      2.186713      4.986777
Baseline MLR                      Station / Stop["MTA Subway Complex 622"]  main effect                False     4.293369    0.674388     6.366318 2.049274e-10      2.971381      5.615357
Baseline MLR                      Station / Stop["MTA Subway Complex 623"]  main effect                False     4.866761    0.660035     7.373489 1.838498e-13      3.572909      6.160613
Baseline MLR                      Station / Stop["MTA Subway Complex 624"]  main effect                False     5.022178    0.690875     7.269296 3.975132e-13      3.667870      6.376486
Baseline MLR                      Station / Stop["MTA Subway Complex 625"]  main effect                False     3.229504    0.663528     4.867173 1.154991e-06      1.928805      4.530202
Baseline MLR                      Station / Stop["MTA Subway Complex 626"]  main effect                False     4.220217    0.674233     6.259281 4.078587e-10      2.898532      5.541902
Baseline MLR                      Station / Stop["MTA Subway Complex 627"]  main effect                False     2.868338    0.707647     4.053345 5.099649e-05      1.481153      4.255523
Baseline MLR                      Station / Stop["MTA Subway Complex 628"]  main effect                False     5.140662    0.666363     7.714504 1.369899e-14      3.834405      6.446920
Baseline MLR                      Station / Stop["MTA Subway Complex 629"]  main effect                False     2.032880    0.667118     3.047255 2.317387e-03      0.725142      3.340617
Baseline MLR                      Station / Stop["MTA Subway Complex 630"]  main effect                False     1.643217    0.694083     2.367464 1.793550e-02      0.282621      3.003813
Baseline MLR                      Station / Stop["MTA Subway Complex 635"]  main effect                False     2.164352    0.681716     3.174857 1.505118e-03      0.827999      3.500705
Baseline MLR                      Station / Stop["MTA Subway Complex 636"]  main effect                False     4.499796    0.728651     6.175520 6.935561e-10      3.071439      5.928154
Baseline MLR                       Station / Stop["MTA Subway Complex 64"]  main effect                False    -1.289522    0.674682    -1.911305 5.600317e-02     -2.612085      0.033041
Baseline MLR                       Station / Stop["MTA Subway Complex 65"]  main effect                False    -0.390131    0.654404    -0.596162 5.510851e-01     -1.672945      0.892683
Baseline MLR                       Station / Stop["MTA Subway Complex 66"]  main effect                False    -0.680771    0.699106    -0.973773 3.302005e-01     -2.051213      0.689672
Baseline MLR                       Station / Stop["MTA Subway Complex 67"]  main effect                False    -0.890283    0.716295    -1.242900 2.139432e-01     -2.294420      0.513854
Baseline MLR                       Station / Stop["MTA Subway Complex 68"]  main effect                False    -0.717336    0.724932    -0.989522 3.224394e-01     -2.138405      0.703732
Baseline MLR                       Station / Stop["MTA Subway Complex 69"]  main effect                False    -0.494114    0.670566    -0.736861 4.612299e-01     -1.808610      0.820382
Baseline MLR                       Station / Stop["MTA Subway Complex 70"]  main effect                False    -0.464266    0.749374    -0.619539 5.355798e-01     -1.933247      1.004714
Baseline MLR                       Station / Stop["MTA Subway Complex 71"]  main effect                False    -0.560732    0.685356    -0.818161 4.132909e-01     -1.904221      0.782757
Baseline MLR                       Station / Stop["MTA Subway Complex 72"]  main effect                False    -0.175746    0.699277    -0.251326 8.015690e-01     -1.546523      1.195030
Baseline MLR                       Station / Stop["MTA Subway Complex 74"]  main effect                False    -0.569337    0.685873    -0.830092 4.065132e-01     -1.913839      0.775164
Baseline MLR                       Station / Stop["MTA Subway Complex 75"]  main effect                False    -0.632820    0.680284    -0.930228 3.522825e-01     -1.966365      0.700726
Baseline MLR                       Station / Stop["MTA Subway Complex 76"]  main effect                False    -0.134879    0.685525    -0.196753 8.440259e-01     -1.478698      1.208939
Baseline MLR                       Station / Stop["MTA Subway Complex 77"]  main effect                False    -0.937478    0.725915    -1.291444 1.965892e-01     -2.360473      0.485516
Baseline MLR                       Station / Stop["MTA Subway Complex 78"]  main effect                False    -0.484653    0.707549    -0.684975 4.933810e-01     -1.871645      0.902339
Baseline MLR                       Station / Stop["MTA Subway Complex 79"]  main effect                False     0.072916    0.670428     0.108760 9.133954e-01     -1.241309      1.387142
Baseline MLR                        Station / Stop["MTA Subway Complex 8"]  main effect                False     3.327551    0.717065     4.640518 3.533903e-06      1.921905      4.733197
Baseline MLR                       Station / Stop["MTA Subway Complex 80"]  main effect                False    -1.849431    0.763075    -2.423656 1.538845e-02     -3.345270     -0.353593
Baseline MLR                       Station / Stop["MTA Subway Complex 81"]  main effect                False    -1.760651    0.725646    -2.426323 1.527591e-02     -3.183118     -0.338184
Baseline MLR                       Station / Stop["MTA Subway Complex 82"]  main effect                False    -1.820459    0.693007    -2.626898 8.634093e-03     -3.178945     -0.461973
Baseline MLR                       Station / Stop["MTA Subway Complex 83"]  main effect                False    -1.098106    0.686440    -1.599711 1.097045e-01     -2.443720      0.247508
Baseline MLR                       Station / Stop["MTA Subway Complex 84"]  main effect                False    -1.859575    0.821305    -2.264172 2.359172e-02     -3.469561     -0.249590
Baseline MLR                       Station / Stop["MTA Subway Complex 85"]  main effect                False    -1.338249    0.674705    -1.983458 4.735242e-02     -2.660859     -0.015640
Baseline MLR                       Station / Stop["MTA Subway Complex 86"]  main effect                False    -1.798267    0.707848    -2.540470 1.109018e-02     -3.185846     -0.410688
Baseline MLR                       Station / Stop["MTA Subway Complex 87"]  main effect                False    -1.189133    0.725486    -1.639086 1.012371e-01     -2.611287      0.233020
Baseline MLR                       Station / Stop["MTA Subway Complex 88"]  main effect                False    -1.258314    0.725819    -1.733647 8.302155e-02     -2.681120      0.164493
Baseline MLR                       Station / Stop["MTA Subway Complex 89"]  main effect                False    -1.416593    0.654607    -2.164036 3.049281e-02     -2.699804     -0.133381
Baseline MLR                        Station / Stop["MTA Subway Complex 9"]  main effect                False     3.876277    0.656580     5.903739 3.707127e-09      2.589198      5.163356
Baseline MLR                       Station / Stop["MTA Subway Complex 90"]  main effect                False    -0.742856    0.736654    -1.008418 3.132859e-01     -2.186903      0.701191
Baseline MLR                       Station / Stop["MTA Subway Complex 91"]  main effect                False    -0.744320    0.707508    -1.052031 2.928190e-01     -2.131233      0.642592
Baseline MLR                       Station / Stop["MTA Subway Complex 93"]  main effect                False    -0.620192    0.651086    -0.952551 3.408481e-01     -1.896501      0.656117
Baseline MLR                       Station / Stop["MTA Subway Complex 94"]  main effect                False    -1.209992    0.699512    -1.729765 8.371301e-02     -2.581230      0.161246
Baseline MLR                       Station / Stop["MTA Subway Complex 95"]  main effect                False    -1.274011    0.661033    -1.927302 5.397937e-02     -2.569820      0.021798
Baseline MLR                       Station / Stop["MTA Subway Complex 96"]  main effect                False    -0.966415    0.698959    -1.382648 1.668135e-01     -2.336568      0.403739
Baseline MLR                       Station / Stop["MTA Subway Complex 97"]  main effect                False     0.773121    0.692476     1.116458 2.642614e-01     -0.584325      2.130566
Baseline MLR                       Station / Stop["MTA Subway Complex 98"]  main effect                False    -0.158836    0.644493    -0.246450 8.053402e-01     -1.422221      1.104549
Baseline MLR                       Station / Stop["MTA Subway Complex 99"]  main effect                False     0.035771    0.726220     0.049257 9.607158e-01     -1.387821      1.459363
Baseline MLR                                        Time of Day["Evening"]  main effect                False    -0.111531    0.078127    -1.427549 1.534630e-01     -0.264682      0.041621
Baseline MLR                                         Time of Day["Midday"]  main effect                False    -0.228105    0.078213    -2.916470 3.550572e-03     -0.381423     -0.074786
Baseline MLR                                        Time of Day["Morning"]  main effect                False     0.480597    0.076418     6.289072 3.371298e-10      0.330797      0.630397
Baseline MLR                                          Time of Day["Night"]  main effect                False     1.687291    0.081273    20.760873 3.735354e-93      1.527974      1.846608
Baseline MLR                                         Day of Week["Monday"]  main effect                False     0.031783    0.078668     0.404010 6.862169e-01     -0.122428      0.185993
Baseline MLR                                       Day of Week["Saturday"]  main effect                False    -0.159789    0.087562    -1.824859 6.806177e-02     -0.331436      0.011858
Baseline MLR                                         Day of Week["Sunday"]  main effect                False     0.185548    0.086970     2.133464 3.291876e-02      0.015062      0.356035
Baseline MLR                                       Day of Week["Thursday"]  main effect                False     0.103272    0.079207     1.303832 1.923304e-01     -0.051995      0.258539
Baseline MLR                                        Day of Week["Tuesday"]  main effect                False     0.168878    0.078965     2.138637 3.249705e-02      0.014084      0.323671
Baseline MLR                                      Day of Week["Wednesday"]  main effect                False     0.128270    0.079362     1.616267 1.060783e-01     -0.027301      0.283842
Baseline MLR                                        Month of Year["March"]  main effect                False     0.155744    0.054200     2.873492 4.070920e-03      0.049497      0.261992
Baseline MLR                                     Month of Year["November"]  main effect                False     0.077269    0.048812     1.582990 1.134656e-01     -0.018416      0.172953
Enhanced MLR                                                     Intercept    intercept                False     8.623837    0.543416    15.869667 8.156082e-56      7.558590      9.689085
Enhanced MLR                                              Passenger Volume  main effect                False    -0.000968    0.000273    -3.552379 3.840937e-04     -0.001503     -0.000434
Enhanced MLR                                             Vehicle Frequency  main effect                False    -0.144562    0.008327   -17.361573 3.082777e-66     -0.160884     -0.128240
Enhanced MLR                       Station / Stop["MTA Subway Complex 10"]  main effect                False     2.667873    0.643450     4.146203 3.417339e-05      1.406533      3.929214
Enhanced MLR                      Station / Stop["MTA Subway Complex 100"]  main effect                False    -0.566504    0.681859    -0.830823 4.061002e-01     -1.903136      0.770129
Enhanced MLR                      Station / Stop["MTA Subway Complex 101"]  main effect                False     0.250024    0.611960     0.408562 6.828728e-01     -0.949589      1.449636
Enhanced MLR                      Station / Stop["MTA Subway Complex 103"]  main effect                False    -1.375269    0.630385    -2.181635 2.916722e-02     -2.610998     -0.139540
Enhanced MLR                      Station / Stop["MTA Subway Complex 107"]  main effect                False    -1.237390    0.629911    -1.964388 4.952178e-02     -2.472191     -0.002589
Enhanced MLR                      Station / Stop["MTA Subway Complex 108"]  main effect                False    -1.339089    0.641269    -2.088184 3.681464e-02     -2.596155     -0.082022
Enhanced MLR                      Station / Stop["MTA Subway Complex 109"]  main effect                False    -2.062037    0.691742    -2.980936 2.882857e-03     -3.418043     -0.706031
Enhanced MLR                      Station / Stop["MTA Subway Complex 110"]  main effect                False    -1.750524    0.653933    -2.676915 7.446405e-03     -3.032415     -0.468633
Enhanced MLR                      Station / Stop["MTA Subway Complex 111"]  main effect                False    -2.053123    0.671474    -3.057637 2.238702e-03     -3.369398     -0.736848
Enhanced MLR                      Station / Stop["MTA Subway Complex 113"]  main effect                False    -1.954601    0.670826    -2.913722 3.581958e-03     -3.269607     -0.639595
Enhanced MLR                      Station / Stop["MTA Subway Complex 114"]  main effect                False    -1.709393    0.620368    -2.755451 5.875182e-03     -2.925486     -0.493300
Enhanced MLR                      Station / Stop["MTA Subway Complex 118"]  main effect                False    -2.065176    0.608989    -3.391154 6.995600e-04     -3.258964     -0.871388
Enhanced MLR                      Station / Stop["MTA Subway Complex 119"]  main effect                False    -0.735298    0.682652    -1.077119 2.814614e-01     -2.073485      0.602890
Enhanced MLR                      Station / Stop["MTA Subway Complex 120"]  main effect                False    -0.769521    0.644058    -1.194802 2.322019e-01     -2.032054      0.493011
Enhanced MLR                      Station / Stop["MTA Subway Complex 122"]  main effect                False    -1.564963    0.635299    -2.463350 1.378668e-02     -2.810326     -0.319601
Enhanced MLR                      Station / Stop["MTA Subway Complex 123"]  main effect                False    -1.895052    0.681731    -2.779765 5.453295e-03     -3.231434     -0.558669
Enhanced MLR                      Station / Stop["MTA Subway Complex 124"]  main effect                False    -1.900541    0.609166    -3.119906 1.815906e-03     -3.094677     -0.706406
Enhanced MLR                      Station / Stop["MTA Subway Complex 125"]  main effect                False    -1.810058    0.635048    -2.850270 4.380050e-03     -3.054929     -0.565187
Enhanced MLR                      Station / Stop["MTA Subway Complex 126"]  main effect                False    -1.020059    0.759085    -1.343801 1.790531e-01     -2.508077      0.467958
Enhanced MLR                      Station / Stop["MTA Subway Complex 127"]  main effect                False    -1.498662    0.654175    -2.290921 2.199542e-02     -2.781027     -0.216298
Enhanced MLR                      Station / Stop["MTA Subway Complex 129"]  main effect                False    -1.871350    0.616673    -3.034590 2.416832e-03     -3.080200     -0.662499
Enhanced MLR                       Station / Stop["MTA Subway Complex 13"]  main effect                False     1.078546    0.682517     1.580249 1.140918e-01     -0.259376      2.416469
Enhanced MLR                      Station / Stop["MTA Subway Complex 130"]  main effect                False    -0.984161    0.672324    -1.463820 1.432847e-01     -2.302103      0.333781
Enhanced MLR                      Station / Stop["MTA Subway Complex 131"]  main effect                False    -1.642860    0.649239    -2.530437 1.141219e-02     -2.915550     -0.370170
Enhanced MLR                      Station / Stop["MTA Subway Complex 133"]  main effect                False    -1.322003    0.721692    -1.831812 6.701881e-02     -2.736719      0.092713
Enhanced MLR                      Station / Stop["MTA Subway Complex 134"]  main effect                False    -1.314227    0.642418    -2.045752 4.081538e-02     -2.573545     -0.054910
Enhanced MLR                      Station / Stop["MTA Subway Complex 135"]  main effect                False    -1.753156    0.707663    -2.477389 1.325647e-02     -3.140372     -0.365940
Enhanced MLR                      Station / Stop["MTA Subway Complex 136"]  main effect                False    -1.192232    0.721279    -1.652942 9.838427e-02     -2.606139      0.221675
Enhanced MLR                      Station / Stop["MTA Subway Complex 137"]  main effect                False    -2.025097    0.663359    -3.052790 2.275137e-03     -3.325466     -0.724728
Enhanced MLR                      Station / Stop["MTA Subway Complex 138"]  main effect                False    -0.819370    0.634271    -1.291828 1.964562e-01     -2.062718      0.423979
Enhanced MLR                       Station / Stop["MTA Subway Complex 14"]  main effect                False     1.131723    0.636170     1.778964 7.528593e-02     -0.115347      2.378793
Enhanced MLR                      Station / Stop["MTA Subway Complex 141"]  main effect                False    -0.625197    0.760495    -0.822093 4.110501e-01     -2.115979      0.865584
Enhanced MLR                      Station / Stop["MTA Subway Complex 143"]  main effect                False    -1.282277    0.646237    -1.984222 4.726726e-02     -2.549081     -0.015473
Enhanced MLR                      Station / Stop["MTA Subway Complex 144"]  main effect                False    -1.333559    0.640526    -2.081974 3.737843e-02     -2.589168     -0.077949
Enhanced MLR                      Station / Stop["MTA Subway Complex 145"]  main effect                False    -1.489350    0.654584    -2.275261 2.291816e-02     -2.772517     -0.206183
Enhanced MLR                      Station / Stop["MTA Subway Complex 146"]  main effect                False    -0.923253    0.634200    -1.455774 1.454967e-01     -2.166462      0.319957
Enhanced MLR                      Station / Stop["MTA Subway Complex 147"]  main effect                False    -1.074053    0.640197    -1.677692 9.344859e-02     -2.329017      0.180911
Enhanced MLR                      Station / Stop["MTA Subway Complex 149"]  main effect                False    -0.903829    0.681106    -1.327002 1.845481e-01     -2.238987      0.431328
Enhanced MLR                      Station / Stop["MTA Subway Complex 150"]  main effect                False    -1.932783    0.625033    -3.092292 1.993421e-03     -3.158021     -0.707545
Enhanced MLR                      Station / Stop["MTA Subway Complex 151"]  main effect                False     3.508403    0.724110     4.845125 1.290548e-06      2.088946      4.927860
Enhanced MLR                      Station / Stop["MTA Subway Complex 152"]  main effect                False    -0.355923    0.654374    -0.543913 5.865172e-01     -1.638679      0.926833
Enhanced MLR                      Station / Stop["MTA Subway Complex 153"]  main effect                False     3.721878    0.612322     6.078303 1.273657e-09      2.521557      4.922199
Enhanced MLR                      Station / Stop["MTA Subway Complex 154"]  main effect                False    -0.128349    0.634624    -0.202244 8.397314e-01     -1.372388      1.115691
Enhanced MLR                      Station / Stop["MTA Subway Complex 155"]  main effect                False    -0.301623    0.670865    -0.449604 6.530091e-01     -1.616705      1.013458
Enhanced MLR                      Station / Stop["MTA Subway Complex 156"]  main effect                False    -0.109705    0.616231    -0.178026 8.587076e-01     -1.317689      1.098279
Enhanced MLR                      Station / Stop["MTA Subway Complex 157"]  main effect                False     0.106977    0.624814     0.171213 8.640606e-01     -1.117834      1.331787
Enhanced MLR                      Station / Stop["MTA Subway Complex 158"]  main effect                False     0.946190    0.634504     1.491228 1.359435e-01     -0.297614      2.189995
Enhanced MLR                      Station / Stop["MTA Subway Complex 159"]  main effect                False     0.686233    0.629687     1.089800 2.758361e-01     -0.548129      1.920595
Enhanced MLR                       Station / Stop["MTA Subway Complex 16"]  main effect                False     1.786486    0.612036     2.918924 3.522793e-03      0.586726      2.986247
Enhanced MLR                      Station / Stop["MTA Subway Complex 160"]  main effect                False     0.575593    0.641391     0.897413 3.695272e-01     -0.681712      1.832897
Enhanced MLR                      Station / Stop["MTA Subway Complex 162"]  main effect                False     2.195547    0.672034     3.267018 1.091724e-03      0.878173      3.512921
Enhanced MLR                      Station / Stop["MTA Subway Complex 164"]  main effect                False     2.883024    0.652922     4.415575 1.021454e-05      1.603116      4.162932
Enhanced MLR                      Station / Stop["MTA Subway Complex 165"]  main effect                False     1.121261    0.641275     1.748487 8.042045e-02     -0.135817      2.378340
Enhanced MLR                      Station / Stop["MTA Subway Complex 167"]  main effect                False     4.536657    0.643233     7.052901 1.907408e-12      3.275742      5.797572
Enhanced MLR                      Station / Stop["MTA Subway Complex 168"]  main effect                False     1.239511    0.655099     1.892097 5.851625e-02     -0.044665      2.523687
Enhanced MLR                      Station / Stop["MTA Subway Complex 169"]  main effect                False     2.784521    0.632813     4.400227 1.096240e-05      1.544031      4.025010
Enhanced MLR                       Station / Stop["MTA Subway Complex 17"]  main effect                False     2.168041    0.662939     3.270349 1.078963e-03      0.868497      3.467585
Enhanced MLR                      Station / Stop["MTA Subway Complex 173"]  main effect                False     1.597916    0.681445     2.344895 1.905822e-02      0.262095      2.933737
Enhanced MLR                      Station / Stop["MTA Subway Complex 175"]  main effect                False     2.419090    0.623076     3.882497 1.042711e-04      1.197688      3.640492
Enhanced MLR                      Station / Stop["MTA Subway Complex 176"]  main effect                False    -1.255407    0.641715    -1.956330 5.046311e-02     -2.513347      0.002534
Enhanced MLR                      Station / Stop["MTA Subway Complex 177"]  main effect                False    -0.925930    0.616180    -1.502695 1.329595e-01     -2.133814      0.281954
Enhanced MLR                      Station / Stop["MTA Subway Complex 179"]  main effect                False     1.030696    0.611979     1.684201 9.218427e-02     -0.168954      2.230346
Enhanced MLR                      Station / Stop["MTA Subway Complex 180"]  main effect                False    -1.108030    0.681107    -1.626807 1.038197e-01     -2.443189      0.227129
Enhanced MLR                      Station / Stop["MTA Subway Complex 181"]  main effect                False     0.738471    0.640335     1.153257 2.488415e-01     -0.516764      1.993706
Enhanced MLR                      Station / Stop["MTA Subway Complex 182"]  main effect                False    -1.325882    0.653996    -2.027354 4.266129e-02     -2.607897     -0.043867
Enhanced MLR                      Station / Stop["MTA Subway Complex 183"]  main effect                False    -1.128105    0.640591    -1.761037 7.827260e-02     -2.383842      0.127632
Enhanced MLR                      Station / Stop["MTA Subway Complex 185"]  main effect                False    -1.522891    0.682217    -2.232268 2.562645e-02     -2.860226     -0.185556
Enhanced MLR                      Station / Stop["MTA Subway Complex 186"]  main effect                False    -0.858378    0.636197    -1.349233 1.773024e-01     -2.105500      0.388745
Enhanced MLR                      Station / Stop["MTA Subway Complex 187"]  main effect                False    -1.290539    0.620894    -2.078519 3.769525e-02     -2.507663     -0.073415
Enhanced MLR                      Station / Stop["MTA Subway Complex 188"]  main effect                False     0.386911    0.663456     0.583174 5.597934e-01     -0.913648      1.687470
Enhanced MLR                      Station / Stop["MTA Subway Complex 189"]  main effect                False    -1.020295    0.611419    -1.668732 9.521202e-02     -2.218846      0.178257
Enhanced MLR                      Station / Stop["MTA Subway Complex 190"]  main effect                False    -1.295237    0.654051    -1.980330 4.770265e-02     -2.577359     -0.013115
Enhanced MLR                      Station / Stop["MTA Subway Complex 191"]  main effect                False    -1.934109    0.635610    -3.042918 2.351022e-03     -3.180082     -0.688137
Enhanced MLR                      Station / Stop["MTA Subway Complex 192"]  main effect                False    -1.742172    0.646577    -2.694456 7.065965e-03     -3.009643     -0.474702
Enhanced MLR                      Station / Stop["MTA Subway Complex 193"]  main effect                False     0.531257    0.654980     0.811104 4.173317e-01     -0.752686      1.815200
Enhanced MLR                      Station / Stop["MTA Subway Complex 194"]  main effect                False     0.860069    0.642460     1.338712 1.807049e-01     -0.399332      2.119470
Enhanced MLR                      Station / Stop["MTA Subway Complex 195"]  main effect                False     1.261769    0.648667     1.945173 5.179123e-02     -0.009798      2.533337
Enhanced MLR                      Station / Stop["MTA Subway Complex 196"]  main effect                False     0.660283    0.684824     0.964166 3.349937e-01     -0.682161      2.002728
Enhanced MLR                      Station / Stop["MTA Subway Complex 197"]  main effect                False     0.833003    0.617445     1.349112 1.773413e-01     -0.377361      2.043367
Enhanced MLR                      Station / Stop["MTA Subway Complex 198"]  main effect                False     1.683580    0.630168     2.671636 7.564455e-03      0.448275      2.918886
Enhanced MLR                      Station / Stop["MTA Subway Complex 199"]  main effect                False     2.552687    0.664326     3.842519 1.227765e-04      1.250422      3.854951
Enhanced MLR                        Station / Stop["MTA Subway Complex 2"]  main effect                False     0.185765    0.704973     0.263506 7.921677e-01     -1.196179      1.567709
Enhanced MLR                       Station / Stop["MTA Subway Complex 20"]  main effect                False     0.369865    0.654992     0.564686 5.723041e-01     -0.914102      1.653831
Enhanced MLR                      Station / Stop["MTA Subway Complex 200"]  main effect                False     0.886658    0.657943     1.347620 1.778209e-01     -0.403094      2.176410
Enhanced MLR                      Station / Stop["MTA Subway Complex 201"]  main effect                False     0.944944    0.724081     1.305026 1.919236e-01     -0.474455      2.364344
Enhanced MLR                      Station / Stop["MTA Subway Complex 202"]  main effect                False     0.406332    0.859108     0.472969 6.362488e-01     -1.277760      2.090423
Enhanced MLR                      Station / Stop["MTA Subway Complex 203"]  main effect                False     1.307357    0.708321     1.845713 6.497308e-02     -0.081149      2.695863
Enhanced MLR                      Station / Stop["MTA Subway Complex 204"]  main effect                False     0.986037    0.648501     1.520486 1.284307e-01     -0.285206      2.257280
Enhanced MLR                      Station / Stop["MTA Subway Complex 205"]  main effect                False     1.542501    0.673768     2.289364 2.208568e-02      0.221728      2.863275
Enhanced MLR                      Station / Stop["MTA Subway Complex 206"]  main effect                False     0.220111    0.721852     0.304926 7.604312e-01     -1.194920      1.635142
Enhanced MLR                      Station / Stop["MTA Subway Complex 207"]  main effect                False     0.861184    0.722554     1.191861 2.333533e-01     -0.555223      2.277591
Enhanced MLR                      Station / Stop["MTA Subway Complex 208"]  main effect                False     0.825834    0.695152     1.187991 2.348744e-01     -0.536857      2.188525
Enhanced MLR                      Station / Stop["MTA Subway Complex 209"]  main effect                False     0.799122    0.663871     1.203730 2.287316e-01     -0.502250      2.100494
Enhanced MLR                      Station / Stop["MTA Subway Complex 210"]  main effect                False     1.472622    0.623687     2.361157 1.824328e-02      0.250023      2.695221
Enhanced MLR                      Station / Stop["MTA Subway Complex 211"]  main effect                False     0.705889    0.693058     1.018514 3.084662e-01     -0.652697      2.064475
Enhanced MLR                      Station / Stop["MTA Subway Complex 212"]  main effect                False    -0.417292    0.624777    -0.667905 5.042144e-01     -1.642028      0.807444
Enhanced MLR                      Station / Stop["MTA Subway Complex 213"]  main effect                False     0.416261    0.624160     0.666913 5.048480e-01     -0.807267      1.639788
Enhanced MLR                      Station / Stop["MTA Subway Complex 214"]  main effect                False    -0.265442    0.635099    -0.417954 6.759928e-01     -1.510413      0.979529
Enhanced MLR                      Station / Stop["MTA Subway Complex 215"]  main effect                False     0.560998    0.584958     0.959039 3.375698e-01     -0.585683      1.707679
Enhanced MLR                      Station / Stop["MTA Subway Complex 216"]  main effect                False     0.144641    0.630212     0.229511 8.184779e-01     -1.090750      1.380032
Enhanced MLR                      Station / Stop["MTA Subway Complex 217"]  main effect                False    -0.256734    0.671446    -0.382360 7.022049e-01     -1.572955      1.059487
Enhanced MLR                      Station / Stop["MTA Subway Complex 218"]  main effect                False    -0.018097    0.619559    -0.029210 9.766979e-01     -1.232605      1.196410
Enhanced MLR                       Station / Stop["MTA Subway Complex 22"]  main effect                False     0.285761    0.620937     0.460210 6.453787e-01     -0.931448      1.502971
Enhanced MLR                      Station / Stop["MTA Subway Complex 220"]  main effect                False    -0.398765    0.613363    -0.650128 5.156295e-01     -1.601128      0.803598
Enhanced MLR                      Station / Stop["MTA Subway Complex 221"]  main effect                False    -0.942063    0.615355    -1.530928 1.258291e-01     -2.148329      0.264203
Enhanced MLR                      Station / Stop["MTA Subway Complex 222"]  main effect                False    -0.772736    0.640119    -1.207176 2.274023e-01     -2.027547      0.482075
Enhanced MLR                      Station / Stop["MTA Subway Complex 223"]  main effect                False     1.915357    0.613866     3.120154 1.814379e-03      0.712008      3.118705
Enhanced MLR                      Station / Stop["MTA Subway Complex 224"]  main effect                False    -0.020957    0.617139    -0.033959 9.729110e-01     -1.230722      1.188808
Enhanced MLR                      Station / Stop["MTA Subway Complex 225"]  main effect                False     3.622087    0.640512     5.654984 1.615513e-08      2.366504      4.877669
Enhanced MLR                      Station / Stop["MTA Subway Complex 228"]  main effect                False     1.341344    0.616241     2.176654 2.953726e-02      0.133340      2.549348
Enhanced MLR                      Station / Stop["MTA Subway Complex 231"]  main effect                False     0.370127    0.612983     0.603813 5.459858e-01     -0.831490      1.571745
Enhanced MLR                      Station / Stop["MTA Subway Complex 232"]  main effect                False     0.210240    0.623855     0.337001 7.361254e-01     -1.012689      1.433169
Enhanced MLR                      Station / Stop["MTA Subway Complex 234"]  main effect                False    -0.641084    0.691720    -0.926797 3.540617e-01     -1.997048      0.714880
Enhanced MLR                      Station / Stop["MTA Subway Complex 235"]  main effect                False     0.122415    0.625853     0.195598 8.449303e-01     -1.104431      1.349261
Enhanced MLR                      Station / Stop["MTA Subway Complex 236"]  main effect                False     1.232907    0.641442     1.922085 5.463268e-02     -0.024499      2.490312
Enhanced MLR                      Station / Stop["MTA Subway Complex 237"]  main effect                False     1.239641    0.662590     1.870902 6.139726e-02     -0.059219      2.538501
Enhanced MLR                      Station / Stop["MTA Subway Complex 238"]  main effect                False     0.680520    0.649607     1.047586 2.948628e-01     -0.592891      1.953930
Enhanced MLR                      Station / Stop["MTA Subway Complex 240"]  main effect                False     0.997160    0.620544     1.606911 1.081156e-01     -0.219280      2.213599
Enhanced MLR                      Station / Stop["MTA Subway Complex 241"]  main effect                False     1.096375    0.595149     1.842185 6.548728e-02     -0.070283      2.263032
Enhanced MLR                      Station / Stop["MTA Subway Complex 242"]  main effect                False     0.469775    0.594989     0.789552 4.298140e-01     -0.696569      1.636118
Enhanced MLR                      Station / Stop["MTA Subway Complex 243"]  main effect                False     1.022270    0.655643     1.559187 1.189940e-01     -0.262972      2.307512
Enhanced MLR                      Station / Stop["MTA Subway Complex 244"]  main effect                False    -0.812056    0.629581    -1.289836 1.971471e-01     -2.046210      0.422098
Enhanced MLR                      Station / Stop["MTA Subway Complex 245"]  main effect                False    -1.519068    0.630424    -2.409598 1.599390e-02     -2.754875     -0.283262
Enhanced MLR                      Station / Stop["MTA Subway Complex 246"]  main effect                False    -1.140187    0.682782    -1.669914 9.497789e-02     -2.478629      0.198256
Enhanced MLR                      Station / Stop["MTA Subway Complex 247"]  main effect                False    -1.270432    0.682581    -1.861218 6.275223e-02     -2.608482      0.067617
Enhanced MLR                      Station / Stop["MTA Subway Complex 248"]  main effect                False    -1.677944    0.641416    -2.615998 8.914421e-03     -2.935299     -0.420589
Enhanced MLR                      Station / Stop["MTA Subway Complex 249"]  main effect                False    -1.094869    0.641748    -1.706074 8.803549e-02     -2.352872      0.163135
Enhanced MLR                      Station / Stop["MTA Subway Complex 250"]  main effect                False    -0.970588    0.642567    -1.510484 1.309618e-01     -2.230199      0.289023
Enhanced MLR                      Station / Stop["MTA Subway Complex 251"]  main effect                False    -1.126273    0.626149    -1.798730 7.210138e-02     -2.353700      0.101154
Enhanced MLR                      Station / Stop["MTA Subway Complex 252"]  main effect                False    -1.051993    0.603136    -1.744206 8.116384e-02     -2.234308      0.130321
Enhanced MLR                      Station / Stop["MTA Subway Complex 253"]  main effect                False    -1.054994    0.606355    -1.739894 8.191837e-02     -2.243619      0.133631
Enhanced MLR                      Station / Stop["MTA Subway Complex 254"]  main effect                False     0.075789    0.646444     0.117239 9.066735e-01     -1.191422      1.343000
Enhanced MLR                      Station / Stop["MTA Subway Complex 255"]  main effect                False    -1.092992    0.705478    -1.549293 1.213532e-01     -2.475924      0.289941
Enhanced MLR                      Station / Stop["MTA Subway Complex 256"]  main effect                False    -1.348705    0.615552    -2.191048 2.847877e-02     -2.555359     -0.142051
Enhanced MLR                      Station / Stop["MTA Subway Complex 257"]  main effect                False    -1.470576    0.602322    -2.441512 1.464871e-02     -2.651294     -0.289858
Enhanced MLR                      Station / Stop["MTA Subway Complex 258"]  main effect                False     0.222806    0.663643     0.335732 7.370824e-01     -1.078119      1.523731
Enhanced MLR                      Station / Stop["MTA Subway Complex 259"]  main effect                False     1.678560    0.642060     2.614333 8.957932e-03      0.419943      2.937177
Enhanced MLR                       Station / Stop["MTA Subway Complex 26"]  main effect                False     4.519350    0.707554     6.387290 1.788608e-10      3.132348      5.906352
Enhanced MLR                      Station / Stop["MTA Subway Complex 260"]  main effect                False     0.228167    0.672590     0.339236 7.344417e-01     -1.090298      1.546631
Enhanced MLR                      Station / Stop["MTA Subway Complex 261"]  main effect                False     2.851702    0.665173     4.287161 1.832219e-05      1.547779      4.155626
Enhanced MLR                      Station / Stop["MTA Subway Complex 262"]  main effect                False     1.180605    0.609180     1.938023 5.265760e-02     -0.013557      2.374767
Enhanced MLR                      Station / Stop["MTA Subway Complex 263"]  main effect                False     1.460790    0.604570     2.416246 1.570504e-02      0.275664      2.645916
Enhanced MLR                      Station / Stop["MTA Subway Complex 264"]  main effect                False     1.730269    0.646333     2.677053 7.443336e-03      0.463276      2.997262
Enhanced MLR                      Station / Stop["MTA Subway Complex 265"]  main effect                False     1.758186    0.628694     2.796570 5.177892e-03      0.525771      2.990600
Enhanced MLR                      Station / Stop["MTA Subway Complex 266"]  main effect                False     1.043367    0.629342     1.657870 9.738520e-02     -0.190318      2.277053
Enhanced MLR                      Station / Stop["MTA Subway Complex 268"]  main effect                False     0.522261    0.672187     0.776957 4.372084e-01     -0.795414      1.839935
Enhanced MLR                      Station / Stop["MTA Subway Complex 269"]  main effect                False     0.588282    0.681530     0.863178 3.880671e-01     -0.747707      1.924271
Enhanced MLR                      Station / Stop["MTA Subway Complex 270"]  main effect                False     1.110940    0.640728     1.733872 8.298165e-02     -0.145065      2.366945
Enhanced MLR                      Station / Stop["MTA Subway Complex 271"]  main effect                False     1.392518    0.671061     2.075100 3.801106e-02      0.077052      2.707983
Enhanced MLR                      Station / Stop["MTA Subway Complex 272"]  main effect                False     0.745160    0.625741     1.190845 2.337518e-01     -0.481466      1.971787
Enhanced MLR                      Station / Stop["MTA Subway Complex 273"]  main effect                False     2.150540    0.650666     3.305137 9.537275e-04      0.875054      3.426027
Enhanced MLR                      Station / Stop["MTA Subway Complex 276"]  main effect                False     1.138693    0.636592     1.788734 7.369782e-02     -0.109204      2.386589
Enhanced MLR                      Station / Stop["MTA Subway Complex 277"]  main effect                False     2.550878    0.674183     3.783655 1.557371e-04      1.229291      3.872465
Enhanced MLR                      Station / Stop["MTA Subway Complex 278"]  main effect                False     2.176184    0.624749     3.483295 4.980900e-04      0.951503      3.400866
Enhanced MLR                      Station / Stop["MTA Subway Complex 279"]  main effect                False     1.222781    0.627038     1.950090 5.120242e-02     -0.006389      2.451951
Enhanced MLR                       Station / Stop["MTA Subway Complex 28"]  main effect                False     1.123906    0.640350     1.755144 7.927517e-02     -0.131357      2.379169
Enhanced MLR                      Station / Stop["MTA Subway Complex 280"]  main effect                False    -1.237542    0.654652    -1.890380 5.874545e-02     -2.520842      0.045759
Enhanced MLR                      Station / Stop["MTA Subway Complex 282"]  main effect                False    -1.387547    0.625445    -2.218495 2.655073e-02     -2.613594     -0.161500
Enhanced MLR                      Station / Stop["MTA Subway Complex 283"]  main effect                False    -1.005838    0.634822    -1.584441 1.131353e-01     -2.250267      0.238590
Enhanced MLR                      Station / Stop["MTA Subway Complex 284"]  main effect                False    -1.028457    0.590424    -1.741897 8.156727e-02     -2.185852      0.128938
Enhanced MLR                      Station / Stop["MTA Subway Complex 286"]  main effect                False    -1.457960    0.647095    -2.253084 2.428244e-02     -2.726446     -0.189473
Enhanced MLR                      Station / Stop["MTA Subway Complex 287"]  main effect                False    -2.251056    0.655041    -3.436514 5.924289e-04     -3.535118     -0.966994
Enhanced MLR                      Station / Stop["MTA Subway Complex 288"]  main effect                False    -1.680023    0.624892    -2.688502 7.193097e-03     -2.904985     -0.455061
Enhanced MLR                      Station / Stop["MTA Subway Complex 289"]  main effect                False    -1.802743    0.628814    -2.866892 4.156712e-03     -3.035395     -0.570092
Enhanced MLR                      Station / Stop["MTA Subway Complex 290"]  main effect                False    -0.838144    0.629752    -1.330913 1.832580e-01     -2.072633      0.396344
Enhanced MLR                      Station / Stop["MTA Subway Complex 291"]  main effect                False    -0.940017    0.612195    -1.535485 1.247067e-01     -2.140090      0.260056
Enhanced MLR                      Station / Stop["MTA Subway Complex 292"]  main effect                False    -0.803512    0.629502    -1.276425 2.018446e-01     -2.037512      0.430487
Enhanced MLR                      Station / Stop["MTA Subway Complex 293"]  main effect                False    -0.883344    0.692045    -1.276425 2.018446e-01     -2.239945      0.473257
Enhanced MLR                      Station / Stop["MTA Subway Complex 294"]  main effect                False    -2.015321    0.671937    -2.999269 2.715110e-03     -3.332505     -0.698137
Enhanced MLR                      Station / Stop["MTA Subway Complex 295"]  main effect                False    -2.178518    0.611416    -3.563069 3.688064e-04     -3.377063     -0.979972
Enhanced MLR                      Station / Stop["MTA Subway Complex 296"]  main effect                False    -2.106225    0.620541    -3.394177 6.918961e-04     -3.322658     -0.889793
Enhanced MLR                      Station / Stop["MTA Subway Complex 297"]  main effect                False    -2.280161    0.693739    -3.286770 1.018066e-03     -3.640082     -0.920239
Enhanced MLR                      Station / Stop["MTA Subway Complex 298"]  main effect                False    -2.873239    0.738807    -3.889027 1.015106e-04     -4.321505     -1.424972
Enhanced MLR                      Station / Stop["MTA Subway Complex 299"]  main effect                False    -1.816947    0.647160    -2.807572 5.004467e-03     -3.085561     -0.548334
Enhanced MLR                        Station / Stop["MTA Subway Complex 3"]  main effect                False     0.355316    0.737522     0.481770 6.299832e-01     -1.090432      1.801063
Enhanced MLR                       Station / Stop["MTA Subway Complex 30"]  main effect                False    -0.147930    0.619973    -0.238606 8.114172e-01     -1.363249      1.067390
Enhanced MLR                      Station / Stop["MTA Subway Complex 300"]  main effect                False    -2.060973    0.647060    -3.185136 1.452745e-03     -3.329390     -0.792556
Enhanced MLR                      Station / Stop["MTA Subway Complex 301"]  main effect                False    -1.916036    0.661946    -2.894551 3.807898e-03     -3.213634     -0.618438
Enhanced MLR                      Station / Stop["MTA Subway Complex 303"]  main effect                False    -1.893911    0.629237    -3.009852 2.622384e-03     -3.127392     -0.660431
Enhanced MLR                      Station / Stop["MTA Subway Complex 304"]  main effect                False    -1.526933    0.705153    -2.165391 3.038897e-02     -2.909230     -0.144636
Enhanced MLR                      Station / Stop["MTA Subway Complex 305"]  main effect                False    -1.206339    0.619044    -1.948711 5.136689e-02     -2.419838      0.007160
Enhanced MLR                      Station / Stop["MTA Subway Complex 306"]  main effect                False    -1.888236    0.692566    -2.726434 6.417053e-03     -3.245858     -0.530613
Enhanced MLR                      Station / Stop["MTA Subway Complex 307"]  main effect                False    -1.022357    0.672151    -1.521021 1.282964e-01     -2.339961      0.295247
Enhanced MLR                      Station / Stop["MTA Subway Complex 308"]  main effect                False    -1.173134    0.646042    -1.815878 6.942873e-02     -2.439556      0.093289
Enhanced MLR                      Station / Stop["MTA Subway Complex 309"]  main effect                False    -1.394255    0.634089    -2.198833 2.792000e-02     -2.637246     -0.151265
Enhanced MLR                       Station / Stop["MTA Subway Complex 31"]  main effect                False     1.021423    0.642255     1.590369 1.117934e-01     -0.237576      2.280423
Enhanced MLR                      Station / Stop["MTA Subway Complex 310"]  main effect                False     3.518473    0.632006     5.567149 2.678285e-08      2.279565      4.757381
Enhanced MLR                      Station / Stop["MTA Subway Complex 311"]  main effect                False    -0.424226    0.624255    -0.679572 4.967963e-01     -1.647940      0.799487
Enhanced MLR                      Station / Stop["MTA Subway Complex 312"]  main effect                False    -0.330089    0.635401    -0.519496 6.034298e-01     -1.575652      0.915475
Enhanced MLR                      Station / Stop["MTA Subway Complex 313"]  main effect                False     3.617361    0.628892     5.751960 9.165920e-09      2.384558      4.850163
Enhanced MLR                      Station / Stop["MTA Subway Complex 314"]  main effect                False    -0.445573    0.630506    -0.706690 4.797809e-01     -1.681541      0.790396
Enhanced MLR                      Station / Stop["MTA Subway Complex 316"]  main effect                False    -0.510575    0.655696    -0.778676 4.361948e-01     -1.795922      0.774772
Enhanced MLR                      Station / Stop["MTA Subway Complex 318"]  main effect                False     4.106394    0.630254     6.515460 7.712054e-11      2.870921      5.341867
Enhanced MLR                      Station / Stop["MTA Subway Complex 319"]  main effect                False    -1.315122    0.662531    -1.984998 4.718080e-02     -2.613867     -0.016378
Enhanced MLR                       Station / Stop["MTA Subway Complex 32"]  main effect                False     3.027819    0.649617     4.660931 3.201831e-06      1.754390      4.301249
Enhanced MLR                      Station / Stop["MTA Subway Complex 320"]  main effect                False    -0.201827    0.630173    -0.320272 7.487710e-01     -1.437141      1.033487
Enhanced MLR                      Station / Stop["MTA Subway Complex 321"]  main effect                False    -1.496964    0.671647    -2.228796 2.585681e-02     -2.813579     -0.180349
Enhanced MLR                      Station / Stop["MTA Subway Complex 323"]  main effect                False     0.589174    0.636952     0.924990 3.550008e-01     -0.659429      1.837776
Enhanced MLR                      Station / Stop["MTA Subway Complex 324"]  main effect                False    -0.453007    0.620656    -0.729884 4.654836e-01     -1.669666      0.763652
Enhanced MLR                      Station / Stop["MTA Subway Complex 325"]  main effect                False    -2.253369    0.641315    -3.513668 4.445528e-04     -3.510525     -0.996212
Enhanced MLR                      Station / Stop["MTA Subway Complex 326"]  main effect                False    -1.551083    0.654861    -2.368568 1.788211e-02     -2.834793     -0.267373
Enhanced MLR                      Station / Stop["MTA Subway Complex 327"]  main effect                False     3.068108    0.669180     4.584878 4.615651e-06      1.756329      4.379887
Enhanced MLR                      Station / Stop["MTA Subway Complex 328"]  main effect                False    -1.764856    0.619797    -2.847472 4.418692e-03     -2.979831     -0.549880
Enhanced MLR                      Station / Stop["MTA Subway Complex 329"]  main effect                False    -1.842392    0.671476    -2.743795 6.087681e-03     -3.158671     -0.526113
Enhanced MLR                       Station / Stop["MTA Subway Complex 33"]  main effect                False    -0.264094    0.628328    -0.420313 6.742688e-01     -1.495792      0.967603
Enhanced MLR                      Station / Stop["MTA Subway Complex 333"]  main effect                False     0.782134    0.629930     1.241621 2.144150e-01     -0.452704      2.016972
Enhanced MLR                      Station / Stop["MTA Subway Complex 334"]  main effect                False     0.435252    0.672059     0.647640 5.172373e-01     -0.882170      1.752675
Enhanced MLR                      Station / Stop["MTA Subway Complex 336"]  main effect                False    -0.051729    0.647971    -0.079832 9.363727e-01     -1.321932      1.218474
Enhanced MLR                      Station / Stop["MTA Subway Complex 337"]  main effect                False     2.949078    0.645164     4.571052 4.930044e-06      1.684377      4.213779
Enhanced MLR                      Station / Stop["MTA Subway Complex 339"]  main effect                False     0.965848    0.626404     1.541894 1.231412e-01     -0.262077      2.193774
Enhanced MLR                       Station / Stop["MTA Subway Complex 34"]  main effect                False    -0.436383    0.647253    -0.674208 5.001998e-01     -1.705180      0.832413
Enhanced MLR                      Station / Stop["MTA Subway Complex 340"]  main effect                False     1.301764    0.636318     2.045775 4.081312e-02      0.054403      2.549124
Enhanced MLR                      Station / Stop["MTA Subway Complex 341"]  main effect                False     1.707909    0.649036     2.631456 8.519269e-03      0.435618      2.980200
Enhanced MLR                      Station / Stop["MTA Subway Complex 343"]  main effect                False    -1.441224    0.635234    -2.268809 2.330805e-02     -2.686460     -0.195989
Enhanced MLR                      Station / Stop["MTA Subway Complex 344"]  main effect                False    -1.488390    0.661968    -2.248431 2.457742e-02     -2.786033     -0.190748
Enhanced MLR                      Station / Stop["MTA Subway Complex 345"]  main effect                False     1.577448    0.612056     2.577295 9.976484e-03      0.377649      2.777248
Enhanced MLR                      Station / Stop["MTA Subway Complex 346"]  main effect                False    -0.949371    0.611191    -1.553314 1.203902e-01     -2.147475      0.248733
Enhanced MLR                      Station / Stop["MTA Subway Complex 347"]  main effect                False    -0.787124    0.630561    -1.248291 2.119631e-01     -2.023198      0.448951
Enhanced MLR                      Station / Stop["MTA Subway Complex 348"]  main effect                False    -0.440900    0.654591    -0.673550 5.006178e-01     -1.724081      0.842281
Enhanced MLR                      Station / Stop["MTA Subway Complex 349"]  main effect                False    -0.982510    0.630260    -1.558895 1.190631e-01     -2.217996      0.252976
Enhanced MLR                       Station / Stop["MTA Subway Complex 35"]  main effect                False     0.978646    0.653777     1.496911 1.344581e-01     -0.302939      2.260231
Enhanced MLR                      Station / Stop["MTA Subway Complex 350"]  main effect                False    -0.907375    0.625411    -1.450845 1.468645e-01     -2.133355      0.318605
Enhanced MLR                      Station / Stop["MTA Subway Complex 351"]  main effect                False    -0.880629    0.635732    -1.385220 1.660262e-01     -2.126841      0.365583
Enhanced MLR                      Station / Stop["MTA Subway Complex 352"]  main effect                False    -0.474358    0.662889    -0.715592 4.742654e-01     -1.773806      0.825089
Enhanced MLR                      Station / Stop["MTA Subway Complex 353"]  main effect                False    -0.236344    0.672289    -0.351551 7.251850e-01     -1.554216      1.081529
Enhanced MLR                      Station / Stop["MTA Subway Complex 354"]  main effect                False     0.841576    0.648081     1.298565 1.941328e-01     -0.428844      2.111995
Enhanced MLR                      Station / Stop["MTA Subway Complex 355"]  main effect                False     0.113455    0.662774     0.171182 8.640852e-01     -1.185767      1.412677
Enhanced MLR                      Station / Stop["MTA Subway Complex 356"]  main effect                False    -0.075976    0.615975    -0.123342 9.018393e-01     -1.283459      1.131507
Enhanced MLR                      Station / Stop["MTA Subway Complex 357"]  main effect                False    -0.751776    0.625401    -1.202070 2.293741e-01     -1.977736      0.474184
Enhanced MLR                      Station / Stop["MTA Subway Complex 358"]  main effect                False    -0.000499    0.647584    -0.000770 9.993858e-01     -1.269943      1.268946
Enhanced MLR                      Station / Stop["MTA Subway Complex 359"]  main effect                False     0.634312    0.691395     0.917438 3.589427e-01     -0.721015      1.989638
Enhanced MLR                       Station / Stop["MTA Subway Complex 36"]  main effect                False    -0.859206    0.607765    -1.413715 1.574868e-01     -2.050594      0.332182
Enhanced MLR                      Station / Stop["MTA Subway Complex 360"]  main effect                False    -1.518803    0.662646    -2.292029 2.193135e-02     -2.817773     -0.219833
Enhanced MLR                      Station / Stop["MTA Subway Complex 361"]  main effect                False    -2.013170    0.655613    -3.070670 2.143384e-03     -3.298353     -0.727987
Enhanced MLR                      Station / Stop["MTA Subway Complex 362"]  main effect                False    -1.623426    0.648260    -2.504282 1.229095e-02     -2.894196     -0.352656
Enhanced MLR                      Station / Stop["MTA Subway Complex 363"]  main effect                False    -2.041471    0.647422    -3.153229 1.621077e-03     -3.310599     -0.772343
Enhanced MLR                      Station / Stop["MTA Subway Complex 364"]  main effect                False    -1.727362    0.641379    -2.693202 7.092580e-03     -2.984642     -0.470081
Enhanced MLR                      Station / Stop["MTA Subway Complex 365"]  main effect                False    -1.513673    0.653743    -2.315396 2.061797e-02     -2.795190     -0.232155
Enhanced MLR                      Station / Stop["MTA Subway Complex 366"]  main effect                False    -0.735647    0.629248    -1.169088 2.424049e-01     -1.969149      0.497855
Enhanced MLR                      Station / Stop["MTA Subway Complex 367"]  main effect                False    -1.841873    0.630083    -2.923224 3.474563e-03     -3.077010     -0.606735
Enhanced MLR                      Station / Stop["MTA Subway Complex 368"]  main effect                False    -0.803936    0.653802    -1.229632 2.188733e-01     -2.085569      0.477698
Enhanced MLR                      Station / Stop["MTA Subway Complex 369"]  main effect                False    -2.065897    0.640493    -3.225480 1.262974e-03     -3.321441     -0.810353
Enhanced MLR                       Station / Stop["MTA Subway Complex 37"]  main effect                False    -1.571847    0.634889    -2.475784 1.331616e-02     -2.816405     -0.327289
Enhanced MLR                      Station / Stop["MTA Subway Complex 370"]  main effect                False    -1.347782    0.648140    -2.079461 3.760871e-02     -2.618317     -0.077247
Enhanced MLR                      Station / Stop["MTA Subway Complex 371"]  main effect                False    -0.357736    0.653346    -0.547545 5.840206e-01     -1.638476      0.923004
Enhanced MLR                      Station / Stop["MTA Subway Complex 372"]  main effect                False    -1.336262    0.738874    -1.808510 7.056697e-02     -2.784661      0.112138
Enhanced MLR                      Station / Stop["MTA Subway Complex 373"]  main effect                False    -0.792815    0.681694    -1.163008 2.448631e-01     -2.129125      0.543494
Enhanced MLR                      Station / Stop["MTA Subway Complex 374"]  main effect                False    -1.764765    0.641740    -2.749970 5.974259e-03     -3.022754     -0.506777
Enhanced MLR                      Station / Stop["MTA Subway Complex 375"]  main effect                False    -1.602956    0.655328    -2.446035 1.446636e-02     -2.887581     -0.318330
Enhanced MLR                      Station / Stop["MTA Subway Complex 376"]  main effect                False    -1.164839    0.629473    -1.850500 6.428058e-02     -2.398780      0.069103
Enhanced MLR                      Station / Stop["MTA Subway Complex 377"]  main effect                False    -0.409320    0.662321    -0.618008 5.365884e-01     -1.707652      0.889013
Enhanced MLR                      Station / Stop["MTA Subway Complex 378"]  main effect                False    -1.546960    0.692005    -2.235475 2.541529e-02     -2.903482     -0.190438
Enhanced MLR                      Station / Stop["MTA Subway Complex 379"]  main effect                False    -1.089281    0.653694    -1.666347 9.568591e-02     -2.370703      0.192141
Enhanced MLR                       Station / Stop["MTA Subway Complex 38"]  main effect                False    -0.535905    0.628532    -0.852630 3.938918e-01     -1.768001      0.696192
Enhanced MLR                      Station / Stop["MTA Subway Complex 380"]  main effect                False    -1.937775    0.662559    -2.924682 3.458339e-03     -3.236576     -0.638975
Enhanced MLR                      Station / Stop["MTA Subway Complex 381"]  main effect                False    -0.678136    0.680856    -0.996004 3.192799e-01     -2.012803      0.656532
Enhanced MLR                      Station / Stop["MTA Subway Complex 382"]  main effect                False    -1.617442    0.661070    -2.446704 1.443956e-02     -2.913323     -0.321561
Enhanced MLR                      Station / Stop["MTA Subway Complex 383"]  main effect                False    -1.411550    0.662304    -2.131273 3.309883e-02     -2.709850     -0.113251
Enhanced MLR                      Station / Stop["MTA Subway Complex 384"]  main effect                False    -0.576887    0.662073    -0.871334 3.835997e-01     -1.874735      0.720961
Enhanced MLR                      Station / Stop["MTA Subway Complex 385"]  main effect                False    -1.822405    0.629856    -2.893366 3.822279e-03     -3.057099     -0.587711
Enhanced MLR                      Station / Stop["MTA Subway Complex 386"]  main effect                False    -1.891364    0.640802    -2.951559 3.171463e-03     -3.147514     -0.635215
Enhanced MLR                      Station / Stop["MTA Subway Complex 387"]  main effect                False    -1.406063    0.616110    -2.282164 2.250737e-02     -2.613810     -0.198317
Enhanced MLR                      Station / Stop["MTA Subway Complex 388"]  main effect                False    -0.614871    0.646010    -0.951798 3.412302e-01     -1.881230      0.651489
Enhanced MLR                       Station / Stop["MTA Subway Complex 39"]  main effect                False    -0.984172    0.624688    -1.575463 1.151916e-01     -2.208734      0.240389
Enhanced MLR                      Station / Stop["MTA Subway Complex 391"]  main effect                False    -1.084795    0.663308    -1.635432 1.020002e-01     -2.385064      0.215473
Enhanced MLR                      Station / Stop["MTA Subway Complex 392"]  main effect                False     2.579795    0.652576     3.953251 7.780039e-05      1.300565      3.859025
Enhanced MLR                      Station / Stop["MTA Subway Complex 393"]  main effect                False    -0.764838    0.629167    -1.215637 2.241614e-01     -1.998181      0.468504
Enhanced MLR                      Station / Stop["MTA Subway Complex 394"]  main effect                False    -0.079310    0.646901    -0.122600 9.024269e-01     -1.347416      1.188796
Enhanced MLR                      Station / Stop["MTA Subway Complex 395"]  main effect                False    -0.191133    0.629744    -0.303509 7.615104e-01     -1.425607      1.043341
Enhanced MLR                      Station / Stop["MTA Subway Complex 396"]  main effect                False    -1.333741    0.640806    -2.081347 3.743575e-02     -2.589899     -0.077582
Enhanced MLR                      Station / Stop["MTA Subway Complex 397"]  main effect                False     3.038505    0.745846     4.073905 4.670469e-05      1.576440      4.500571
Enhanced MLR                      Station / Stop["MTA Subway Complex 398"]  main effect                False    -0.635407    0.682151    -0.931475 3.516376e-01     -1.972613      0.701799
Enhanced MLR                      Station / Stop["MTA Subway Complex 399"]  main effect                False     0.223893    0.625780     0.357781 7.205169e-01     -1.002811      1.450596
Enhanced MLR                        Station / Stop["MTA Subway Complex 4"]  main effect                False     0.201824    0.614893     0.328227 7.427489e-01     -1.003536      1.407185
Enhanced MLR                      Station / Stop["MTA Subway Complex 403"]  main effect                False    -0.415708    0.655306    -0.634372 5.258570e-01     -1.700290      0.868874
Enhanced MLR                      Station / Stop["MTA Subway Complex 404"]  main effect                False    -0.254890    0.672809    -0.378845 7.048136e-01     -1.573783      1.064003
Enhanced MLR                      Station / Stop["MTA Subway Complex 405"]  main effect                False     0.409316    0.681203     0.600872 5.479434e-01     -0.926032      1.744664
Enhanced MLR                      Station / Stop["MTA Subway Complex 407"]  main effect                False    -0.130498    0.670916    -0.194508 8.457836e-01     -1.445680      1.184683
Enhanced MLR                      Station / Stop["MTA Subway Complex 409"]  main effect                False    -0.820121    0.616882    -1.329461 1.837360e-01     -2.029382      0.389140
Enhanced MLR                       Station / Stop["MTA Subway Complex 41"]  main effect                False     0.105189    0.640612     0.164200 8.695778e-01     -1.150589      1.360966
Enhanced MLR                      Station / Stop["MTA Subway Complex 413"]  main effect                False     0.644724    0.707852     0.910818 3.624203e-01     -0.742862      2.032310
Enhanced MLR                      Station / Stop["MTA Subway Complex 414"]  main effect                False     1.106958    0.642158     1.723809 8.478327e-02     -0.151851      2.365767
Enhanced MLR                      Station / Stop["MTA Subway Complex 416"]  main effect                False    -1.528284    0.641118    -2.383778 1.716048e-02     -2.785055     -0.271514
Enhanced MLR                      Station / Stop["MTA Subway Complex 417"]  main effect                False    -1.312689    0.612791    -2.142149 3.221336e-02     -2.513930     -0.111449
Enhanced MLR                      Station / Stop["MTA Subway Complex 418"]  main effect                False    -1.140823    0.635145    -1.796161 7.250884e-02     -2.385884      0.104238
Enhanced MLR                      Station / Stop["MTA Subway Complex 419"]  main effect                False     0.708728    0.740772     0.956742 3.387281e-01     -0.743392      2.160847
Enhanced MLR                       Station / Stop["MTA Subway Complex 42"]  main effect                False     3.227841    0.609197     5.298514 1.200479e-07      2.033645      4.422038
Enhanced MLR                      Station / Stop["MTA Subway Complex 420"]  main effect                False    -0.866170    0.648477    -1.335698 1.816884e-01     -2.137366      0.405027
Enhanced MLR                      Station / Stop["MTA Subway Complex 421"]  main effect                False    -1.159094    0.629248    -1.842030 6.551001e-02     -2.392595      0.074408
Enhanced MLR                      Station / Stop["MTA Subway Complex 422"]  main effect                False    -1.317473    0.635910    -2.071793 3.831861e-02     -2.564033     -0.070913
Enhanced MLR                      Station / Stop["MTA Subway Complex 423"]  main effect                False    -0.351355    0.641152    -0.548005 5.837045e-01     -1.608191      0.905482
Enhanced MLR                      Station / Stop["MTA Subway Complex 424"]  main effect                False    -0.121592    0.634461    -0.191646 8.480246e-01     -1.365312      1.122128
Enhanced MLR                      Station / Stop["MTA Subway Complex 425"]  main effect                False    -0.891061    0.648064    -1.374958 1.691853e-01     -2.161446      0.379325
Enhanced MLR                      Station / Stop["MTA Subway Complex 426"]  main effect                False     1.059428    0.682056     1.553287 1.203965e-01     -0.277591      2.396446
Enhanced MLR                      Station / Stop["MTA Subway Complex 427"]  main effect                False    -0.190292    0.671891    -0.283218 7.770175e-01     -1.507385      1.126802
Enhanced MLR                      Station / Stop["MTA Subway Complex 428"]  main effect                False     0.986778    0.647528     1.523916 1.275717e-01     -0.282557      2.256112
Enhanced MLR                      Station / Stop["MTA Subway Complex 429"]  main effect                False     0.455645    0.647700     0.703481 4.817779e-01     -0.814028      1.725317
Enhanced MLR                       Station / Stop["MTA Subway Complex 43"]  main effect                False    -1.128018    0.634162    -1.778754 7.532036e-02     -2.371152      0.115116
Enhanced MLR                      Station / Stop["MTA Subway Complex 430"]  main effect                False     0.908946    0.616342     1.474743 1.403233e-01     -0.299256      2.117147
Enhanced MLR                      Station / Stop["MTA Subway Complex 431"]  main effect                False     0.800863    0.641899     1.247647 2.121990e-01     -0.457437      2.059163
Enhanced MLR                      Station / Stop["MTA Subway Complex 432"]  main effect                False     0.167243    0.654902     0.255371 7.984438e-01     -1.116548      1.451034
Enhanced MLR                      Station / Stop["MTA Subway Complex 433"]  main effect                False     0.993005    0.681621     1.456827 1.452057e-01     -0.343163      2.329172
Enhanced MLR                      Station / Stop["MTA Subway Complex 434"]  main effect                False     1.490438    0.640658     2.326418 2.002261e-02      0.234570      2.746305
Enhanced MLR                      Station / Stop["MTA Subway Complex 436"]  main effect                False    -0.760696    0.635472    -1.197056 2.313222e-01     -2.006399      0.485006
Enhanced MLR                      Station / Stop["MTA Subway Complex 437"]  main effect                False    -0.799499    0.648023    -1.233750 2.173345e-01     -2.069805      0.470807
Enhanced MLR                      Station / Stop["MTA Subway Complex 438"]  main effect                False     1.142919    0.647506     1.765110 7.758575e-02     -0.126373      2.412210
Enhanced MLR                      Station / Stop["MTA Subway Complex 439"]  main effect                False     1.541986    0.630214     2.446764 1.443715e-02      0.306590      2.777381
Enhanced MLR                       Station / Stop["MTA Subway Complex 44"]  main effect                False     0.912301    0.692119     1.318126 1.875013e-01     -0.444446      2.269048
Enhanced MLR                      Station / Stop["MTA Subway Complex 440"]  main effect                False     1.602715    0.647637     2.474713 1.335613e-02      0.333167      2.872263
Enhanced MLR                      Station / Stop["MTA Subway Complex 441"]  main effect                False     1.606787    0.605999     2.651469 8.030984e-03      0.418861      2.794714
Enhanced MLR                      Station / Stop["MTA Subway Complex 442"]  main effect                False    -1.220388    0.662804    -1.841250 6.562413e-02     -2.519668      0.078892
Enhanced MLR                      Station / Stop["MTA Subway Complex 443"]  main effect                False    -1.144870    0.648184    -1.766272 7.739057e-02     -2.415491      0.125752
Enhanced MLR                      Station / Stop["MTA Subway Complex 444"]  main effect                False    -1.423701    0.681184    -2.090039 3.664765e-02     -2.759012     -0.088391
Enhanced MLR                      Station / Stop["MTA Subway Complex 445"]  main effect                False    -1.762913    0.630596    -2.795631 5.192942e-03     -2.999056     -0.526770
Enhanced MLR                      Station / Stop["MTA Subway Complex 446"]  main effect                False    -1.570646    0.654563    -2.399533 1.644007e-02     -2.853772     -0.287520
Enhanced MLR                      Station / Stop["MTA Subway Complex 447"]  main effect                False     0.361175    0.628954     0.574247 5.658176e-01     -0.871750      1.594100
Enhanced MLR                      Station / Stop["MTA Subway Complex 448"]  main effect                False    -0.885942    0.635701    -1.393645 1.634657e-01     -2.132092      0.360209
Enhanced MLR                      Station / Stop["MTA Subway Complex 449"]  main effect                False    -1.257132    0.624573    -2.012785 4.417267e-02     -2.481469     -0.032794
Enhanced MLR                       Station / Stop["MTA Subway Complex 45"]  main effect                False    -1.539461    0.616566    -2.496832 1.255196e-02     -2.748101     -0.330821
Enhanced MLR                      Station / Stop["MTA Subway Complex 450"]  main effect                False    -1.665086    0.646098    -2.577141 9.980924e-03     -2.931618     -0.398554
Enhanced MLR                      Station / Stop["MTA Subway Complex 451"]  main effect                False    -0.779067    0.680138    -1.145454 2.520574e-01     -2.112327      0.554193
Enhanced MLR                      Station / Stop["MTA Subway Complex 452"]  main effect                False    -1.096478    0.640238    -1.712610 8.682543e-02     -2.351523      0.158567
Enhanced MLR                      Station / Stop["MTA Subway Complex 453"]  main effect                False    -0.723718    0.605065    -1.196100 2.316953e-01     -1.909813      0.462377
Enhanced MLR                      Station / Stop["MTA Subway Complex 455"]  main effect                False    -2.976504    0.625079    -4.761802 1.954479e-06     -4.201833     -1.751175
Enhanced MLR                      Station / Stop["MTA Subway Complex 456"]  main effect                False    -0.734940    0.620363    -1.184693 2.361762e-01     -1.951024      0.481145
Enhanced MLR                      Station / Stop["MTA Subway Complex 457"]  main effect                False    -2.885762    0.630257    -4.578708 4.753500e-06     -4.121240     -1.650283
Enhanced MLR                      Station / Stop["MTA Subway Complex 458"]  main effect                False     0.039182    0.661502     0.059232 9.527693e-01     -1.257546      1.335909
Enhanced MLR                      Station / Stop["MTA Subway Complex 459"]  main effect                False    -1.516867    0.692751    -2.189629 2.858165e-02     -2.874852     -0.158883
Enhanced MLR                       Station / Stop["MTA Subway Complex 46"]  main effect                False    -1.144657    0.662052    -1.728952 8.385852e-02     -2.442463      0.153150
Enhanced MLR                      Station / Stop["MTA Subway Complex 460"]  main effect                False    -0.282272    0.635795    -0.443966 6.570795e-01     -1.528606      0.964063
Enhanced MLR                      Station / Stop["MTA Subway Complex 461"]  main effect                False     2.478985    0.651946     3.802438 1.444084e-04      1.200989      3.756981
Enhanced MLR                      Station / Stop["MTA Subway Complex 463"]  main effect                False    -1.156593    0.655219    -1.765201 7.757034e-02     -2.441004      0.127818
Enhanced MLR                      Station / Stop["MTA Subway Complex 464"]  main effect                False    -0.520696    0.611881    -0.850975 3.948102e-01     -1.720153      0.678762
Enhanced MLR                       Station / Stop["MTA Subway Complex 47"]  main effect                False     0.399100    0.634394     0.629104 5.292998e-01     -0.844488      1.642688
Enhanced MLR                      Station / Stop["MTA Subway Complex 471"]  main effect                False    -0.903685    0.617355    -1.463802 1.432898e-01     -2.113872      0.306502
Enhanced MLR                      Station / Stop["MTA Subway Complex 475"]  main effect                False    -0.381396    0.656118    -0.581291 5.610617e-01     -1.667570      0.904779
Enhanced MLR                      Station / Stop["MTA Subway Complex 476"]  main effect                False    -0.202863    0.620645    -0.326858 7.437844e-01     -1.419500      1.013775
Enhanced MLR                      Station / Stop["MTA Subway Complex 477"]  main effect                False     0.048166    0.622536     0.077370 9.383309e-01     -1.172179      1.268511
Enhanced MLR                       Station / Stop["MTA Subway Complex 48"]  main effect                False    -1.564148    0.630071    -2.482494 1.306818e-02     -2.799262     -0.329033
Enhanced MLR                       Station / Stop["MTA Subway Complex 49"]  main effect                False    -1.826476    0.640645    -2.850995 4.370091e-03     -3.082319     -0.570633
Enhanced MLR                        Station / Stop["MTA Subway Complex 5"]  main effect                False    -0.083006    0.619970    -0.133888 8.934951e-01     -1.298319      1.132307
Enhanced MLR                       Station / Stop["MTA Subway Complex 50"]  main effect                False    -0.913755    0.654707    -1.395670 1.628550e-01     -2.197164      0.369653
Enhanced MLR                       Station / Stop["MTA Subway Complex 51"]  main effect                False     0.219221    0.653391     0.335512 7.372479e-01     -1.061607      1.500049
Enhanced MLR                       Station / Stop["MTA Subway Complex 52"]  main effect                False    -1.062966    0.615892    -1.725896 8.440706e-02     -2.270286      0.144354
Enhanced MLR                       Station / Stop["MTA Subway Complex 53"]  main effect                False    -1.700072    0.720396    -2.359914 1.830449e-02     -3.112249     -0.287896
Enhanced MLR                       Station / Stop["MTA Subway Complex 54"]  main effect                False     0.044521    0.671194     0.066331 9.471160e-01     -1.271206      1.360248
Enhanced MLR                       Station / Stop["MTA Subway Complex 55"]  main effect                False    -0.734366    0.639398    -1.148528 2.507869e-01     -1.987763      0.519031
Enhanced MLR                       Station / Stop["MTA Subway Complex 56"]  main effect                False    -2.009083    0.648011    -3.100385 1.939813e-03     -3.279365     -0.738801
Enhanced MLR                       Station / Stop["MTA Subway Complex 57"]  main effect                False     0.413492    0.693497     0.596241 5.510319e-01     -0.945955      1.772938
Enhanced MLR                       Station / Stop["MTA Subway Complex 58"]  main effect                False     4.334600    0.618335     7.010115 2.586896e-12      3.122491      5.546709
Enhanced MLR                       Station / Stop["MTA Subway Complex 59"]  main effect                False    -0.720650    0.640584    -1.124988 2.606297e-01     -1.976373      0.535073
Enhanced MLR                        Station / Stop["MTA Subway Complex 6"]  main effect                False     0.594535    0.738782     0.804750 4.209893e-01     -0.853684      2.042754
Enhanced MLR                       Station / Stop["MTA Subway Complex 60"]  main effect                False    -0.671408    0.671385    -1.000034 3.173261e-01     -1.987510      0.644694
Enhanced MLR                      Station / Stop["MTA Subway Complex 601"]  main effect                False     3.937675    0.628922     6.260991 4.034713e-10      2.704813      5.170537
Enhanced MLR                      Station / Stop["MTA Subway Complex 602"]  main effect                False     4.729313    0.647623     7.302572 3.111473e-13      3.459792      5.998834
Enhanced MLR                      Station / Stop["MTA Subway Complex 603"]  main effect                False     3.058319    0.650460     4.701778 2.624830e-06      1.783236      4.333401
Enhanced MLR                      Station / Stop["MTA Subway Complex 604"]  main effect                False     3.228558    0.657493     4.910407 9.279631e-07      1.939689      4.517427
Enhanced MLR                      Station / Stop["MTA Subway Complex 605"]  main effect                False     3.463083    0.724528     4.779779 1.788071e-06      2.042807      4.883360
Enhanced MLR                      Station / Stop["MTA Subway Complex 606"]  main effect                False     2.311011    0.639055     3.616297 3.007975e-04      1.058286      3.563736
Enhanced MLR                      Station / Stop["MTA Subway Complex 607"]  main effect                False     5.156730    0.645194     7.992530 1.518455e-15      3.891971      6.421489
Enhanced MLR                      Station / Stop["MTA Subway Complex 608"]  main effect                False     3.938951    0.612740     6.428417 1.367830e-10      2.737809      5.140093
Enhanced MLR                      Station / Stop["MTA Subway Complex 609"]  main effect                False     2.935646    0.652867     4.496546 7.009803e-06      1.655845      4.215447
Enhanced MLR                       Station / Stop["MTA Subway Complex 61"]  main effect                False    -1.741837    0.621104    -2.804419 5.053610e-03     -2.959375     -0.524300
Enhanced MLR                      Station / Stop["MTA Subway Complex 610"]  main effect                False     4.504877    0.685464     6.572011 5.294061e-11      3.161177      5.848578
Enhanced MLR                      Station / Stop["MTA Subway Complex 611"]  main effect                False     4.481885    0.636457     7.041931 2.062755e-12      3.234252      5.729517
Enhanced MLR                      Station / Stop["MTA Subway Complex 612"]  main effect                False     2.449355    0.674643     3.630594 2.846420e-04      1.126867      3.771843
Enhanced MLR                      Station / Stop["MTA Subway Complex 613"]  main effect                False     4.492715    0.601165     7.473352 8.695869e-14      3.314265      5.671165
Enhanced MLR                      Station / Stop["MTA Subway Complex 614"]  main effect                False     4.314274    0.687522     6.275108 3.686829e-10      2.966540      5.662009
Enhanced MLR                      Station / Stop["MTA Subway Complex 615"]  main effect                False     1.225997    0.674141     1.818606 6.901118e-02     -0.095507      2.547502
Enhanced MLR                      Station / Stop["MTA Subway Complex 616"]  main effect                False     3.857293    0.645228     5.978185 2.359052e-09      2.592466      5.122120
Enhanced MLR                      Station / Stop["MTA Subway Complex 617"]  main effect                False     4.870123    0.641709     7.589306 3.601277e-14      3.612196      6.128051
Enhanced MLR                      Station / Stop["MTA Subway Complex 618"]  main effect                False     3.402204    0.669123     5.084572 3.773179e-07      2.090537      4.713871
Enhanced MLR                      Station / Stop["MTA Subway Complex 619"]  main effect                False     4.202035    0.636448     6.602327 4.321682e-11      2.954421      5.449650
Enhanced MLR                       Station / Stop["MTA Subway Complex 62"]  main effect                False    -1.440534    0.648284    -2.222073 2.630790e-02     -2.711351     -0.169717
Enhanced MLR                      Station / Stop["MTA Subway Complex 620"]  main effect                False     4.358109    0.636725     6.844575 8.271441e-12      3.109952      5.606266
Enhanced MLR                      Station / Stop["MTA Subway Complex 621"]  main effect                False     3.849010    0.660887     5.824006 5.981035e-09      2.553488      5.144533
Enhanced MLR                      Station / Stop["MTA Subway Complex 622"]  main effect                False     3.553506    0.626700     5.670186 1.479058e-08      2.325000      4.782013
Enhanced MLR                      Station / Stop["MTA Subway Complex 623"]  main effect                False     4.750412    0.615463     7.718431 1.328952e-14      3.543933      5.956892
Enhanced MLR                      Station / Stop["MTA Subway Complex 624"]  main effect                False     4.763165    0.643029     7.407387 1.427604e-13      3.502649      6.023681
Enhanced MLR                      Station / Stop["MTA Subway Complex 625"]  main effect                False     3.328885    0.617787     5.388399 7.323385e-08      2.117850      4.539920
Enhanced MLR                      Station / Stop["MTA Subway Complex 626"]  main effect                False     3.820423    0.624938     6.113287 1.024544e-09      2.595371      5.045474
Enhanced MLR                      Station / Stop["MTA Subway Complex 627"]  main effect                False     2.558435    0.654799     3.907205 9.418534e-05      1.274846      3.842023
Enhanced MLR                      Station / Stop["MTA Subway Complex 628"]  main effect                False     4.746864    0.621597     7.636559 2.505121e-14      3.528360      5.965368
Enhanced MLR                      Station / Stop["MTA Subway Complex 629"]  main effect                False     2.062932    0.618704     3.334277 8.593358e-04      0.850099      3.275764
Enhanced MLR                      Station / Stop["MTA Subway Complex 630"]  main effect                False     1.444528    0.642881     2.246959 2.467140e-02      0.184302      2.704754
Enhanced MLR                      Station / Stop["MTA Subway Complex 635"]  main effect                False     2.133775    0.632520     3.373451 7.460586e-04      0.893860      3.373690
Enhanced MLR                      Station / Stop["MTA Subway Complex 636"]  main effect                False     4.133122    0.676848     6.106422 1.069350e-09      2.806311      5.459933
Enhanced MLR                       Station / Stop["MTA Subway Complex 64"]  main effect                False    -1.512124    0.624111    -2.422845 1.542287e-02     -2.735555     -0.288693
Enhanced MLR                       Station / Stop["MTA Subway Complex 65"]  main effect                False    -0.943466    0.605628    -1.557831 1.193153e-01     -2.130667      0.243734
Enhanced MLR                       Station / Stop["MTA Subway Complex 66"]  main effect                False    -0.991474    0.646689    -1.533155 1.252797e-01     -2.259164      0.276216
Enhanced MLR                       Station / Stop["MTA Subway Complex 67"]  main effect                False    -1.305509    0.662745    -1.969851 4.889199e-02     -2.604674     -0.006344
Enhanced MLR                       Station / Stop["MTA Subway Complex 68"]  main effect                False    -0.870213    0.670451    -1.297952 1.943435e-01     -2.184483      0.444057
Enhanced MLR                       Station / Stop["MTA Subway Complex 69"]  main effect                False    -0.864359    0.620499    -1.393005 1.636593e-01     -2.080710      0.351993
Enhanced MLR                       Station / Stop["MTA Subway Complex 70"]  main effect                False    -0.990612    0.693505    -1.428414 1.532140e-01     -2.350075      0.368850
Enhanced MLR                       Station / Stop["MTA Subway Complex 71"]  main effect                False    -0.665385    0.634733    -1.048291 2.945382e-01     -1.909638      0.578869
Enhanced MLR                       Station / Stop["MTA Subway Complex 72"]  main effect                False    -0.620312    0.647198    -0.958457 3.378629e-01     -1.889001      0.648377
Enhanced MLR                       Station / Stop["MTA Subway Complex 74"]  main effect                False    -0.961827    0.634847    -1.515054 1.298007e-01     -2.206303      0.282649
Enhanced MLR                       Station / Stop["MTA Subway Complex 75"]  main effect                False    -1.096040    0.629468    -1.741217 8.168625e-02     -2.329971      0.137892
Enhanced MLR                       Station / Stop["MTA Subway Complex 76"]  main effect                False    -0.302614    0.634280    -0.477099 6.333057e-01     -1.545981      0.940752
Enhanced MLR                       Station / Stop["MTA Subway Complex 77"]  main effect                False    -1.371242    0.671977    -2.040607 4.132459e-02     -2.688505     -0.053979
Enhanced MLR                       Station / Stop["MTA Subway Complex 78"]  main effect                False    -0.919133    0.655073    -1.403100 1.606282e-01     -2.203260      0.364993
Enhanced MLR                       Station / Stop["MTA Subway Complex 79"]  main effect                False    -0.531616    0.620692    -0.856489 3.917544e-01     -1.748344      0.685113
Enhanced MLR                        Station / Stop["MTA Subway Complex 8"]  main effect                False     2.696867    0.666206     4.048096 5.215197e-05      1.390917      4.002817
Enhanced MLR                       Station / Stop["MTA Subway Complex 80"]  main effect                False    -2.399629    0.706273    -3.397595 6.833223e-04     -3.784120     -1.015138
Enhanced MLR                       Station / Stop["MTA Subway Complex 81"]  main effect                False    -2.239982    0.671951    -3.333552 8.615747e-04     -3.557192     -0.922772
Enhanced MLR                       Station / Stop["MTA Subway Complex 82"]  main effect                False    -2.201417    0.641782    -3.430165 6.064443e-04     -3.459488     -0.943346
Enhanced MLR                       Station / Stop["MTA Subway Complex 83"]  main effect                False    -1.500870    0.635561    -2.361490 1.822690e-02     -2.746746     -0.254995
Enhanced MLR                       Station / Stop["MTA Subway Complex 84"]  main effect                False    -2.377593    0.760097    -3.128011 1.766632e-03     -3.867595     -0.887591
Enhanced MLR                       Station / Stop["MTA Subway Complex 85"]  main effect                False    -1.712559    0.624432    -2.742587 6.110096e-03     -2.936620     -0.488499
Enhanced MLR                       Station / Stop["MTA Subway Complex 86"]  main effect                False    -2.253945    0.655816    -3.436854 5.916871e-04     -3.539527     -0.968362
Enhanced MLR                       Station / Stop["MTA Subway Complex 87"]  main effect                False    -1.652737    0.671629    -2.460791 1.388535e-02     -2.969316     -0.336158
Enhanced MLR                       Station / Stop["MTA Subway Complex 88"]  main effect                False    -1.734410    0.671965    -2.581101 9.867268e-03     -3.051649     -0.417171
Enhanced MLR                       Station / Stop["MTA Subway Complex 89"]  main effect                False    -1.938968    0.606316    -3.197952 1.389788e-03     -3.127516     -0.750421
Enhanced MLR                        Station / Stop["MTA Subway Complex 9"]  main effect                False     3.420084    0.611170     5.595967 2.270810e-08      2.222022      4.618147
Enhanced MLR                       Station / Stop["MTA Subway Complex 90"]  main effect                False    -1.356708    0.681862    -1.989711 4.665883e-02     -2.693347     -0.020069
Enhanced MLR                       Station / Stop["MTA Subway Complex 91"]  main effect                False    -1.367587    0.655147    -2.087449 3.688104e-02     -2.651858     -0.083315
Enhanced MLR                       Station / Stop["MTA Subway Complex 93"]  main effect                False    -1.012229    0.602935    -1.678837 9.322517e-02     -2.194150      0.169691
Enhanced MLR                       Station / Stop["MTA Subway Complex 94"]  main effect                False    -1.536811    0.647433    -2.373701 1.763568e-02     -2.805960     -0.267663
Enhanced MLR                       Station / Stop["MTA Subway Complex 95"]  main effect                False    -1.624220    0.611872    -2.654510 7.959030e-03     -2.823659     -0.424781
Enhanced MLR                       Station / Stop["MTA Subway Complex 96"]  main effect                False    -1.410574    0.646754    -2.181005 2.921382e-02     -2.678392     -0.142756
Enhanced MLR                       Station / Stop["MTA Subway Complex 97"]  main effect                False     0.561099    0.640805     0.875616 3.812669e-01     -0.695058      1.817256
Enhanced MLR                       Station / Stop["MTA Subway Complex 98"]  main effect                False    -0.361253    0.596491    -0.605629 5.447791e-01     -1.530542      0.808036
Enhanced MLR                       Station / Stop["MTA Subway Complex 99"]  main effect                False    -0.310980    0.671764    -0.462930 6.434281e-01     -1.627824      1.005865
Enhanced MLR                                        Time of Day["Evening"]  main effect                False    -0.126680    0.083275    -1.521223 1.282458e-01     -0.289923      0.036562
Enhanced MLR                                         Time of Day["Midday"]  main effect                False    -0.179602    0.081843    -2.194458 2.823289e-02     -0.340038     -0.019166
Enhanced MLR                                        Time of Day["Morning"]  main effect                False     0.491066    0.082998     5.916609 3.429997e-09      0.328367      0.653766
Enhanced MLR                                          Time of Day["Night"]  main effect                False     0.263305    0.102054     2.580053 9.897238e-03      0.063251      0.463360
Enhanced MLR                                         Day of Week["Monday"]  main effect                False     0.001605    0.072858     0.022025 9.824283e-01     -0.141216      0.144426
Enhanced MLR                                       Day of Week["Saturday"]  main effect                False    -0.074384    0.081213    -0.915921 3.597378e-01     -0.233583      0.084815
Enhanced MLR                                         Day of Week["Sunday"]  main effect                False     0.141850    0.080804     1.755473 7.921904e-02     -0.016549      0.300248
Enhanced MLR                                       Day of Week["Thursday"]  main effect                False     0.119016    0.073308     1.623514 1.045214e-01     -0.024687      0.262719
Enhanced MLR                                        Day of Week["Tuesday"]  main effect                False     0.161847    0.073104     2.213931 2.686333e-02      0.018543      0.305151
Enhanced MLR                                      Day of Week["Wednesday"]  main effect                False     0.090034    0.073482     1.225253 2.205183e-01     -0.054011      0.234080
Enhanced MLR                                        Month of Year["March"]  main effect                False     0.171078    0.050170     3.409991 6.530524e-04      0.072731      0.269424
Enhanced MLR                                     Month of Year["November"]  main effect                False     0.110335    0.045140     2.444290 1.453648e-02      0.021848      0.198821
Enhanced MLR                          Passenger Volume × Vehicle Frequency     pairwise                False     0.000020    0.000017     1.183201 2.367666e-01     -0.000013      0.000052
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Evening"] higher-order                False     0.000007    0.000021     0.345163 7.299813e-01     -0.000034      0.000048
Enhanced MLR  Passenger Volume × Vehicle Frequency × Time of Day["Midday"] higher-order                False     0.000038    0.000021     1.765652 7.749465e-02     -0.000004      0.000079
Enhanced MLR Passenger Volume × Vehicle Frequency × Time of Day["Morning"] higher-order                False     0.000122    0.000020     6.000389 2.059356e-09      0.000082      0.000162
Enhanced MLR   Passenger Volume × Vehicle Frequency × Time of Day["Night"] higher-order                False     0.000295    0.000022    13.588042 1.449397e-41      0.000252      0.000337
Enhanced MLR                     Passenger Volume × Time of Day["Evening"]     pairwise                 True    -0.000214    0.000341    -0.626724 5.308589e-01     -0.000883      0.000455
Enhanced MLR                      Passenger Volume × Time of Day["Midday"]     pairwise                 True    -0.001300    0.000369    -3.520756 4.328572e-04     -0.002024     -0.000576
Enhanced MLR                     Passenger Volume × Time of Day["Morning"]     pairwise                 True    -0.000856    0.000330    -2.594721 9.485084e-03     -0.001504     -0.000209
Enhanced MLR                       Passenger Volume × Time of Day["Night"]     pairwise                 True    -0.003607    0.000391    -9.235750 3.276050e-20     -0.004372     -0.002841
Enhanced MLR                    Vehicle Frequency × Time of Day["Evening"]     pairwise                 True    -0.000763    0.009891    -0.077096 9.385490e-01     -0.020152      0.018627
Enhanced MLR                     Vehicle Frequency × Time of Day["Midday"]     pairwise                 True    -0.001422    0.009945    -0.143036 8.862652e-01     -0.020917      0.018072
Enhanced MLR                    Vehicle Frequency × Time of Day["Morning"]     pairwise                 True    -0.067711    0.009681    -6.994259 2.894862e-12     -0.086688     -0.048733
Enhanced MLR                      Vehicle Frequency × Time of Day["Night"]     pairwise                 True    -0.079109    0.009753    -8.110954 5.816616e-16     -0.098228     -0.059990
```

## 5. Experiment arms and evaluation

- Arm A: Traditional MLR (original data, no IQR, no interaction terms)
- Arm B: MLR + IQR (Solution 1 only, no interaction terms)
- Arm D: MLR + Interaction Terms (Solution 2 only, original data, no IQR)
- Arm C: Enhanced MLR (Solution 1 IQR + Solution 2 interaction terms)
- All arms are scored on the same 2000 test observations.

```text
Arm                                                            Model  Training Rows  Test Rows      MSE     RMSE      MAE       R2
  A    Traditional MLR (original data, no IQR, no interaction terms)           8000       2000 4.884443 2.210078 1.522512 0.493882
  B                MLR + IQR (Solution 1 only, no interaction terms)           8000       2000 3.938056 1.984454 1.356676 0.591945
  D MLR + Interaction Terms (Solution 2 only, original data, no IQR)           8000       2000 4.365484 2.089374 1.375120 0.547656
  C     Enhanced MLR (Solution 1 IQR + Solution 2 interaction terms)           8000       2000 3.526350 1.877858 1.234089 0.634606
```


```text
Comparison                                        Question  MSE reduction  RMSE reduction (min)  MAE reduction (min) Outcome for second arm
    A vs B         Effect of IQR control of unusual values       0.946387              0.225624             0.165836            Lower error
    B vs C            Effect of selected interaction terms       0.411706              0.106596             0.122588            Lower error
    A vs C                    Combined workflow comparison       1.358093              0.332220             0.288423            Lower error
    A vs D Effect of interaction terms without IQR control       0.518959              0.120703             0.147393            Lower error
```

- Main reported comparison: Traditional MLR (Arm A) vs Enhanced MLR (Arm C). The table below isolates the interaction terms: "Baseline MLR" is Arm B (MLR + IQR, no interaction terms), not the Traditional MLR.

```text
       Model      MSE     RMSE      MAE       R2
Baseline MLR 3.938056 1.984454 1.356676 0.591945
Enhanced MLR 3.526350 1.877858 1.234089 0.634606
```


```text
Metric  Baseline minus Enhanced  Improvement (%) Better Direction  Enhanced Better
   MSE                 0.411706        10.454558            lower             True
  RMSE                 0.106596         5.371546            lower             True
   MAE                 0.122588         9.035886            lower             True
    R2                -0.042660              NaN           higher             True
```

- Conclusion recorded for this run: Enhanced MLR has lower held-out MSE and RMSE in this experiment.
- Error = actual − predicted. MSE, RMSE, and MAE use raw predictions, including negative values. R2 is the held-out coefficient of determination (1 − SSE/SST on the test observations); it can be negative.
- Metrics for this single-mode model (Bus and Train are fitted separately):

```text
Transport Mode        Model  Test Rows      MSE     RMSE      MAE       R2
         Train Baseline MLR       2000 3.938056 1.984454 1.356676 0.591945
         Train Enhanced MLR       2000 3.526350 1.877858 1.234089 0.634606
```

### 5.1 Paired tests on the held-out observations

- Each test observation contributes the difference of its squared errors under two arms (first − second). The Wilcoxon signed-rank test and the paired t-test check whether that difference is centered at zero; α = 0.05.
- Observations from the same station or period may be dependent, which these tests do not model.

```text
Comparison                                        Question  Observations  Mean Squared-Error Difference (first − second)  Median Squared-Error Difference (first − second)                 Test     Statistic      p-value                                                Result
    B vs C            Effect of selected interaction terms          2000                                        0.411706                                          0.135904 Wilcoxon signed-rank 728385.000000 5.957183e-26 Statistically significant at α = 0.05 (C lower error)
    B vs C            Effect of selected interaction terms          2000                                        0.411706                                          0.135904        Paired t-test      6.175993 7.942883e-10 Statistically significant at α = 0.05 (C lower error)
    A vs B         Effect of IQR control of unusual values          2000                                        0.946387                                          0.076785 Wilcoxon signed-rank 762548.000000 3.189525e-20 Statistically significant at α = 0.05 (B lower error)
    A vs B         Effect of IQR control of unusual values          2000                                        0.946387                                          0.076785        Paired t-test      9.101043 2.104176e-19 Statistically significant at α = 0.05 (B lower error)
    A vs C                    Combined workflow comparison          2000                                        1.358093                                          0.204914 Wilcoxon signed-rank 636460.000000 4.139117e-45 Statistically significant at α = 0.05 (C lower error)
    A vs C                    Combined workflow comparison          2000                                        1.358093                                          0.204914        Paired t-test     10.811471 1.618761e-26 Statistically significant at α = 0.05 (C lower error)
    A vs D Effect of interaction terms without IQR control          2000                                        0.518959                                          0.134135 Wilcoxon signed-rank 716109.000000 3.409149e-28 Statistically significant at α = 0.05 (D lower error)
    A vs D Effect of interaction terms without IQR control          2000                                        0.518959                                          0.134135        Paired t-test      3.587382 3.420450e-04 Statistically significant at α = 0.05 (D lower error)
```

### 5.2 Repeated k-fold cross-validation (reviewed training partition only)

- Design: random repeated k-fold, 5 folds × 10 repeats = 50 fitted folds, seed 42. The held-out test observations are never used.
- In every fold the encoding, centering means, and OLS coefficients are re-estimated on that fold's training rows only. IQR review decisions are taken as already recorded on the full training partition.
- The corrected resampled t-test (Nadeau & Bengio, 2003) adjusts the fold-level variance for overlapping training sets.

```text
Metric Better Direction  Baseline Mean  Baseline SD  Enhanced Mean  Enhanced SD  Mean Difference (Baseline − Enhanced)  Folds Where Enhanced Is Better (%)
   MSE            lower       3.565416     0.208676       3.052472     0.205170                               0.512944                               100.0
  RMSE            lower       1.887450     0.054842       1.746172     0.058504                               0.141278                               100.0
   MAE            lower       1.380618     0.030321       1.227175     0.030858                               0.153443                               100.0
    R2           higher       0.612661     0.016087       0.668450     0.016350                              -0.055789                               100.0
```


```text
                       Comparison                                               Test  Folds  Mean MSE Difference (Baseline − Enhanced)  SD of MSE Difference  t Statistic  Degrees of Freedom      p-value                                                Result
B vs C (Baseline vs Enhanced MLR) Corrected resampled t-test (Nadeau & Bengio, 2003)     50                                   0.512944              0.061633    16.016897                  49 4.135917e-21 Statistically significant at α = 0.05 (C lower error)
```

## 6. Multi-Factor Threshold-Based Station Classification

- Seven factors: the six predictors plus the Enhanced MLR predicted waiting time; each carries weight 1/7.
- Multi-Factor Station Score = (sum of the seven severity scores) / 7, evaluated unrounded.
- Predicted-wait severity bands (minutes): ≤ 5.0 = 0; ≤ 8.0 = 1; ≤ 12.0 = 2; above = 3.
- Overall bands: [0, 0.75) Normal Operation; [0.75, 1.5) Minor Delay; [1.5, 2.25) Moderate Delay; [2.25, 3] Severe Delay.
- Numerical factors use reviewed-training quartiles with linear interpolation (≤ Q1 = 0, ≤ Q2 = 1, ≤ Q3 = 2, above = 3; reversed for lower-is-worse). Direction comes from the configured setting, otherwise from the sign of that factor's coefficient in an additive OLS fit on the reviewed training rows (all six factors together, so each effect is measured with the others held constant). A factor whose partial F-test p-value is at least 0.05 has no detectable effect and scores 0 for every value.

```text
           Factor   Q1    Q2    Q3 Direction Configured Direction                                       Direction Source  Adjusted MLR Coefficient  Adjusted Effect p-value  Training Pearson Correlation Status  Training Unique Values
 Passenger Volume 40.0 152.0 397.0     lower                 None Adjusted MLR coefficient (other factors held constant)                 -0.000664             5.516276e-07                     -0.448288  Valid                   859.0
Vehicle Frequency 10.0  15.0  25.0     lower                 None Adjusted MLR coefficient (other factors held constant)                 -0.185811             0.000000e+00                     -0.539490  Valid                    48.0
```

- Revised classification approved: False. Rationale: not documented.
- Station / Stop, Time of Day, Day of Week, and Month of Year receive no automatic severity scores. Only explicitly approved mappings are applied. Category means are descriptive evidence, not operational severity thresholds.

```text
        Factor               Category  Training Count  Mean Actual Wait  Median Actual Wait    Q1     Q2    Q3  Threshold Variable Direction                                            Mapping Source Status  Severity Score  Derived Severity Score Severity
Station / Stop   MTA Subway Complex 1              11          6.370273              5.8130 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 10              19          7.056579              5.8320 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 100              14          6.848286              5.8790 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 101              25          6.908040              6.1890 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 103              21          6.698810              6.7400 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 107              21          6.735571              5.5760 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 108              19          7.375474              6.5950 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 109              13          6.226846              5.6200 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 110              17          6.585235              5.5870 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 111              15          6.743933              5.4300 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 113              15          6.417733              6.0110 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 114              23          6.418913              5.2120 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 118              26          4.817192              3.7845 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 119              14          4.964714              3.3970 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 120              19          3.949842              3.2170 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 122              20          3.664650              2.5820 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 123              14          3.248214              2.5560 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 124              26          4.377000              3.7820 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 125              20          4.433900              3.3325 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 126               9          6.313222              4.9920 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 127              17          4.423059              3.4320 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 129              24          4.254375              2.6760 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop  MTA Subway Complex 13              14          6.323786              5.6370 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 130              15          6.413933              4.0970 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 131              18          3.800389              2.8420 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 133              11          5.028818              3.0380 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 134              19          6.234211              5.4360 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 135              12          4.258167              2.6870 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 136              11          6.437455              5.7150 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 137              16          5.634875              3.9205 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 138              20          5.611650              3.4495 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop  MTA Subway Complex 14              20          6.444200              5.6720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 141               9          8.535333              7.3780 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 143              18          6.397111              5.3355 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 144              19          5.820579              4.8090 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 145              17          6.289941              5.2430 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 146              20          6.221800              5.7155 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 147              19          5.893842              5.0820 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 149              14          7.886786              6.6685 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 150              22          5.967182              5.3480 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 151              11          6.889727              6.3310 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 152              17          6.853647              6.0090 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 153              26          7.144962              5.5920 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 154              20          6.185750              5.8120 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 155              15          7.153200              6.0920 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 156              24          6.667500              5.9030 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 157              22          7.442955              6.0265 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 158              20          7.581000              6.3010 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 159              21          7.759048              6.5330 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 16              25          7.832760              6.4140 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 160              19          8.346947              7.9860 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 162              15          7.624000              5.1630 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 164              18          6.001111              4.7460 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 165              19          6.706368              6.1340 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 167              20          6.999400              6.1020 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 168              17          6.124765              4.8250 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 169              21          6.934381              5.6490 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 17              16          8.034187              6.8665 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 173              14          7.833143              5.2640 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 175              23          6.599478              5.1510 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 176              19          6.334000              5.5610 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 177              24          6.751458              6.3915 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 179              25          8.251880              7.6720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 180              14          7.380214              6.5250 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 181              19          6.923474              5.1450 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 182              17          7.228412              6.5150 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 183              19          7.224000              5.8700 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 185              14          6.550929              5.4130 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 186              20          6.827300              5.5400 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 187              23          6.952174              6.2860 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 188              16          6.121750              5.9930 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 189              25          6.319440              5.6510 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 190              17          6.260471              6.2780 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 191              20          5.671400              5.4030 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 192              18          5.383944              4.4535 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 193              17         10.317471              9.9090 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 194              19          9.995421             10.1240 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 195              18          9.430611              8.9035 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 196              14         10.353071             10.0295 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 197              24         10.147375             10.4170 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 198              21         10.064048              9.7290 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 199              16         10.014625              9.5900 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop   MTA Subway Complex 2              12          6.911917              6.0635 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 20              17          7.360765              6.0480 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 200              17          9.640059              9.5180 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 201              11          9.812636              9.2700 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 202               6         10.471333             11.0000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 203              12         10.835667             10.4080 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 204              18         10.243611             10.5395 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 205              15         10.649467             10.0920 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 206              11         10.273636              9.7530 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 207              11         10.243364             10.0280 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 208              13          9.649385              9.3820 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 209              16          9.633125              9.5340 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 210              22          9.487000              8.4025 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 211              13          8.497923              8.6600 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 212              22          7.382955              6.7950 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 213              22          8.012955              7.9435 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 214              20          7.299300              6.9490 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 215              35          7.083114              6.7210 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 216              21          6.996143              6.4050 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 217              15          6.821533              6.8370 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 218              23          7.521304              7.5270 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 22              23          6.894783              5.4840 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 220              25          6.916680              6.3790 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 221              24          5.960625              5.0920 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 222              19          6.044632              5.3140 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 223              25          6.813080              5.6860 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 224              24          6.462417              5.4515 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 225              20          6.261200              5.3705 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 228              24          7.191250              5.8330 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 231              25          6.548640              5.8520 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 232              23          5.966522              5.1010 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 234              13          6.091846              4.8940 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 235              22          7.222182              6.0025 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 236              19          7.139842              6.1030 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 237              16          7.566562              5.6580 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 238              18          5.724000              4.7110 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 240              23          6.647130              5.6740 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 241              31          6.894419              5.6890 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 242              31          6.758903              5.6100 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 243              17          6.833412              4.8030 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 244              21          7.120524              6.2410 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 245              21          5.353429              4.4990 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 246              14          6.250714              4.7605 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 247              14          7.183857              6.9765 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 248              19          6.720000              5.9000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 249              19          7.080789              7.5870 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 250              19          6.695211              6.7070 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 251              22          7.022591              6.1450 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 252              28          7.391071              6.2810 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 253              27          7.539111              6.8090 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 254              18          6.506889              5.2735 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 255              12          6.420083              5.6885 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 256              24          6.168208              5.1745 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 257              28          6.177000              5.3895 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 258              16          6.466875              4.9160 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 259              19          6.452895              4.9470 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 26              12          9.323167              6.5950 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 260              15          6.363467              6.2220 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 261              16          8.066625              6.9955 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 262              26          7.962000              7.7665 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 263              27          8.162519              6.5990 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 264              18          7.663111              6.1040 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 265              21          8.048762              7.0070 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 266              21          6.696667              5.9990 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 268              15          7.539067              6.7700 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 269              14          7.774071              6.4110 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 270              19          7.395895              5.9740 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 271              15          7.034133              5.8160 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 272              22          6.731136              5.6140 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 273              18          6.416556              5.1370 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 276              20          6.513450              5.2445 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 277              15          7.424067              5.7230 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 278              22          7.274636              6.4970 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 279              22          6.190455              5.3910 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 28              19          7.807789              6.1940 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 280              17          6.116824              4.8800 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 282              22          7.525864              6.6635 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 283              20          7.745900              7.1900 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 284              32          6.039438              4.7395 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 286              18          6.726333              6.1850 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 287              17          6.501588              5.8740 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 288              22          7.014818              6.0315 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 289              21          5.855571              5.0200 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 290              21          7.594476              6.1630 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 291              25          7.168200              5.4290 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 292              21          8.211286              9.0730 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 293              13          6.579923              3.8260 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 294              15          5.512133              3.2200 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 295              25          4.636320              4.4300 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 296              23          5.301783              4.3490 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 297              13          4.671769              3.8380 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 298              10          3.687600              3.3875 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 299              18          5.037167              4.2955 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop   MTA Subway Complex 3              10          7.448500              5.7075 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 30              23          6.814783              6.1220 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 300              18          4.702167              3.8495 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 301              16          4.388375              3.5390 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 303              21          4.760476              3.6060 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 304              12          5.044667              3.5475 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 305              23          5.541826              4.2820 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 306              13          5.287846              3.9640 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 307              15          5.900267              3.3670 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 308              18          6.137722              5.3720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 309              20          5.916650              4.6070 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 31              19          7.436263              6.1340 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 310              22          6.281864              4.7290 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 311              22          5.735227              4.2775 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 312              20          5.747500              3.6560 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 313              22          7.765773              6.8495 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 314              21          6.056714              4.7720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 316              17          4.935941              3.1560 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 318              22          7.263500              5.5760 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 319              16          3.820625              3.0175 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop  MTA Subway Complex 32              18          7.177778              6.3000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 320              21          6.142762              3.7670 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 321              15          5.206000              4.1750 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 323              20          7.003300              5.8470 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 324              23          6.213913              4.6730 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 325              19          3.855158              3.0870 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 326              17          5.120412              3.3320 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 327              16          5.027375              4.6235 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 328              23          5.173130              4.2280 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 329              15          5.197533              3.8710 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop  MTA Subway Complex 33              21          6.844905              5.6650 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 333              21          7.086714              6.1540 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 334              15          6.781800              5.6830 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 336              18          7.134111              6.5270 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 337              19          6.946737              5.7360 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 339              22          6.832136              5.9555 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 34              18          6.571556              5.8475 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 340              20          7.117600              5.8110 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 341              18          6.856889              5.3135 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 343              20          6.531650              5.1115 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 344              16          6.310313              5.5525 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 345              25          7.479640              6.8390 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 346              25          5.965920              5.5190 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 347              21          7.219714              5.8460 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 348              17          7.098000              5.3470 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 349              21          6.775381              5.0540 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 35              17          6.071412              5.3340 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 350              22          6.760364              5.7130 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 351              20          6.779100              5.7260 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 352              16          7.240000              5.9475 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 353              15          6.950000              5.4840 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 354              18          5.795667              4.9120 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 355              16          6.402938              5.4965 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 356              24          7.711708              7.6395 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 357              22          6.606818              5.4740 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 358              18          6.620389              5.5520 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 359              13          7.424308              6.4870 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 36              26          6.538385              5.1860 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 360              16          6.757687              6.3875 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 361              17          6.253176              5.1530 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 362              18          6.206889              5.5355 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 363              18          6.039611              5.5780 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 364              19          5.873789              4.5070 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 365              17          6.124353              4.8370 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 366              21          4.960905              4.2670 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 367              21          5.185286              4.0130 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 368              17          6.006176              4.2750 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 369              19          6.234632              5.0750 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 37              20          6.101900              5.5030 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 370              18          6.679222              5.2105 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 371              17          6.731588              4.8670 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 372              10          5.801800              3.6525 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 373              14          7.062071              4.8015 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 374              19          6.031737              4.2800 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 375              17          5.390824              4.1690 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 376              21          6.139238              4.5380 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 377              16          6.967438              4.5585 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 378              13          5.523615              4.5430 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 379              17          6.349588              4.7460 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 38              21          6.969429              6.5410 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 380              16          4.842562              4.1505 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 381              14          6.660429              4.7480 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 382              16          5.010000              4.7120 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 383              16          6.334375              5.0130 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 384              16          6.821813              4.6935 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 385              21          6.422667              5.9280 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 386              19          5.649737              5.0170 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 387              24          6.390042              6.1485 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 388              18          6.727778              4.7180 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 39              22          6.865955              6.0980 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 391              16          6.120375              5.6375 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 392              18          5.227889              4.4075 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 393              21          5.544667              4.5650 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 394              18          6.048167              4.1235 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 395              21          4.501286              3.6080 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 396              19          4.838737              4.3050 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 397              10          5.833800              5.2405 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 398              14          4.940000              3.7780 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 399              22          5.993682              4.1515 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop   MTA Subway Complex 4              24          7.469208              7.1390 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 403              17          5.669765              4.3720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 404              15          5.119533              4.1750 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 405              14          6.074929              4.3460 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 407              15          5.318867              3.9490 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 409              24          5.534083              4.6130 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop  MTA Subway Complex 41              19          6.856263              5.9230 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 413              12          5.190250              4.4795 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 414              19          6.396789              5.1000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 416              19          5.980263              5.4310 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 417              25          6.770560              5.9730 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 418              20          6.412650              5.6850 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 419              10          7.871100              6.5000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 42              26          8.820077              8.7075 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 420              18          7.626000              6.9585 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 421              21          7.253381              6.1840 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 422              20          6.579350              5.5990 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 423              19          7.794579              7.3180 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 424              20          7.229550              5.9240 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 425              18          7.317556              6.3460 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 426              14          7.199071              6.7950 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 427              15          6.193133              4.9480 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 428              18          7.579056              5.2040 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 429              18          7.042611              5.7065 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 43              20          7.291700              6.2595 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 430              24          7.837250              6.0700 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 431              19          7.742947              5.8000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 432              17          7.029882              5.6180 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 433              14          7.519643              5.1985 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 434              19          8.716421              8.2810 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 436              20          7.767350              7.2595 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 437              18          7.606278              7.0275 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 438              18          6.212611              5.1515 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 439              21          7.004429              5.7120 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 44              13          7.839923              5.4890 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 440              18          7.795722              7.1770 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 441              27          7.898333              7.0830 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 442              16          7.407625              7.8815 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 443              18          6.799778              5.7765 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 444              14          7.032786              6.3180 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 445              21          6.706571              5.6820 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 446              17          7.045353              6.7070 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 447              21          6.011476              4.4160 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 448              20          6.217000              4.4540 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 449              22          5.905091              4.9005 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 45              24          6.179292              5.2540 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 450              18          5.352667              4.0710 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 451              14          5.375571              4.5350 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 452              19          4.506579              3.1880 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 453              27          4.538519              3.2340 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 455              22          5.420455              3.8495 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 456              23          5.024348              3.1670 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 457              21          5.196810              4.1930 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 458              16          6.076500              4.0855 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 459              13          4.969154              4.2200 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop  MTA Subway Complex 46              16          6.418125              4.8415 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 460              20          6.429000              4.2015 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 461              18          6.086500              5.2780 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 463              17          4.821647              3.3060 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 464              25          5.641560              3.8640 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop  MTA Subway Complex 47              20          6.361850              5.6290 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 471              24          4.105625              3.3970 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               0                       0   Normal
Station / Stop MTA Subway Complex 475              17          6.699353              6.0540 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 476              23          7.550913              7.8240 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 477              23          6.434087              5.1000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 48              21          7.631190              6.3720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 49              19          6.288368              5.5280 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop   MTA Subway Complex 5              23          7.380652              6.4040 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 50              17          6.564294              5.2230 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 51              17          7.085235              5.8130 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 52              24          6.609250              5.7640 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 53              11          5.737727              4.9650 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 54              15          6.120933              5.1390 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 55              19          6.483842              5.5950 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 56              18          6.441056              5.4100 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 57              13          7.314154              6.5190 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 58              25          6.660040              6.2010 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 59              19          7.567947              7.0720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop   MTA Subway Complex 6              10          7.604000              6.9350 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 60              15          7.253600              5.8720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 601              23          6.066391              4.9300 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 602              20          7.255450              6.5775 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 603              18          7.252389              7.1545 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 604              17          7.408000              6.6430 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 605              11          6.567364              5.4140 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 606              20          6.323900              5.2995 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 607              20          7.366050              6.9615 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 608              26          7.765615              6.7410 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 609              18          6.441778              5.3330 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 61              23          6.370130              5.4560 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 610              14          7.434214              7.9715 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 611              22          5.775409              4.7055 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 612              15          5.793133              5.1840 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 613              31          7.649710              6.7410 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 614              14          6.852571              5.2315 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 615              15          6.819467              6.1640 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 616              20          5.828850              5.0160 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 617              21          6.453952              5.7940 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 618              16          6.354000              5.0500 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 619              21          6.970905              5.4240 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 62              18          6.416389              5.3940 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 620              21          7.163571              5.7800 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 621              17          6.681118              6.1420 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 622              23          6.277696              5.4210 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 623              27          6.600333              5.1390 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 624              20          6.953150              6.1535 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 625              25          6.595320              5.9320 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 626              23          7.097087              5.8300 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 627              17          8.890000              7.2990 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
Station / Stop MTA Subway Complex 628              25          7.417760              6.6830 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 629              24          5.773542              4.2000 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 630              19          5.280684              4.0550 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
Station / Stop MTA Subway Complex 635              21          6.633905              5.8010 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop MTA Subway Complex 636              15          7.133467              5.8290 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 64              22          5.902318              5.7790 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 65              27          7.190185              6.6790 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 66              18          6.628889              5.1950 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 67              16          7.141750              7.2255 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 68              15          6.619067              5.3470 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 69              23          6.476957              5.1010 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 70              13          7.367231              7.4240 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 71              20          6.947550              6.1905 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 72              18          7.929556              6.5225 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 74              20          7.315750              6.3170 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 75              21          7.451143              6.5060 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 76              20          7.381600              6.6555 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 77              15          7.109533              6.9510 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 78              17          7.501118              6.6730 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 79              23          8.032217              6.9260 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop   MTA Subway Complex 8              16          6.134938              5.4010 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 80              12          6.415083              6.1300 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 81              15          5.873333              4.7190 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 82              19          6.152737              5.7780 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 83              20          6.771250              5.2150 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 84               9          5.939556              5.4570 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 85              22          6.433955              5.1365 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 86              17          5.864941              5.2160 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 87              15          6.578000              5.0980 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 88              15          6.690067              5.5140 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 89              27          6.473778              5.8880 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop   MTA Subway Complex 9              27          6.798704              5.7100 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 90              14          7.505857              5.9655 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 91              17          7.443412              6.2430 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 93              28          6.962357              5.5975 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 94              18          6.584889              5.8720 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 95              25          6.371000              5.2290 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 96              18          6.820167              5.5835 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 97              19          7.024789              5.6820 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 98              30          7.051267              5.9865 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
Station / Stop  MTA Subway Complex 99              15          5.702467              4.8240 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Time of Day              Afternoon            1035          5.109170              4.6570 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
   Time of Day                Evening            1368          4.896967              4.7135 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
   Time of Day                 Midday            1352          5.175635              4.7705 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               1                       1    Minor
   Time of Day                Morning            1579          6.482367              5.5870 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Time of Day                  Night            2666          9.036254              9.5900 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               3                       3   Severe
   Day of Week                 Friday            1022          6.371508              5.2500 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week                 Monday            1312          6.437623              5.2230 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week               Saturday             911          7.278919              6.6080 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week                 Sunday             965          7.786174              7.0800 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week               Thursday            1251          6.414424              5.3710 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week                Tuesday            1299          6.323097              5.1500 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
   Day of Week              Wednesday            1240          6.427476              5.2520 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
 Month of Year                   July            2962          6.639493              5.8400 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
 Month of Year                  March            2101          6.617790              5.4680 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
 Month of Year               November            2937          6.721368              5.7540 4.425 5.6915 8.835 Actual Waiting Time    higher Automatic: mean training wait vs. training wait quartiles  Valid               2                       2 Moderate
```

- Negative predictions keep their raw value in evaluation; only the classification input is floored at zero.
- Label distribution across the 2000 test observations:

```text
Overall Station Classification  Observations
                   Minor Delay           815
                Moderate Delay           747
                  Severe Delay           433
              Normal Operation             5
```

- Unresolved observations (Requires Researcher Decision): 0. They stay in the denominator and their reasons are exported per observation.
- Classification agreement check: each test observation is classified twice, once with the Enhanced MLR predicted wait and once with its actual wait; the other six factors are identical. This shows how prediction error changes the station condition. It does not validate the thresholds against operational standards.

```text
                                 Measure       Value                                                                                Note
                       Test observations 2000.000000                                                                                    
 Observations resolved under both labels 2000.000000        Agreement is computed only where both labels are one of the four conditions.
                     Exact agreement (%)   92.000000                                                                                    
Agreement within one condition level (%)  100.000000                                                                                    
                           Cohen's kappa    0.876112               Chance-corrected agreement; undefined when only one condition occurs.
           Linear-weighted Cohen's kappa    0.903450                                             Partial credit for adjacent conditions.
       Waiting-time factor agreement (%)   65.650000 Agreement of the predicted-wait severity score alone, across all test observations.
```

- Rows: label from the actual wait. Columns: label from the predicted wait.

```text
Label from actual wait  Predicted-wait label: Normal Operation  Predicted-wait label: Minor Delay  Predicted-wait label: Moderate Delay  Predicted-wait label: Severe Delay  Predicted-wait label: Pending configuration
      Normal Operation                                       5                                  0                                     0                                   0                                            0
           Minor Delay                                       0                                786                                    76                                   0                                            0
        Moderate Delay                                       0                                 29                                   650                                  34                                            0
          Severe Delay                                       0                                  0                                    21                                 399                                            0
 Pending configuration                                       0                                  0                                     0                                   0                                            0
```

- Station summary grouped by `Station / Stop`: 419 stations, 0 test rows without an identifier. It averages classifiable scores for the test period only and is not a real-time station state.

## 7. Environment and reproducibility

- Python 3.13.7; numpy 2.5.4, pandas 3.1.1, scikit-learn 1.9.1, scipy 1.18.1, matplotlib 3.11.2, openpyxl 3.1.5, joblib 1.6.0.
- The bundle stores the source hash, configuration hash, source-code hashes, split membership, review decisions, fitted models, and classification rules.

## 8. Limitations recorded for this run

- Enhanced MLR: at least one term has VIF above 10; individual coefficients are imprecise even if predictions are stable.
- Enhanced MLR: rank-deficient design; coefficients are not uniquely identifiable.
- Passenger Volume and Vehicle Frequency must be recorded in windows ending no later than the prediction time; full future-hour totals would leak future information.
- NYC subway: Vehicle Frequency is station-complex service, potentially across multiple platforms; it is not necessarily service on the passenger's platform.
- AC Transit APC: counts may cover only counter-equipped buses. They must not be described as complete fleet service frequency.
- SUNT: repeated vehicle-presence counts are not distinct hourly bus arrivals. Identify service events before calculating Vehicle Frequency.
- 3 test rows have negative predictions. Metrics use raw predictions; classification floors the enhanced wait at zero.
- Random split placed 419 Station / Stop value(s) in both the training and test partitions. Select the grouped split if repeated Station / Stop observations are dependent.
- Held-out evaluation uses one fixed random holdout of 2000 observations. Paired tests and repeated cross-validation describe variability within this dataset only; they do not establish real-world validity.

These statements describe software behavior on the supplied dataset. They do not establish operational validity of the thresholds or real-world predictive performance.
