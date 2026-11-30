# Dataset audit

Inspected actual local files at `pearl/test/data/hasc`; no assumed counts.

Found 1134 files: {'.csv': 558, '.label': 18, '.meta': 558}. Continuous activity sequences: 18 from 7 subject folders.
There are 214 labeled segments and 195 annotated activity changes. Activities: jog, skip, stDown, stUp, stay, walk.

| Directory | Subjects | CSV | Label | Meta |
|---|---:|---:|---:|---:|
| 0_sequence | 7 | 18 | 18 | 18 |
| 1_stay | 7 | 90 | 0 | 90 |
| 2_walk | 7 | 90 | 0 | 90 |
| 3_jog | 7 | 90 | 0 | 90 |
| 4_skip | 7 | 90 | 0 | 90 |
| 5_stUp | 7 | 90 | 0 | 90 |
| 6_stDown | 7 | 90 | 0 | 90 |

Structure: `<activity-directory>/person10{1..7}/HASC<number>.{csv,meta,label}` (labels only in 0_sequence).
The 540 isolated recordings in the six activity directories are inventoried but not evaluated: they are not continuous transition sequences.

## Sampling and labels

CSV has no header: timestamp, acceleration x, y, z. Units of acceleration are not declared in these files; no physical-unit conversion is inferred. Metadata declares Frequency(Hz):100. Timestamps are seconds with device-dependent origins; actual spacing varies (see dataset_sequences.csv). All evaluated timestamps are strictly increasing and all four columns finite.
Labels begin with a #targetfile line pointing to `$(projectRoot)/SampleData/0_sequence/...`, followed by start,end,activity. Metadata includes device, activity and collection context. Devices include ATR WAA-001, iPod touch 3G and iPhone3Gs. Subject folders identify 7 subjects; multiple devices/sequences within a subject must not be assumed independent.

The original parser rounds timestamps/boundaries to 3 decimals, maps each boundary to the nearest sample (first argmin on ties), and uses half-open [start,end) slices. Downsampling and normalization are commented out in the active generator.
Raw/processed observations: 213345; scored observations: 213305; unannotated under this mapping: 40. No overlap. All observations remain in estimator inputs; unannotated positions are excluded only from metrics. This fixes the original analyzer's zero-vector target at uncovered positions.
HASC1006 has 20 uncovered tail samples; HASC1017 has a 3-sample internal label gap plus one tail sample. Other sequences each have one uncovered terminal sample. No labels are fabricated.

## Sequence inventory

| Subject | Sequence | Samples | Scored | Segments | Transitions |
|---|---|---:|---:|---:|---:|
| person101 | HASC1001 | 11857 | 11856 | 12 | 11 |
| person101 | HASC1002 | 11768 | 11767 | 12 | 11 |
| person102 | HASC1003 | 12000 | 11999 | 11 | 10 |
| person102 | HASC1004 | 11843 | 11842 | 11 | 10 |
| person102 | HASC1005 | 11816 | 11815 | 11 | 10 |
| person103 | HASC1006 | 11862 | 11842 | 13 | 11 |
| person103 | HASC1007 | 11768 | 11767 | 12 | 11 |
| person104 | HASC1008 | 11857 | 11856 | 12 | 11 |
| person104 | HASC1009 | 11773 | 11772 | 12 | 11 |
| person105 | HASC1010 | 12000 | 11999 | 12 | 11 |
| person105 | HASC1011 | 11847 | 11846 | 12 | 11 |
| person105 | HASC1012 | 11743 | 11742 | 12 | 11 |
| person106 | HASC1013 | 12000 | 11999 | 12 | 11 |
| person106 | HASC1014 | 11850 | 11849 | 12 | 11 |
| person106 | HASC1015 | 11738 | 11737 | 12 | 11 |
| person107 | HASC1016 | 12000 | 11999 | 12 | 11 |
| person107 | HASC1017 | 11854 | 11850 | 12 | 11 |
| person107 | HASC1018 | 11769 | 11768 | 12 | 11 |

## Provenance assessment

Observed sequence IDs HASC1001-HASC1018 exactly match the PeARL fixed_omega configuration and the local SLWE-ALM paper's Table 3. Folder counts, labels and SampleData target paths are consistent with the HASC2010 Sample Data Project used by PeARL. This is a match of identifiers and structure, not a byte-identity certification: no original archive or upstream checksum manifest is included. The official corpus URL returned an error during this audit.
See SOURCE_AUDIT.md for the PeARL paper source and protocol differences. Full SHA-256 inventory: dataset_inventory.json. Original boundary times, processed indices, metadata and exclusions: dataset_audit.json. No original data files were modified.
