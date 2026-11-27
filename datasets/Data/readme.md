# Evaluation dataset: code–SRS pairs

These are the four projects used to evaluate Tracelight. Each folder contains:

- `code/`: a snapshot of the project's source code at the pinned commit below;
- the project's own SRS document;
- `<project>_gold.xlsx`: our manually annotated gold standard (requirement statuses and
  primary/supporting links to code).

The frozen gold standards in JSON form, as used for scoring, are in
`TraceabilityApp/final_tests/v1/gold/`.

| Project | Original repository | Pinned commit | SRS file |
|---|---|---|---|
| Virtual-clinic | https://github.com/mishal23/virtual-clinic | `b8241e502d9bb15435477943eec26f0aac7287b6` | `Software Requirements Specification.pdf` |
| Travel-Agency-Automation-System | https://github.com/PAnuragReddy/Travel-Agency-Automation-System | `2cc23a2f3b265d97e99df8b402a92979447ab7da` | `SRS.pdf` |
| Books-Recommender-System | https://github.com/murmu21/Books-Recommender-System- | `69ed627f0fca6e4c6749336a1a159dfda80af67a` | `SRS.md` |
| ProClinic | https://github.com/24Chessman/ProClinic | `ee23cb7e8b875745e2c355f9955e24d654169345` | `ProClinicSRS.pdf` |

## Credit

The code in each `code/` folder, and the SRS documents, belong to their original
authors. They are included unchanged, only so that the evaluation can be reproduced
at exactly the commit that was annotated. All rights remain with the authors; see
each original repository for its terms (Virtual-clinic is MIT-licensed, and its
`LICENSE` file is kept in `code/`). To work with the latest version of a project,
use the original repository.

## Projects considered but not used

Two other candidate projects were reviewed and left out of the dataset:

- **NexusERP**: its SRS had evidently been written from the code (it names functions and
  states their implementation status), which would make retrieval unrealistically easy.
- **Clinic-Hospital-Management-System**: its SRS describes a web application, while the
  code is a desktop application, so most requirements could not be traced meaningfully.
