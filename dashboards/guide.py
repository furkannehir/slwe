"""Plain-language explanations shown next to the dashboard charts."""

GLOSSARY = [
    ("x[t] · observation / state", "The category number SLWE receives at step t (C0, C1, …). It is produced by "
     "preprocessing (clustering, microstate fitting or a random generator). It is not an activity, fault or eye label."),
    ("K · alphabet size", "How many different categories can occur. SLWE keeps one probability per category, so its "
     "estimate is a vector of K numbers that add up to 1."),
    ("Label / annotation", "What an outside source says was happening (walking, eyes closed, bearing fault …). Labels are "
     "used only offline, to mark segment boundaries and to score the estimate. SLWE never sees them."),
    ("Segment / regime", "A stretch of the stream with one label (real data) or one generating distribution (synthetic). "
     "A boundary between two segments is the point where we expect the distribution to change."),
    ("p̂[t] · SLWE estimate", "SLWE's current guess of how often each category appears right now. It is an exponentially "
     "weighted frequency: recent observations count more than old ones."),
    ("Reference", "The distribution the estimate is compared with. Synthetic: the true generating probabilities. "
     "Real data: the category frequencies of the clean segment, counted offline after the fact."),
    ("λ · learning coefficient", "How much of the previous estimate is kept at each step (0.99 keeps 99%). The effective "
     "memory is about 1/(1−λ) observations, i.e. ~100 for λ=0.99."),
    ("ω · noise rate", "The share of observations (synthetic) or raw sensor rows (HASC) that the noise process disturbs. "
     "This is not always the share of categories that actually change; the Noise Lab measures that separately."),
    ("TV · total variation", "Distance between two probability vectors: half the sum of absolute differences. 0 means "
     "identical, 1 means completely different."),
    ("IAE / PRIAE", "IAE adds up the TV error at every scored observation. PRIAE is the percentage by which skipping "
     "lowers that total compared with conventional SLWE (positive = skipping is better)."),
]

DATASETS = {
    "HASC": {
        "measured": "A smartphone accelerometer on a person: three acceleration values (x, y, z) about 100 times per second.",
        "observation": "One accelerometer reading → one category. The category is the nearest of K cluster centres "
                       "(BKMeans) fitted to that clean recording only.",
        "k": "4–10 per recording, taken from PeARL's saved per-recording configuration (chosen there with the "
             "Davies–Bouldin score). Each recording has its own clusters, so C2 in HASC1001 and C2 in HASC1011 are unrelated.",
        "labels": "Six activities: stay, walk, jog, skip (the human movement, not algorithmic skipping), stUp, stDown.",
        "segments": "18 continuous recordings from 7 people, each ≈ 2 minutes with 10–11 activity changes (195 in total).",
        "reference": "Clean category frequencies inside each annotated segment, computed offline. Noisy runs are scored "
                     "against the clean reference.",
        "noise": "20% of raw accelerometer rows receive added Uniform(min, max) noise per axis, then are re-assigned to "
                 "the clean cluster centres. In practice 13.5–17% of the categories change.",
        "caveats": "Clusters are fitted on the whole recording (not fully online). A label change need not change the "
                   "category frequencies much, and frequencies can drift inside one activity.",
    },
    "HAPT": {
        "measured": "A smartphone (Samsung Galaxy S II) on the waist: three acceleration values in g, 50 times per second.",
        "observation": "One accelerometer reading → one category, prepared exactly like HASC (BKMeans m=4, "
                       "random_state=0, fitted per recording).",
        "k": "4–10 per recording, the lowest Davies–Bouldin index (the same search reproduces 15 of HASC's 18 K values).",
        "labels": "Six activities (walking, upstairs, downstairs, sitting, standing, lying) and six short postural "
                  "transitions (stand-to-sit, sit-to-lie, …), labelled from video.",
        "segments": "61 recordings from 30 people, ≈ 6–8 minutes each with about 20 labelled intervals; samples between "
                    "intervals are unlabelled and not scored.",
        "reference": "Clean category frequencies inside each labelled interval.",
        "noise": "No noise in the source. The experiments add the HASC raw-signal noise (20%).",
        "caveats": "Postural transitions last only 2–5 seconds, so their reference is estimated from few samples. "
                   "Not used for any tuning: the skipping settings were frozen on HASC and CWRU before it was added.",
    },
    "CWRU": {
        "measured": "Vibration of an electric motor's drive-end bearing, sampled at a nominal 12 kHz.",
        "observation": "Two consecutive vibration samples → one category: the nearest of 27 saved two-dimensional "
                       "cluster centres (the EMC paper's alphabet, BKMeans, chosen by the Davies–Bouldin score).",
        "k": "27, one shared model for every scenario, so C11 means the same vibration-pair shape everywhere.",
        "labels": "Bearing condition (normal, or inner-race fault of 0.007–0.028 in) and motor load (0–3 HP).",
        "segments": "28 constructed scenarios: 6,000-symbol excerpts from different recordings joined end to end. "
                    "The change points are artificial joins, not a fault developing while the motor runs.",
        "reference": "Clean category frequencies of each joined excerpt.",
        "noise": "No noise was added in the thesis experiments. The Noise Lab can add category replacement noise "
                 "hypothetically.",
        "caveats": "The 27-centre model was trained on load-0 inner-race data that may overlap the evaluated excerpts.",
    },
    "EEG Eye State": {
        "measured": "One EEG recording with 14 channels for ≈117 s, plus an eye-open/closed label taken from video.",
        "observation": "One 14-channel row → one of 8 fitted EEG microstate maps (ModKMeans), then smoothed. "
                       "Rejected edge samples (raw −1) are shown as C7.",
        "k": "8 maps, fixed in the EMC preprocessing code. Only five are actually occupied after smoothing.",
        "labels": "Eye open (0) or closed (1); 23 label changes.",
        "segments": "One continuous recording split at each eye-label change.",
        "reference": "Clean category frequencies inside each eye-label run.",
        "noise": "No noise was added in the thesis experiments. The Noise Lab can add category replacement noise "
                 "hypothetically.",
        "caveats": "Maps are fitted on the whole recording and smoothing uses future samples. An eye-label change need "
                   "not change the microstate frequencies.",
    },
    "Synthetic": {
        "measured": "Nothing physical: categories drawn by a random generator.",
        "observation": "One random draw from the current regime's probability vector.",
        "k": "3, chosen directly in the benchmark configuration.",
        "labels": "None. The generator knows the true regime and its probabilities.",
        "segments": "Three regimes of 300 draws: [0.80, 0.15, 0.05] → [0.10, 0.80, 0.10] → [0.15, 0.10, 0.75].",
        "reference": "The true generating probabilities, also for noisy runs.",
        "noise": "Each draw is replaced with probability 0.20 by one of the other two categories, chosen uniformly.",
        "caveats": "Draws are independent and changes are abrupt, unlike the real sensor streams.",
    },
}

CHART = {
    "raw": ("What you see: the original measurements before any preprocessing. Each line is one sensor channel; "
            "dashed vertical lines are annotated boundaries.",
            "Look for: whether the signal visibly changes character at a boundary. If the raw signal barely changes, "
            "the categories derived from it cannot change much either."),
    "categories": ("What you see: the exact category SLWE receives at every step. Each horizontal bar is a run of the "
                   "same category; shaded bands are labelled segments.",
                   "Look for: long runs (strong time dependence), and whether the mix of categories changes at the "
                   "boundaries. The same category appearing in several activities shows that a state is not a label."),
    "frequency": ("What you see: how many times each category occurs in the selected range.",
                  "Look for: dominant categories. Select one segment in the sidebar to see that segment's distribution "
                  "– this is close to what the offline scoring reference contains for real data."),
    "rolling": ("What you see: the category shares inside a sliding window of recent observations, counted directly "
                "from the data (not SLWE).",
                "Look for: how much the shares wobble inside one segment compared with the jump at a boundary. Large "
                "wobbles inside a segment are what makes the skipping detector fire at the wrong time."),
    "runs": ("What you see: how long the stretches of one repeated category are.",
             "Look for: many long runs mean neighbouring observations are not independent. 50 such observations carry "
             "less information than 50 independent draws, which is a key difference from the synthetic data."),
    "generating": ("What you see: the true probabilities the synthetic generator used at each step.",
                   "Look for: the abrupt jumps at the regime changes – this is the ideal case skipping was designed for."),
    "state_label": ("What you see: for each label (row), how its observations are spread over the categories (columns). "
                    "Each row adds up to 100%.",
                    "Look for: rows spread over several columns (one label → several states) and columns filled in several "
                    "rows (one state → several labels). Both show why SLWE estimates categories, not activities."),
    "target": ("What you see: for each selected state, the probability the experiments treat as correct at every "
               "step (thick steps), and how often that state actually appeared among the most recent observations "
               "(thin line). This is the 'state graph': where the labels say what happened, this says how likely each "
               "category was.",
               "Look for: the size of the step at each boundary (how much the state probabilities really change when "
               "the label changes) and how far the thin line wanders around the step inside a segment. Small steps with "
               "large wandering are hard cases for any change detector."),
    "estimates": ("What you see: for each selected state, the target probability (thick, faded), conventional SLWE "
                  "(dashed) and the skipping estimator (solid). Triangles at the top mark executed skips.",
                  "Look for: after a boundary, the solid line should reach the new target sooner than the dashed one. A "
                  "skip inside a segment that pushes the solid line away from the target is a harmful skip."),
    "noise_stream": ("What you see: the clean category stream (top) and the same stream after noise (bottom). Red marks "
                     "show observations whose category actually changed.",
                     "Look for: how noise breaks long runs into short pieces. Rows hit by noise but unchanged are not marked."),
    "noise_signal": ("What you see: one accelerometer axis before (grey) and after (blue) the added noise. Only the "
                     "selected rows are disturbed.",
                     "Look for: the size of the spikes compared with the normal signal range. A spike moves the point in "
                     "3-D space; whether its category changes depends on how far it lands from the other cluster centres."),
    "confusion": ("What you see: for each clean category (row), where its observations end up after noise (columns), "
                  "as row percentages. The diagonal is 'unchanged'.",
                  "Look for: off-diagonal cells that are much larger than others. For category replacement noise they are "
                  "equal; for HASC signal noise some clusters attract most of the changed points, so the noise also shifts "
                  "the distribution in a systematic direction."),
    "segment_freq": ("What you see: the selected segment's category shares in the clean data (grey) and after noise "
                     "(blue). The scoring reference is the grey bars.",
                     "Look for: the gap between the bars. Even a perfect estimator of the noisy stream keeps this gap as "
                     "error – the 'noise floor' that skipping cannot remove."),
    "rate_curve": ("What you see: as the noise rate ω grows, the share of categories that really change (blue), "
                   "and the diagonal where the two would be equal (grey).",
                   "Look for: HASC lies below the diagonal because disturbed rows can stay in their cluster. Synthetic "
                   "noise lies on the diagonal by construction."),
    "change_curve": ("What you see: the average size of the distribution change at the boundaries (blue) and the "
                     "average noise floor (orange), both as TV distance, for each noise rate.",
                     "Look for: noise shrinks the change the detector can see and raises the error nobody can remove. "
                     "Where the blue line approaches the orange one, a change is hard to tell apart from noise."),
}

SWEEP = {
    "intro": (
        "This page runs the same estimator configuration on the same recordings at several noise levels. For each "
        "noise rate the clean stream is corrupted, conventional SLWE and the skipping estimator process the identical "
        "noisy stream, and both are scored against the clean reference – exactly as in the thesis experiments. "
        "Nothing is saved to the Experiment Runner history."
    ),
    "theory": [
        ("Changes look smaller", "Noise moves every observed distribution towards uniform. For category replacement "
         "noise, the difference between two regimes shrinks by the factor 1 − ωK/(K−1). With K=3 and ω=0.2 a change "
         "keeps only 70% of its size, so the detector statistic is smaller and the first skip comes later."),
        ("More random movement", "Noise adds short, random category switches. The SLWE trajectory wobbles more, so the "
         "detector fires more often for reasons that are not real changes."),
        ("An error floor skipping cannot remove", "Scoring uses the clean reference, but the estimators only see noisy "
         "data. The difference between clean and noisy frequencies stays as error however fast an estimator adapts. "
         "Skipping only shortens transitions, so its relative gain (PRIAE) should fall as this floor grows."),
        ("A point of no information", "For category replacement noise at ω = (K−1)/K every regime looks uniform "
         "(ω≈0.67 for K=3). Any benefit of skipping should disappear around there."),
    ],
    "priae": ("What you see: PRIAE for the whole sequence and for the first 100 observations after each boundary.",
              "Look for: how quickly the benefit shrinks as ω grows, and where it crosses zero (skipping stops helping)."),
    "error": ("What you see: average error per observation for conventional SLWE and for skipping, and the noise "
              "floor – the error that would remain even with perfect knowledge of the noisy segment frequencies.",
              "Look for: the gap between SLWE and skipping (what skipping gains) compared with the floor (what nobody "
              "can gain). As noise grows, the floor takes over a larger share of the total error."),
    "skips": ("What you see: how many skips are executed per 1,000 observations, and what share of the scored skips "
              "immediately made the estimate worse.",
              "Look for: whether noise produces more triggers, and whether those extra triggers are mostly harmful."),
    "timing": ("What you see: the median delay from a boundary to the first skip, and the share of boundaries that "
               "received any skip before the next boundary.",
               "Look for: later and rarer first skips as ω grows – the change becomes harder to detect."),
    "changed": ("What you see: the nominal noise rate against the share of categories that actually changed.",
                "Look for: for HASC signal noise the actual share is lower than ω; for category replacement it is equal."),
}
