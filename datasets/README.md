# Datasets

Tracelight was developed on one dataset and tested on another, kept strictly apart.

| Folder | Role | What it contains |
|---|---|---|
| [`DevSet/library_traceability_dataset/`](DevSet/library_traceability_dataset/) | **Development set** | A small library-management system (41 components) with its own SRS (39 requirements) and a gold standard of 67 links and 92 claims. All design decisions (mapping thresholds, verifier prompt, segmentation rules) were made on this set. |
| [`Data/`](Data/) | **Test set** | Four open-source Python projects with their own SRS documents and our manually annotated gold standards (144 requirements, 238 links). Used only for evaluation. |

Results on the development set should not be read as general performance: its
specification was written carefully against a small, clean code base, so it is
much easier than the real projects in the test set.

- Development set details, gold format and checker: [`DevSet/library_traceability_dataset/README.md`](DevSet/library_traceability_dataset/README.md)
- Test set projects, pinned commits and credits: [`Data/readme.md`](Data/readme.md)
