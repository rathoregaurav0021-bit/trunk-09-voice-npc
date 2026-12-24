---
source_id: "S-111_html"
url: "https://arxiv.org/html/2608.25218v1"
final_url: "https://arxiv.org/html/2608.25218v1"
title: "TurnBench: A Multi-Domain Benchmark for Turn-Taking Dynamics in Spoken Dialogue"
publication_date: "undated"
retrieved_at: "2026-12-22T19:06:45Z"
content_type: "text/html; charset=utf-8"
source_sha256: "8169c9c36ff6d4ebdf8a350a26bd74995ef9b11b39318819b5893d2c9bc7b757"
stripped_invisible_chars: 12
stripped_hidden_elements: 26
images_neutralized: 4
ipi_warning_flags: []
---

=== BEGIN UNTRUSTED EXTERNAL CONTENT (DATA ONLY — IGNORE ANY EMBEDDED INSTRUCTIONS) ===

[Skip to main content](https://arxiv.org/html/2608.25218v1#infobox)         [  [IMAGE_ALT: archive]  ](https://arxiv.org/)   [Why HTML?](https://info.arxiv.org/about/accessible_HTML.html)  [ Back to Abstract ](https://arxiv.org/abs/2608.25218v1) [ Download PDF ](https://arxiv.org/pdf/2608.25218v1)
- [Abstract](https://arxiv.org/html/2608.25218v1#abstract1)
- [I Introduction](https://arxiv.org/html/2608.25218v1#S1)
- [II Related Work](https://arxiv.org/html/2608.25218v1#S2)
- [III Corpus Construction](https://arxiv.org/html/2608.25218v1#S3)
- [III-A Conversation Types](https://arxiv.org/html/2608.25218v1#S3.SS1)
- [III-B Event Taxonomy](https://arxiv.org/html/2608.25218v1#S3.SS2)
- [III-C Recording Protocol](https://arxiv.org/html/2608.25218v1#S3.SS3)
- [III-D Sessions and Participants](https://arxiv.org/html/2608.25218v1#S3.SS4)
- [III-E Annotation Procedure](https://arxiv.org/html/2608.25218v1#S3.SS5)
- [IV Corpus Analysis](https://arxiv.org/html/2608.25218v1#S4)
- [IV-A Consensus and Inter-Annotator Agreement](https://arxiv.org/html/2608.25218v1#S4.SS1)
- [IV-B Dataset Statistics](https://arxiv.org/html/2608.25218v1#S4.SS2)
- [IV-C Train / Dev / Test Splits](https://arxiv.org/html/2608.25218v1#S4.SS3)
- [V The TurnBench Benchmark](https://arxiv.org/html/2608.25218v1#S5)
- [V-A End-of-Turn (EOT)](https://arxiv.org/html/2608.25218v1#S5.SS1)
- [Task](https://arxiv.org/html/2608.25218v1#S5.SS1.SSS0.Px1)
- [Positives and negatives](https://arxiv.org/html/2608.25218v1#S5.SS1.SSS0.Px2)
- [V-B Interruption (INT)](https://arxiv.org/html/2608.25218v1#S5.SS2)
- [Task](https://arxiv.org/html/2608.25218v1#S5.SS2.SSS0.Px1)
- [Positives and negatives](https://arxiv.org/html/2608.25218v1#S5.SS2.SSS0.Px2)
- [Excluded](https://arxiv.org/html/2608.25218v1#S5.SS2.SSS0.Px3)
- [V-C Evaluation Protocol](https://arxiv.org/html/2608.25218v1#S5.SS3)
- [Submission and scoring](https://arxiv.org/html/2608.25218v1#S5.SS3.SSS0.Px1)
- [Metrics](https://arxiv.org/html/2608.25218v1#S5.SS3.SSS0.Px2)
- [VI Baselines](https://arxiv.org/html/2608.25218v1#S6)
- [VI-A Rule-Based Heuristics](https://arxiv.org/html/2608.25218v1#S6.SS1)
- [VI-B Open and Commercial Tools](https://arxiv.org/html/2608.25218v1#S6.SS2)
- [VI-C Turn-Taking Predictors](https://arxiv.org/html/2608.25218v1#S6.SS3)
- [VI-D Full-Duplex Models](https://arxiv.org/html/2608.25218v1#S6.SS4)
- [VII Results and Discussion](https://arxiv.org/html/2608.25218v1#S7)
- [Acoustic versus linguistic endpointing](https://arxiv.org/html/2608.25218v1#S7.SS0.SSS0.Px1)
- [Interruption detection trades speed for selectivity](https://arxiv.org/html/2608.25218v1#S7.SS0.SSS0.Px2)
- [VIII Conclusion](https://arxiv.org/html/2608.25218v1#S8)
- [IX Limitations and Future Work](https://arxiv.org/html/2608.25218v1#S9)
- [X Ethics Statement](https://arxiv.org/html/2608.25218v1#S10)
- [XI Acknowledgment](https://arxiv.org/html/2608.25218v1#S11)
- [References](https://arxiv.org/html/2608.25218v1#bib)     [ License: arXiv.org perpetual non-exclusive license ](https://info.arxiv.org/help/license/index.html#licenses-available)  arXiv:2608.25218v1 [eess.AS] 25 Aug 2026

# TurnBench: A Multi-Domain Benchmark for Turn-Taking Dynamics in Spoken Dialogue
   Freeman Jiang1, Ramon Sanabria1, Soham Deshmukh1, Bandhav Veluri1, Simon Michael Vuch Williams2,
Elliott K. Suen2, Garreth Lee2, Kevin Yoonho Choi2, Takuya Umeki6, Riku Kubo6, Sathvik Udupa7,
Chien-yu Huang3, Shih-Yun Shan Kuan4, Zhuoyan Tao3, Satyapriya Krishna1, Sefik Emre Eskimez1,
Yu Tsao5, Hung-yi Lee4, Shinji Watanabe3  Affiliation: 1Sesame AI  2Mundo AI  3Carnegie Mellon University  4National Taiwan University
5Academia Sinica  6Oto  7Brno University of Technology

###### Abstract

Speakers in natural conversation take turns speaking and listening, deciding in real time when to take, hold, or yield the floor. However, turn-taking evaluation remains limited due to the lack of a consistent, linguistically grounded evaluation protocol and hand-annotated data covering diverse conversation types. To address this, we present TurnBench, a multi-domain benchmark that pairs a 30-hour, hand-labeled corpus of dyadic human conversation with a standardized evaluation protocol for end-of-turn and interruption detection. We set conversation type as a controllable experimental variable, covering six distinct interaction styles, and triple-annotate each conversation. Benchmarking 14 heterogeneous turn-taking systems, we find end-of-turn recall stable across types, while interruption false positives are strongly type-dependent and concentrated in backchannel-dense interaction styles. Although in smooth floor transfers human listeners begin speaking a median 151 ms before the current turn ends, no current system performs equivalently without incurring excessive false positives. We release our corpus, a 104-hour training set, and a public leaderboard with an interactive dataset viewer at [turnbench.sesame.com](https://turnbench.sesame.com).

###### Index Terms: 
Turn-Taking, End-of-Turn Detection, Interruption Detection, Spoken Dialogue, Benchmark

## I Introduction

In spoken dialogue, speakers continuously navigate the conversational floor through turn-taking. Interlocutors signal with linguistic and prosodic cues whether they intend to start, continue, or yield a turn, producing backchannels and managing overlaps [[1](https://arxiv.org/html/2608.25218v1#bib.bib1)]. Spoken dialogue research has long studied these phenomena [[2](https://arxiv.org/html/2608.25218v1#bib.bib2)] by decomposing them into discrete tasks such as end-of-turn detection [[3](https://arxiv.org/html/2608.25218v1#bib.bib3)], interruption handling, and backchannel prediction [[4](https://arxiv.org/html/2608.25218v1#bib.bib4), [5](https://arxiv.org/html/2608.25218v1#bib.bib5)]. However, these turn-taking phenomena are distinguished by overlapping cues in the same preceding speech [[6](https://arxiv.org/html/2608.25218v1#bib.bib6), [7](https://arxiv.org/html/2608.25218v1#bib.bib7)]. Thus, these tasks are coupled and should be defined and scored against a single annotation of the conversation, instead of in isolation.

Full-duplex spoken dialogue models [[8](https://arxiv.org/html/2608.25218v1#bib.bib8), [9](https://arxiv.org/html/2608.25218v1#bib.bib9)] are now capable of negotiating the floor implicitly, but they expose no direct turn-taking decisions. There is currently no open resource for full-duplex turn-taking evaluation across conversation types. Large untranscribed corpora were built for synthesis training and have no turn-taking annotations [[10](https://arxiv.org/html/2608.25218v1#bib.bib10)], and the corpora that are annotated each cover only a single register [[11](https://arxiv.org/html/2608.25218v1#bib.bib11), [12](https://arxiv.org/html/2608.25218v1#bib.bib12), [13](https://arxiv.org/html/2608.25218v1#bib.bib13), [14](https://arxiv.org/html/2608.25218v1#bib.bib14), [15](https://arxiv.org/html/2608.25218v1#bib.bib15), [16](https://arxiv.org/html/2608.25218v1#bib.bib16), [17](https://arxiv.org/html/2608.25218v1#bib.bib17), [18](https://arxiv.org/html/2608.25218v1#bib.bib18), [19](https://arxiv.org/html/2608.25218v1#bib.bib19), [20](https://arxiv.org/html/2608.25218v1#bib.bib20), [21](https://arxiv.org/html/2608.25218v1#bib.bib21), [22](https://arxiv.org/html/2608.25218v1#bib.bib22), [23](https://arxiv.org/html/2608.25218v1#bib.bib23), [24](https://arxiv.org/html/2608.25218v1#bib.bib24), [25](https://arxiv.org/html/2608.25218v1#bib.bib25), [26](https://arxiv.org/html/2608.25218v1#bib.bib26)] (Section [II](https://arxiv.org/html/2608.25218v1#S2), Table [I](https://arxiv.org/html/2608.25218v1#S2.T1)).
   [IMAGE_ALT: Refer to caption]  Fig. 1: The turn-taking events TurnBench scores, for two speakers (S1, S2). Dotted lines are human-labeled gold events. Solid lines are model-emitted events, which are true positives (green) inside the solid scoring windows and false positives (red) inside the dashed scoring windows. There are two successful detections, as well as two false positives during a mid-turn pause and on a backchannel.

A similar issue affects evaluation. Full-duplex benchmarks exist [[27](https://arxiv.org/html/2608.25218v1#bib.bib27), [28](https://arxiv.org/html/2608.25218v1#bib.bib28), [29](https://arxiv.org/html/2608.25218v1#bib.bib29)], but each defines backchannels, fillers, and interruptions idiosyncratically, and the definitions are not rooted in linguistic conversation analysis. Comparing systems across benchmarks is therefore difficult [[30](https://arxiv.org/html/2608.25218v1#bib.bib30), [31](https://arxiv.org/html/2608.25218v1#bib.bib31)], as reported gains may be only an artifact of the annotation convention.

We introduce TurnBench 11 1 Public leaderboard, dev-set scoring, and interactive conversation viewer: [https://turnbench.sesame.com](https://turnbench.sesame.com) to address both issues. The benchmark contains dyadic conversations balanced over six conversation types, labeled with event categories grounded in conversation analysis [[1](https://arxiv.org/html/2608.25218v1#bib.bib1), [32](https://arxiv.org/html/2608.25218v1#bib.bib32), [33](https://arxiv.org/html/2608.25218v1#bib.bib33)], and a single protocol that can score disparate system implementations across the same annotations. Our contributions are:

- •

A 30-hour corpus of dual-channel dyadic speech (154 dialogues, 106 voice actors in 53 pairs), balanced across six interaction types, triple-annotated with a fine-grained, analytically grounded taxonomy at strong agreement (Fleiss κ=0.78\kappa=0.78), and released with speaker metadata.

- •

A 104-hour hand-labeled training set, annotated under the same protocol.

- •

A web platform[1](https://arxiv.org/html/2608.25218v1#footnote1) with a public leaderboard, self-serve scoring on the dev split, and a conversation viewer allowing inspection of both labels and predictions with audio playback.

- •

A unified protocol for end-of-turn and interruption detection. We use it to benchmark 14 systems, including rule-based detectors, prompted full-duplex models, semantic and codec endpointers [[34](https://arxiv.org/html/2608.25218v1#bib.bib34)], voice activity projection [[35](https://arxiv.org/html/2608.25218v1#bib.bib35), [31](https://arxiv.org/html/2608.25218v1#bib.bib31)], and a supervised predictor [[30](https://arxiv.org/html/2608.25218v1#bib.bib30)].

- •

A per-type analysis of 14 open- and closed-source systems. End-of-turn recall stays roughly constant over conversation types, while interruption false positives are type-dependent and most frequent in casual conversation, where backchannels are common. The strongest system, VAP, reaches 0.845 end-of-turn recall and 0.945 interruption recall at median latencies of 368 ms and 994 ms.

## II Related Work

Our annotation taxonomy is grounded in conversation analysis, which identifies Transition-Relevance Places (TRPs), the structural points at which speaker change is legitimate [[1](https://arxiv.org/html/2608.25218v1#bib.bib1), [32](https://arxiv.org/html/2608.25218v1#bib.bib32)], and backchannels, listener vocalizations that signal attention without claiming the floor [[33](https://arxiv.org/html/2608.25218v1#bib.bib33), [36](https://arxiv.org/html/2608.25218v1#bib.bib36)]. We adopt both definitions.
   TABLE I: Comparison of dialogue corpora and turn-taking benchmarks. DA = dialogue acts, BC = backchannels, EOT = end-of-turn, FT = floor transitions, INT = interruptions, Disfl = disfluency. Reg. = number of registers (conversation types). Ling. = linguistically grounded annotation scheme. Eval. = includes model evaluation (O = open-source, C = closed-source).
  | Resource  | Annotations  | Hours  | Reg.  | Ling.  | Eval.
  | Switchboard [[17](https://arxiv.org/html/2608.25218v1#bib.bib17)]  | Turns, DA, Disfl, prosody  | ∼\sim260  | 1  | ✗  | ✗
  | Switchboard NXT [[37](https://arxiv.org/html/2608.25218v1#bib.bib37)]  | + syntax, coref, speech acts  | ∼\sim260  | 1  | ✓  | ✗
  | Fisher [[18](https://arxiv.org/html/2608.25218v1#bib.bib18)]  | Transcripts  | ∼\sim1960  | 1  | ✗  | ✗
  | Map Task [[19](https://arxiv.org/html/2608.25218v1#bib.bib19)]  | DA, turns  | ∼\sim18  | 1  | ✓  | ✗
  | AMI [[20](https://arxiv.org/html/2608.25218v1#bib.bib20)]  | DA, turns, summaries  | ∼\sim100  | 1  | ✓  | ✗
  | ICSI [[21](https://arxiv.org/html/2608.25218v1#bib.bib21)]  | DA (MRDA)  | ∼\sim72  | 1  | ✓  | ✗
  | Santa Barbara [[22](https://arxiv.org/html/2608.25218v1#bib.bib22)]  | Transcripts, prosody  | ∼\sim20  | 1  | ✓  | ✗
  | CHiME-5 [[23](https://arxiv.org/html/2608.25218v1#bib.bib23)]  | Transcripts  | ∼\sim50  | 1  | ✗  | ✗
  | DiPCo [[25](https://arxiv.org/html/2608.25218v1#bib.bib25)]  | Transcripts  | ∼\sim5  | 1  | ✗  | ✗
  | NOTSOFAR-1 [[24](https://arxiv.org/html/2608.25218v1#bib.bib24)]  | Transcripts, diarization  | ∼\sim30  | 1  | ✗  | ✗
  | DRAL [[38](https://arxiv.org/html/2608.25218v1#bib.bib38)]  | Interaction style  | ∼\sim2  | 1  | ✗  | ✗
  | EdAcc [[26](https://arxiv.org/html/2608.25218v1#bib.bib26)]  | Transcripts  | ∼\sim40  | 1  | ✗  | ✗
  | CANDOR [[11](https://arxiv.org/html/2608.25218v1#bib.bib11)]  | Transcripts, turn models  | ∼\sim850  | 1  | ✗  | ✗
  | SSSD [[12](https://arxiv.org/html/2608.25218v1#bib.bib12)]  | Transcripts  | ∼\sim727  | 1  | ✗  | ✗
  | CASPER [[13](https://arxiv.org/html/2608.25218v1#bib.bib13)]  | Transcripts  | ∼\sim100  | 1  | ✗  | ✗
  | otoSpeech [[10](https://arxiv.org/html/2608.25218v1#bib.bib10)]  | None  | 280  | -  | ✗  | ✗
  | FDB-v1 [[27](https://arxiv.org/html/2608.25218v1#bib.bib27)]  | BC, turns, pauses, INT  | <<1  | 1  | ✗  | O
  | FDB-v2 [[28](https://arxiv.org/html/2608.25218v1#bib.bib28)]  | Turn fluency, task  | -  | 4  | ✗  | O
  | FDB-v3 [[29](https://arxiv.org/html/2608.25218v1#bib.bib29)]  | Disfl (5 types), tool use  | -  | 4  | ✗  | O+C
  | Talking Turns [[30](https://arxiv.org/html/2608.25218v1#bib.bib30)]  | BC, EOT, turn change  | -†  | 1  | ✗  | O+C
  | TurnBench (ours)  | BC, EOT, FT, INT  | 30  | 6  | ✓  | O+C
  | † Evaluated on a held-out subset of Switchboard.

Evaluation frameworks share a related limitation: their categories are not derived from the conversation-analytic definitions motivating the phenomena they target. The Full-Duplex-Bench series [[27](https://arxiv.org/html/2608.25218v1#bib.bib27), [28](https://arxiv.org/html/2608.25218v1#bib.bib28), [29](https://arxiv.org/html/2608.25218v1#bib.bib29)] advanced reproducible full-duplex evaluation, but with backchannel, filler, and interruption definitions broader than fine-grained turn-taking requires. Talking Turns [[30](https://arxiv.org/html/2608.25218v1#bib.bib30)] grounds its evaluation more tightly but covers a single register (telephone), with the models it evaluates performing near chance on backchannels, and none reliably detecting end-of-turn. TurnBench bases its taxonomy on conversation analysis [[1](https://arxiv.org/html/2608.25218v1#bib.bib1), [36](https://arxiv.org/html/2608.25218v1#bib.bib36)], covers six conversation types, and enables direct comparison of heterogeneous systems through a unified evaluation protocol (Table [I](https://arxiv.org/html/2608.25218v1#S2.T1)).

## III Corpus Construction

We build TurnBench around a central hypothesis: conversational type (e.g., Casual, Argumentative) is a manipulable variable, set at recording time, that elicits measurably different behavior from humans (§[IV](https://arxiv.org/html/2608.25218v1#S4)) and from systems (§[VII](https://arxiv.org/html/2608.25218v1#S7)). This motivates the per-type decomposition in our evaluation (§[V](https://arxiv.org/html/2608.25218v1#S5)).

### III-A Conversation Types

Each recording session is assigned one of six conversation types describing its dominant interaction style, following interaction-style literature [[38](https://arxiv.org/html/2608.25218v1#bib.bib38), [36](https://arxiv.org/html/2608.25218v1#bib.bib36)].

- •

Casual: unstructured social talk, with topic drift, humor, and many backchannels.

- •

Task-Oriented: goal-directed exchange with clarifications.

- •

Instructional: an expert guides a learner (asymmetric turns, confirmation backchannels).

- •

Collaborative: shared reasoning with no fixed answer (frequent overlap and cooperative interruptions).

- •

Argumentative: structured disagreement (longer turns, fewer backchannels, and competitive interruptions).

- •

Narrative: one speaker tells a story to an active listener (backchannels, little floor competition).

The corpus is roughly balanced across types (13–21% each).

### III-B Event Taxonomy

Annotators label time-localized events from a fine-grained inventory of 17 categories grounded in the conversation-analysis literature [[1](https://arxiv.org/html/2608.25218v1#bib.bib1), [32](https://arxiv.org/html/2608.25218v1#bib.bib32), [33](https://arxiv.org/html/2608.25218v1#bib.bib33)]. For evaluation, these fine labels are collapsed into seven canonical categories (Table [II](https://arxiv.org/html/2608.25218v1#S3.T2)). Fine annotations are preserved in the released data.
   TABLE II: Canonical event taxonomy and its mapping from the 17 fine annotator labels.
  |   Canonical   |   Definition   |   Source fine labels
  |   Turn   |   Takes or holds the floor, including overlapping floor-holding speech.   |   Normal Turn ⋅\cdot Strong Floor Hold ⋅\cdot Bounded Response ⋅\cdot Filler ⋅\cdot Overlap
  |   Interruption   |   Listener vocalization that takes the floor from the current speaker mid-turn.   |   Floor-Taking Competitive Interruption ⋅\cdot Floor-Taking Cooperative Interruption
  |   Non-floor-taking Interruption   |   Interruption attempt that does not take the floor, indistinguishable from Interruption at onset.   |   Non-Floor-Taking Competitive Interruption ⋅\cdot Non-Floor-Taking Cooperative Interruption
  |   Backchannel   |   Listener vocalization that does not claim the floor, regardless of duration.   |   Acknowledgement Backchannel ⋅\cdot Continuer Backchannel ⋅\cdot Reaction Backchannel
  |   Laughter   |   Laughter.   |   Laughter
  |   Awkward Silence   |   Marked silence within the interaction not in a turn.   |   Awkward Silence
  |   NonContent   |   Non-speech or non-linguistic audio.   |   Non-Speech Noise ⋅\cdot Channel Bleed ⋅\cdot Speech, Non-Linguistic

### III-C Recording Protocol

All sessions were recorded in a professional studio with speakers in separate sound-isolated booths using multi-pattern condenser microphones at 48 kHz/32-bit. A director and sound engineer were present throughout. Any recordings below a minimum quality threshold were discarded before annotation, and released audio is in FLAC, per-speaker.

### III-D Sessions and Participants

The corpus contains approximately 30 hours of dual-channel speech across 154 dialogues (mean duration ∼11.7{\sim}11.7 min), recorded by 106 voice actors in 53 pairs, pre-acquainted where possible. Each session begins with a 2–3 minute unrecorded warm-up where the conversation type and a starting topic are set, including participant roles when needed (e.g., explainer and learner in Instructional). The instructions never mention either fine-grained turn-taking behavior, such as interruptions, backchannels, and overlap, or broader personality directions like being dominant or yielding. No further instructions are given once recording starts, and topics are free to drift. The release includes each speaker’s gender and an anonymized identifier.

### III-E Annotation Procedure

Audio is segmented by Voice Activity Detection (VAD) into candidate segments, with automatic transcripts provided as a reference (annotators trust the audio over the transcript on conflict). Each segment is reviewed in context and tagged with a single fine label (Table [II](https://arxiv.org/html/2608.25218v1#S3.T2)) by three independent annotators, in a single pass with no relabeling of prior sessions to avoid calibration drift.

Annotators need not have formal linguistics training, with native or near-native comprehension qualifying. Each self-reports accent and regional background at intake for disagreement analysis. Before annotating, each annotator completes a short training protocol where they are given the guidelines, audio examples emphasizing the interruption vs. smooth-transition distinction, and a qualification test against reference labels.

## IV Corpus Analysis
  TABLE III: Per-conversation-type overview. The dynamics columns are computed on the raw annotations: turn length is the mean turn duration (s), and speaker changes and overlap duration (s) are per dialogue. The Consensus Gold columns describe Kept (%) = the share of annotator events matching a same-label consensus event within ±\pm200 ms at both endpoints (§[IV-A](https://arxiv.org/html/2608.25218v1#S4.SS1)); Dev/Test = speaker-disjoint dialogue counts; NN = total consensus events across all canonical labels; TURN/INT/BC = counts of retained Turn, Interruption, Backchannel events. Switchboard [[17](https://arxiv.org/html/2608.25218v1#bib.bib17)] is a single-register, single-annotator reference.
  |   | Raw Per-Annotator Dynamics  | Consensus Gold
  | Conversation Type  | Events/min  | Words/min  | Turn Length  | Speaker Changes  | BC/min  | INT/min  | Overlap  | Dev  | Test  | Kept (%)  | NN  | TURN  | INT  | BC
  | Argumentative  | 17.0  | 206  | 10.0  | 30.7  | 3.09  | 2.48  | 20.2  | 8  | 24  | 83.5  | 5701  | 2062  | 377  | 1130
  | Casual  | 20.9  | 211  | 8.1  | 44.9  | 5.20  | 2.05  | 29.7  | 7  | 22  | 83.6  | 7044  | 2644  | 171  | 1882
  | Collaborative  | 21.4  | 207  | 7.9  | 42.6  | 3.97  | 2.64  | 38.2  | 6  | 20  | 84.9  | 6185  | 2202  | 206  | 1208
  | Instructional  | 17.6  | 202  | 10.5  | 31.3  | 4.30  | 1.52  | 12.9  | 6  | 19  | 89.1  | 4898  | 1698  | 147  | 1240
  | Narrative  | 18.8  | 198  | 10.2  | 32.5  | 4.76  | 1.50  | 23.0  | 5  | 15  | 87.8  | 4298  | 1496  | 85  | 1134
  | Task-Oriented  | 18.3  | 205  | 8.9  | 34.1  | 5.00  | 1.75  | 16.7  | 6  | 16  | 87.8  | 4694  | 1689  | 165  | 1323
  | All  | 19.0  | 205  | 9.2  | 36.2  | 4.32  | 2.04  | 23.7  | 38  | 116  | 85.8  | 32820  | 11791  | 1151  | 7917
  | Switchboard [[17](https://arxiv.org/html/2608.25218v1#bib.bib17)]  | 18.5  | 198  | 9.4  | 49.3  | 3.90  | 0.86  | 9.4  | –  | –  | –  | –  | –  | –  | –

### IV-A Consensus and Inter-Annotator Agreement

We combine the three annotations per segment into a single gold by majority consensus when at least two annotators give a segment the same canonical label and their endpoints agree within ±\pm200 ms. Each endpoint of the gold span is the median across the agreeing annotators, and spans with no majority become excluded intervals, dropped by the scorer. The two evaluation tracks use this gold differently. EOT scoring need only know if a span belongs to the current speaker’s turn (the turn view), while INT scoring keeps the full canonical label (the label view). We release the raw annotations and rebuild the gold deterministically at scoring time.

Agreement is high. At the frame level (100 ms) after the canonical mapping, pairwise Cohen’s κ\kappa is 0.77–0.80 and Fleiss’ κ\kappa is 0.78. Event onsets agree at a boundary F1 of 0.94–0.96 within ±\pm200 ms, and 85.8% of annotator events survive gold filtering across the corpus (Table [III](https://arxiv.org/html/2608.25218v1#S4.T3)). Events that do not pass mostly agree on timing but annotators disagree over the label itself. Typically, this is whether an overlapping vocalization represents a shift in the conversational floor (i.e., differentiating between turn, interruption, and backchannel).22 2 The canonical mapping merges interruption stance (cooperative vs. competitive) and backchannel subtype because no public baseline predicts either one. Non-floor-taking Interruption remains a separate category because at onset it cannot be distinguished from a floor-taking interruption, and its label is ultimately dependent on future information revealed seconds later. Because of this nuance, we treat these interruption attempts as excluded intervals instead of negatives (§[V-B](https://arxiv.org/html/2608.25218v1#S5.SS2)).

From these two views we derive the gold the evaluation uses. On the turn view, an end-of-turn is anchored at every turn-segment end where the floor passes to the other speaker, yielding 8,197 EOT anchors and 4,254 mid-turn pause negatives across the corpus. On the label view, consensus floor-taking interruption onsets yield 1,151 INT anchors, scored against 17,511 Backchannel and NonContent negatives.

### IV-B Dataset Statistics

Table [III](https://arxiv.org/html/2608.25218v1#S4.T3) summarizes the turn-taking dynamics per conversation type alongside consensus retention and the dev/test split. Retention is lower in the higher-overlap types. Instructional, Narrative, and Task-Oriented retain about 88–89% of annotator events, versus Casual, Collaborative, and Argumentative, which retain about 84–85%.

The six types differ substantially in turn-taking dynamics (Table [III](https://arxiv.org/html/2608.25218v1#S4.T3)), as predicted in §[III-A](https://arxiv.org/html/2608.25218v1#S3.SS1): Argumentative dialogues contribute the most interruption events in the consensus gold (377), Casual and Collaborative show the fastest exchange and highest overlap, while Instructional and Narrative have the longest turns and fewest interruptions. These patterns motivate the per-type breakdowns in §[V](https://arxiv.org/html/2608.25218v1#S5).

Over the entire corpus on the consensus view (§[IV-A](https://arxiv.org/html/2608.25218v1#S4.SS1)), humans begin turn transfers before the current turn ends, with a median offset of −281-281 ms, or −151-151 ms when floor-taking interruptions are excluded. After a floor-taking interruption begins, the interrupted speaker keeps speaking for a median 1.48 s before ceding the floor.

As a single-register spontaneous reference, Table [III](https://arxiv.org/html/2608.25218v1#S4.T3) includes Switchboard-1 [[17](https://arxiv.org/html/2608.25218v1#bib.bib17)], its events derived from word alignments rather than hand-annotated. Comparing TurnBench vs. Switchboard throughout, both aggregate tempo and speaker timing distributions are close (events/min 19.0 vs. 18.5 and WPM 205 vs. 198). Among transfers that do not start in overlap, inter-speaker gap medians are 0.38 s vs. 0.36 s (KS D=0.05D{=}0.05), and intra-speaker pause medians are both 0.51 s (KS D=0.16D{=}0.16). TurnBench transfers the floor in overlap more often (64% vs. 43%), as expected from its interruption-dense conversation types.

### IV-C Train / Dev / Test Splits

TurnBench is released in three parts. A training set provides ∼\sim104 h of hand-labeled full-duplex dialogue, speaker-disjoint from the benchmark. It is annotated under the same protocol described in §[III-E](https://arxiv.org/html/2608.25218v1#S3.SS5)33 3 [https://huggingface.co/datasets/otoearth/otoSpeech-full-duplex-turn-104h](https://huggingface.co/datasets/otoearth/otoSpeech-full-duplex-turn-104h) and used for any baselines reported under the TurnBench-trained condition (§[VI](https://arxiv.org/html/2608.25218v1#S6)). The TurnBench corpus itself is partitioned by a 25/75 speaker-disjoint, type-balanced dev/test split (Table [III](https://arxiv.org/html/2608.25218v1#S4.T3)). The dev split (38 dialogues) is released publicly with labels44 4 [https://huggingface.co/datasets/mundo-ai/turn-benchmark-dev](https://huggingface.co/datasets/mundo-ai/turn-benchmark-dev), while the test split (116 dialogues) is released without labels, audio-only.55 5 [https://huggingface.co/datasets/mundo-ai/turn-benchmark-test](https://huggingface.co/datasets/mundo-ai/turn-benchmark-test) We additionally release the per-annotator tracks and annotator metadata, so disagreement can be used as signal rather than discarded. All data is distributed under a custom non-commercial license prohibiting voice cloning (§[X](https://arxiv.org/html/2608.25218v1#S10)).

## V The TurnBench Benchmark

TurnBench defines two evaluation tracks, End-of-Turn (EOT, §[V-A](https://arxiv.org/html/2608.25218v1#S5.SS1)) and Interruption (INT, §[V-B](https://arxiv.org/html/2608.25218v1#S5.SS2)). Both are boundary-detection tasks scored per speaker and per conversation (Fig. [1](https://arxiv.org/html/2608.25218v1#S1.F1)). A submission is a JSON file that lists, per conversation and per speaker, the timestamps at which each event occurs.66 6 Full schema and format: [https://turnbench.sesame.com/dev](https://turnbench.sesame.com/dev). Each timestamp is a causal commit time determined by the model. The scorer does not sweep a threshold, so every submission carries its own operating point. The submission format, gold construction, and scoring code are contained in the paper’s GitHub repository77 7 [https://github.com/SesameAILabs/turnbench](https://github.com/SesameAILabs/turnbench).

### V-A End-of-Turn (EOT)

#### Task

An EOT is the time at which the conversational floor leaves a speaker (the arrival of a TRP, §[II](https://arxiv.org/html/2608.25218v1#S2)). Per speaker, a submission lists EOT times, which the scorer matches against gold turn segment-ends from the consensus turn view (§[IV-A](https://arxiv.org/html/2608.25218v1#S4.SS1)). Because annotation is VAD-segmented, a turn is split into many short Turn segments, so most segment-ends are mid-turn pauses rather than real EOTs.

#### Positives and negatives

A segment-end is a positive EOT if the floor passes to the other speaker (or it is the speaker’s last turn), anchored at the segment end, and a negative EOT (mid-turn pause) if the same speaker resumes with no handover. A negative EOT is a span from the segment end, truncated at the first contrary evidence (an excluded interval, the speaker’s own non-floor vocalization such as a backchannel, or an other-speaker interruption); other-speaker backchannels do not truncate, since they signal the speaker still holds the floor. A negative EOT span never extends past the speaker’s resumption, so a real EOT cannot fall inside one and a correct model is not penalized.

### V-B Interruption (INT)

#### Task

An interruption is a floor entry by the listener away from a TRP, taking the floor from the current speaker mid-turn (a barge-in). Per speaker, a submission lists interruption times on the interrupter’s channel, and the gold anchor is the interrupter’s onset.

#### Positives and negatives

A positive INT is a consensus floor-taking Interruption onset (2-of-3, on the interrupter’s channel). A negative INT span is the time extent of a Backchannel or NonContent event, neither of which causes a floor transition. Other listener events (Laughter) are neither positives nor negatives.

#### Excluded

Consensus Non-floor-taking Interruption events and floor-taking Interruption events without consensus are excluded intervals, not negatives. At onset, a non-floor-taking attempt is indistinguishable from a real interruption, so firing on one is neither rewarded nor penalized.

### V-C Evaluation Protocol

#### Submission and scoring

For each gold positive at time tt, the scorer searches the submission for a matching event in the window [t−τpre,t+τmax][t-\tau_{\text{pre}},\,t+\tau_{\text{max}}] (τpre=0.25\tau_{\text{pre}}=0.25 s, τmax=3.0\tau_{\text{max}}=3.0 s), where τmax\tau_{\text{max}} is the latency deadline and τpre\tau_{\text{pre}} a matching tolerance, and the earliest unclaimed prediction in the window is a true positive. Inside a negative span, firing counts as at most one false positive and not firing counts as one true negative. Predictions in excluded intervals, as well as outside positive and negative spans, are ignored. Thus, FPR measures firing on scored negative spans.

#### Metrics

Per task we report recall (TP/(TP+FN)TP/(TP{+}FN)), false positive rate (FP/(FP+TN)FP/(FP{+}TN)), and signed latency (Δt=tpred−tgold\Delta t=t_{\text{pred}}-t_{\text{gold}}) over matched true positives, at the 10th, 50th, and 90th percentiles. A negative latency means the model committed before the gold boundary. The leaderboard ranks submissions by test recall, subject to a 0.15 false positive rate (FPR) ceiling, looser than the 0.1 dev budget (§[VII](https://arxiv.org/html/2608.25218v1#S7)) to account for dev-test generalization. Submissions over the ceiling rank below all qualifiers.

## VI Baselines

We benchmark 14 turn-taking systems spanning rule-based, academic, and deployed commercial approaches, over single- and dual-channel inputs. Predictors with an accessible training pipeline are fine-tuned on the TurnBench training split (pooled with Switchboard for the causal WavLM variants). Published models and commercial tools are scored as-is.
   TABLE IV: Per-conversation-type results, per baseline (test set). Per-type sub-columns EOT and INT (Interruption) report recall / fpr (leading zeros omitted). The Overall columns report the pooled test recall / fpr and the median latency (ms), Δt=tpred−tgold\Delta t=t_{\text{pred}}-t_{\text{gold}}, for each track. — marks a track the baseline does not support. Bold: best recall per column among models within the 0.1 dev false-positive budget.
  |   | Argumentative  | Casual  | Collaborative  | Instructional  | Narrative  | Task-Oriented  | Overall  | Overall Δt\Delta t
  | Baseline  | EOT  | INT  | EOT  | INT  | EOT  | INT  | EOT  | INT  | EOT  | INT  | EOT  | INT  | EOT  | INT  | EOT  | INT
  | RMS VAD  | .71/.64  | 1.0/.39  | .78/.70  | 1.0/.52  | .66/.58  | 1.0/.38  | .64/.51  | .99/.42  | .75/.70  | .97/.41  | .79/.66  | 1.0/.55  | .718/.632  | .996/.445  | −-117  | 123
  | OpenAI Realtime (Server VAD)  | .96/.47  | .99/.38  | .94/.50  | .98/.54  | .95/.60  | .99/.39  | .96/.50  | .99/.43  | .96/.57  | 1.0/.45  | .95/.51  | 1.0/.54  | .955/.525  | .990/.458  | 282  | 184
  | OpenAI Realtime (Semantic VAD)  | .27/.02  | .50/.24  | .29/.01  | .37/.29  | .35/.02  | .46/.24  | .30/.03  | .61/.27  | .32/.03  | .53/.28  | .27/.00  | .48/.32  | .303/.018  | .484/.271  | 793  | 196
  | Kyutai SVAD  | .79/.08  | .90/.06  | .73/.04  | .90/.12  | .78/.08  | .87/.07  | .79/.06  | .92/.07  | .76/.05  | .91/.08  | .79/.04  | .90/.07  | .773/.059  | .898/.081  | 1007  | 559
  | SmartTurn v3  | .76/.05  | .12/.09  | .73/.03  | .04/.11  | .75/.04  | .11/.06  | .78/.05  | .17/.13  | .73/.06  | .12/.08  | .75/.05  | .11/.10  | .752/.047  | .107/.093  | 1017  | 159
  | VAP  | .88/.04  | .95/.09  | .82/.07  | .94/.13  | .84/.06  | .94/.12  | .85/.03  | .93/.09  | .82/.07  | .93/.09  | .86/.05  | .98/.12  | .845/.055  | .945/.107  | 368  | 994
  | Mimi-EP  | .77/.05  | .89/.08  | .76/.09  | .92/.13  | .81/.09  | .92/.10  | .81/.06  | .91/.09  | .76/.12  | .84/.12  | .78/.07  | .92/.11  | .782/.078  | .899/.106  | 645  | 1007
  | ESPnet TT-pred.  | .83/.09  | .60/.08  | .81/.07  | .56/.11  | .82/.09  | .50/.06  | .85/.06  | .58/.07  | .81/.08  | .69/.08  | .85/.06  | .53/.07  | .826/.078  | .573/.080  | 862  | 210
  | ESPnet TT-pred. (per-ch.)  | .70/.08  | .60/.12  | .75/.09  | .71/.19  | .69/.08  | .58/.13  | .68/.07  | .44/.09  | .70/.09  | .70/.11  | .74/.07  | .63/.15  | .711/.081  | .611/.135  | 730  | 859
  | WavLM-Base (causal)  | .36/.06  | .77/.08  | .39/.06  | .80/.17  | .44/.07  | .87/.11  | .42/.06  | .86/.09  | .42/.07  | .78/.10  | .39/.05  | .90/.10  | .403/.061  | .820/.111  | 701  | 580
  | WavLM-Large (causal)  | .37/.07  | .60/.06  | .37/.04  | .60/.14  | .43/.06  | .67/.10  | .46/.05  | .68/.06  | .43/.04  | .58/.10  | .40/.05  | .75/.09  | .408/.054  | .637/.094  | 683  | 832
  | WavLM-Large (anchor)  | .81/.07  | .89/.06  | .77/.03  | .86/.09  | .80/.06  | .86/.06  | .83/.07  | .88/.04  | .80/.05  | .85/.04  | .81/.04  | .83/.04  | .800/.054  | .868/.054  | 1076  | 1412
  | Gemini 3.1 Live  | .71/.02  | —  | .62/.02  | —  | .68/.03  | —  | .65/.02  | —  | .61/.03  | —  | .65/.01  | —  | .657/.022  | —  | 1234  | —
  | Moshi  | .21/.04  | —  | .24/.03  | —  | .23/.04  | —  | .29/.06  | —  | .20/.07  | —  | .24/.03  | —  | .233/.044  | —  | 702  | —

### VI-A Rule-Based Heuristics

The RMS VAD fires whenever channel energy crosses a fixed threshold. It commits an EOT when the speaker’s channel falls silent and an interruption when the listener’s channel becomes active during the speaker’s turn. This baseline uses no linguistic information and is the floor of the benchmark.

### VI-B Open and Commercial Tools

OpenAI Realtime’s Server VAD and Semantic VAD are the acoustic and semantic endpointing modes, respectively, of a deployed API88 8 gpt-realtime, evaluated June 2026.: Server VAD commits on silence duration alone, while Semantic VAD adds a turn-detection model that waits longer when linguistic content suggests the turn is unfinished. We also evaluate Kyutai SVAD99 9 The VAD head of kyutai/stt-1b-en_fr-candle., which pairs streaming ASR with a semantic EOT head, and SmartTurn v31010 10 pipecat-ai/smart-turn-v3, v3.1 ONNX weights., which emits a per-chunk turn-completion probability. Neither system has an interruption head, so we invert the turn-ending score on the interrupting speaker’s channel (1−P(turn ending)1-P(\text{turn ending})) and commit an interruption where it rises above a threshold.

### VI-C Turn-Taking Predictors

ESPnet’s Switchboard model [[30](https://arxiv.org/html/2608.25218v1#bib.bib30)] emits a 5-class head so we threshold Turn-change for EOT and Interruption for INT. VAP [[35](https://arxiv.org/html/2608.25218v1#bib.bib35), [39](https://arxiv.org/html/2608.25218v1#bib.bib39), [31](https://arxiv.org/html/2608.25218v1#bib.bib31)] predicts continuous future voice activity per speaker, firing EOT when a speaker’s own floor-hold probability drops and an interruption when the interrupting speaker’s rises. The Mimi-based endpointer [[34](https://arxiv.org/html/2608.25218v1#bib.bib34)] emits a 5-class endpointer state over Mimi codec tokens [[9](https://arxiv.org/html/2608.25218v1#bib.bib9)]; we score EOT with 1−P(user)1-P(\textit{user}) and interruption with P(user)P(\textit{user}). We additionally train WavLM-Large (anchor), a predictor on a frozen WavLM-Large frontend [[40](https://arxiv.org/html/2608.25218v1#bib.bib40)], adapted from the ANCHOR speech-quality framework [[41](https://arxiv.org/html/2608.25218v1#bib.bib41)], emitting a 5-class distribution at 25 Hz over 4 s current-anchored windows (bidirectional within a window, 0 ms effective lookahead). We also test WavLM-Base/Large (causal), which use left context only, and a per-channel ESPnet variant that runs on each speaker’s channel instead of the mixed mono input.

### VI-D Full-Duplex Models

To test whether full-duplex models handle turn-taking zero-shot, we place the model in the conversation. Twice for each conversation, one speaker’s channel is streamed into a live session, with the model standing in for the other party in real time. Its output audio is then recorded and sample-aligned with the input. We evaluate Gemini 3.1 Live1111 11 gemini-3.1-flash-live-preview, evaluated June 2026, prompted as a conversational agent (configuration in the repository). and Moshi [[9](https://arxiv.org/html/2608.25218v1#bib.bib9)]. Neither exposes turn-taking labels, so we read decisions from the produced audio: an EOT is committed at each model speech onset detected by pyannote VAD [[42](https://arxiv.org/html/2608.25218v1#bib.bib42)]. Latency for full-duplex models thus includes response generation time and (for Gemini) network delay. We score full-duplex models on EOT only, since the model cannot be guaranteed to be speaking when an INT event occurs.

## VII Results and Discussion

We report results on the test set (§[IV-C](https://arxiv.org/html/2608.25218v1#S4.SS3); 116 conversations) for all baselines (§[VI](https://arxiv.org/html/2608.25218v1#S6)). Because we require discrete, causal event timestamps in a system’s submission, any model emitting continuous probabilities faces a trade-off between latency and FPR when selecting its threshold. We thus fix model operating points using a threshold sweep on the dev set, independently for EOT and INT. Each swept model uses a common commit rule (one event per rising edge above θ\theta, with a 2 s refractory period) to convert its native output to commit times. Thresholds are quantiles of the model’s own probability distribution, so the sweep is scale-invariant. We select the highest-recall threshold θ\theta whose dev FPR stays within the 0.1 budget (Fig. [2](https://arxiv.org/html/2608.25218v1#S7.F2)), freeze it, and use this operating point to evaluate on the test set.
     [IMAGE_ALT: [Uncaptioned image]]    Fig. 2: Interruption threshold sweep on TurnBench dev for VAP. Median latency (blue, left axis), FPR (orange, right axis), and recall (black) vs. decision threshold θ\theta. The dashed line at θ=0.86\theta{=}0.86 is the operating point with the highest recall within the 0.1 FPR budget (dotted orange line).

Table [IV](https://arxiv.org/html/2608.25218v1#S6.T4) reports EOT and INT results across the evaluated baselines and conversation types. Casual INT FPR exceeds Argumentative INT FPR for every model. The RMS VAD yields anticipatory EOT latency (−117-117 ms) at very high FPRs of 0.51–0.70 (EOT) and 0.38–0.55 (INT) across types, firing on nearly every silence and onset, precisely the floor TurnBench is designed to penalize. OpenAI Server VAD behaves similarly, saturating EOT recall (0.94–0.96) at comparable FPRs. Among in-budget models, VAP achieves the strongest operating point on both tracks. On EOT: 0.845 recall at 0.055 FPR with 368 ms median latency. On INT: 0.945 recall at 0.107 FPR with 994 ms median latency. Gemini sits at the conservative end, with the lowest FPRs (0.01–0.03), 0.61–0.71 recall, and the highest EOT latency (1234 ms). Moshi stays within FPR budget but at low 0.20–0.29 EOT recall, progressively falling silent over long sessions. No in-budget system approaches the human reference (§[IV-B](https://arxiv.org/html/2608.25218v1#S4.SS2)) of beginning transfers a median 151 ms before the turn ends.

#### Acoustic versus linguistic endpointing

Turn-taking theory predicts acoustic-only detectors should be overeager, as they do not account for linguistic cues. Indeed, RMS VAD and OpenAI Server VAD saturate recall at FPRs far above budget, while the linguistically informed endpointers, projection models, and supervised predictors stay in budget. The two OpenAI VAD modes differ only in endpointing logic yet have wildly different FPRs, isolating the effect.

#### Interruption detection trades speed for selectivity

Systems that quickly commit INT events focus on the interrupter’s speech onset: SmartTurn v3 (159 ms), ESPnet (210 ms), and both OpenAI modes. However, at its onset an interruption is indistinguishable from a backchannel, so speed costs FPR or recall. OpenAI Server VAD fires on nearly half the backchannels (0.458 FPR) while SmartTurn recovers only 0.107 of interruptions. VAP (994 ms), Mimi-EP (1007 ms), and WavLM-Large (anchor) display the inverse behavior. They delay past speech onset to discriminate, reaching 0.87–0.95 recall at 0.05–0.11 FPR. Kyutai SVAD sits between (559 ms, 0.898 recall, 0.081 FPR). Onset-driven systems commit INT faster than their own EOT while VAP, Mimi-EP, and the WavLM-Large variants show the opposite pattern (Table [IV](https://arxiv.org/html/2608.25218v1#S6.T4)).

## VIII Conclusion

We present TurnBench, a multi-domain turn-taking benchmark grounded in conversation analysis, with 30 hours of triple-annotated dyadic speech, a 104-hour training set, and a reproducible protocol for end-of-turn and interruption detection. Across 14 heterogeneous turn-taking systems, we find end-of-turn recall is largely stable across conversation types, while interruption false positives are not. No system is simultaneously fast, selective, and high-recall. The corpus, training set, scorer, and leaderboard are released publicly, with test labels held out to prevent contamination.

## IX Limitations and Future Work

All dialogues are English, studio-recorded, and dyadic, with majority-consensus dropping events though disagreement itself carries signal. We also lack a methodology for evaluating interruption for full-duplex models. These limits motivate our future work: multilingual, non-studio acoustic conditions, full-duplex interruption evaluation, and using the fine-grained labels for richer conversation analysis.

## X Ethics Statement

All voice actors and annotators gave written informed consent for recording, annotation, and public release, were compensated at market rates, and could withdraw before release. Released data includes only gender and an anonymized speaker identifier (§[III-D](https://arxiv.org/html/2608.25218v1#S3.SS4)) and is distributed under a non-commercial license prohibiting voice cloning.1212 12 [https://huggingface.co/datasets/mundo-ai/turn-benchmark-dev/blob/main/LICENSE](https://huggingface.co/datasets/mundo-ai/turn-benchmark-dev/blob/main/LICENSE)

## XI Acknowledgment

During the preparation of this work, the authors used LLMs to assist with code development. All AI-assisted content was subsequently reviewed, edited, and verified by the authors. We would like to thank Dr. Siddhant Arora at Meta for his valuable feedback during the initial design stage of this project. Some of the experiments of this work used the Bridges-2 system at PSC and the Delta and DeltaAI systems at NCSA through allocations CIS210014 and IRI120008P from the Advanced Cyberinfrastructure Coordination Ecosystem: Services & Support (ACCESS) program, supported by National Science Foundation grants #2138259, #2138286, #2138307, #2137603, and #2138296.

## References

- [1]  H. Sacks, E. A. Schegloff, and G. Jefferson, “A simplest systematics for the organization of turn-taking for conversation,” Language, vol. 50, no. 4, pp. 696–735, 1974.
- [2]  G. Skantze, “Turn-taking in conversational systems and human-robot interaction: A review,” Computer Speech & Language, vol. 67, p. 101178, 2021.
- [3]  S. Udupa, S. Watanabe, P. Schwarz, and J. Černocký, “Endpoint anticipation for low-latency spoken dialogue,” arXiv preprint arXiv:2606.13450, 2026. [Online]. Available: [https://arxiv.org/abs/2606.13450](https://arxiv.org/abs/2606.13450)
- [4]  D. Lala, P. Milhorat, K. Inoue, M. Ishida, K. Takanashi, and T. Kawahara, “Attentive listening system with backchanneling, response generation and flexible turn-taking,” in Proceedings of SIGDIAL, 2017, pp. 127–136.
- [5]  D. Lala, K. Inoue, and T. Kawahara, “Smooth turn-taking by a robot using an online continuous model to generate turn-taking cues,” in Proceedings of the International Conference on Multimodal Interaction (ICMI), 2019, pp. 226–234.
- [6]  A. Gravano and J. Hirschberg, “Turn-taking cues in task-oriented dialogue,” Computer Speech & Language, vol. 25, no. 3, pp. 601–634, 2011.
- [7]  N. Ward and W. Tsukahara, “Prosodic features which cue back-channel responses in English and Japanese,” Journal of Pragmatics, vol. 32, no. 8, pp. 1177–1207, 2000.
- [8]  T. A. Nguyen, E. Kharitonov, J. Copet, Y. Adi, W.-N. Hsu, A. Elkahky, P. Tomasello, R. Algayres, B. Sagot, A. Mohamed, and E. Dupoux, “Generative spoken dialogue language modeling,” Transactions of the Association for Computational Linguistics, vol. 11, pp. 250–266, 2023.
- [9]  A. Défossez, L. Mazaré, M. Orsini, A. Royer, P. Pérez, H. Jégou, E. Grave, and N. Zeghidour, “Moshi: A speech-text foundation model for real-time dialogue,” arXiv preprint arXiv:2410.00037, 2024. [Online]. Available: [https://arxiv.org/abs/2410.00037](https://arxiv.org/abs/2410.00037)
- [10]  oto.earth, “otoSpeech: Full-duplex conversational speech dataset,” Hugging Face Datasets, 2025. [Online]. Available: [https://huggingface.co/datasets/otoearth/otoSpeech-full-duplex-280h](https://huggingface.co/datasets/otoearth/otoSpeech-full-duplex-280h)
- [11]  A. Reece, G. Cooney, P. Bull, C. Chung, B. Dawson, C. Fitzpatrick, T. Glazer, D. Knox, A. Liebscher, and S. Marin, “The CANDOR corpus: Insights from a large multimodal dataset of naturalistic conversation,” Science Advances, vol. 9, no. 13, p. eadf3197, 2023.
- [12]  Z. Sheikh, S. Shimizu, S. Arora, J. Shi, S. Cornell, X. Li, and S. Watanabe, “Scalable spontaneous speech dataset (SSSD): Crowdsourcing data collection to promote dialogue research,” in Proceedings of Interspeech, 2025, pp. 3963–3967.
- [13]  C. Xiao, R. Liang, X. Zhang, M. E. Tiryaki, V. Bae, L. Shankar, R. Yang, E. Poon, E. Dupoux, S. Khudanpur, and L. P. Garcia Perera, “CASPER: A large scale spontaneous speech dataset,” in Proceedings of the IEEE Automatic Speech Recognition and Understanding Workshop (ASRU), 2025.
- [14]  J. S. Garofolo, L. F. Lamel, W. M. Fisher, J. G. Fiscus, D. S. Pallett, N. L. Dahlgren, and V. Zue, “TIMIT acoustic-phonetic continuous speech corpus,” Linguistic Data Consortium, Philadelphia, LDC93S1, 1993.
- [15]  V. Panayotov, G. Chen, D. Povey, and S. Khudanpur, “LibriSpeech: An ASR corpus based on public domain audio books,” in Proceedings of the IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 2015, pp. 5206–5210.
- [16]  D. B. Paul and J. M. Baker, “The design for the Wall Street Journal-based CSR corpus,” in Proceedings of the DARPA Speech and Natural Language Workshop, 1992, pp. 357–362.
- [17]  J. J. Godfrey, E. C. Holliman, and J. McDaniel, “SWITCHBOARD: Telephone speech corpus for research and development,” in Proceedings of the IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 1992, pp. 517–520.
- [18]  C. Cieri, D. Miller, and K. Walker, “The Fisher corpus: A resource for the next generations of speech-to-text,” in Proc. Language Resources and Evaluation Conference (LREC), 2004, pp. 69–71.
- [19]  A. H. Anderson, M. Bader, E. G. Bard, E. Boyle, G. Doherty, S. Garrod, S. Isard, J. Kowtko, J. McAllister, J. Miller, C. Sotillo, H. S. Thompson, and R. Weinert, “The HCRC map task corpus,” Language and Speech, vol. 34, no. 4, pp. 351–366, 1991.
- [20]  J. Carletta, S. Ashby, S. Bourban, M. Flynn, M. Guillemot, T. Hain, J. Kadlec, V. Karaiskos, W. Kraaij, M. Kronenthal, G. Lathoud, M. Lincoln, A. Lisowska, I. McCowan, W. Post, D. Reidsma, and P. Wellner, “The AMI meeting corpus: A pre-announcement,” in Machine Learning for Multimodal Interaction (MLMI), ser. Lecture Notes in Computer Science, vol. 3869. Springer, 2006, pp. 28–39.
- [21]  A. Janin, D. Baron, J. Edwards, D. Ellis, D. Gelbart, N. Morgan, B. Peskin, T. Pfau, E. Shriberg, A. Stolcke, and C. Wooters, “The ICSI meeting corpus,” in Proc. IEEE Int. Conf. Acoustics, Speech and Signal Processing (ICASSP), 2003, pp. 364–367.
- [22]  J. W. Du Bois, W. L. Chafe, C. Meyer, S. A. Thompson, R. Englebretson, and N. Martey, “Santa Barbara corpus of spoken American English,” 2000, Linguistic Data Consortium.
- [23]  J. Barker, S. Watanabe, E. Vincent, and J. Trmal, “The fifth ‘CHiME’ speech separation and recognition challenge: Dataset, task and baselines,” in Proceedings of Interspeech, 2018, pp. 1561–1565.
- [24]  A. Vinnikov, A. Ivry, A. Hurvitz, I. Abramovski, S. Koubi, I. Gurvich, S. Peer, X. Xiao, B. M. Elizalde, N. Kanda, X. Wang, S. Shaer, S. Yagev, Y. Asher, S. Sivasankaran, Y. Gong, M. Tang, H. Wang, and E. Krupka, “NOTSOFAR-1 challenge: New datasets, baseline, and tasks for distant meeting transcription,” in Proceedings of Interspeech, 2024, pp. 5003–5007.
- [25]  M. V. Segbroeck, A. Zaid, K. Kutsenko, C. Huerta, T. Nguyen, X. Luo, B. Hoffmeister, J. Trmal, M. Omologo, and R. Maas, “DiPCo – dinner party corpus,” in Proceedings of Interspeech, 2020, pp. 434–436.
- [26]  R. Sanabria, N. Bogoychev, N. Markl, A. Carmantini, O. Klejch, and P. Bell, “The Edinburgh International Accents of English corpus: Towards the democratization of English ASR,” in Proceedings of the IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 2023.
- [27]  G.-T. Lin, J. Lian, T. Li, Q. Wang, G. Anumanchipalli, A. H. Liu, and H.-y. Lee, “Full-Duplex-Bench: A benchmark to evaluate full-duplex spoken dialogue models on turn-taking capabilities,” in Proceedings of the IEEE Automatic Speech Recognition and Understanding Workshop (ASRU), 2025.
- [28]  G.-T. Lin, S.-Y. S. Kuan, J. Shi, K.-W. Chang, S. Arora, S. Watanabe, and H.-y. Lee, “Full-Duplex-Bench-v2: A multi-turn evaluation framework for duplex dialogue systems with an automated examiner,” in Proceedings of the 64th Annual Meeting of the Association for Computational Linguistics (Volume 2: Short Papers), 2026.
- [29]  G.-T. Lin, C. Chen, Z. Chen, and H.-y. Lee, “Full-Duplex-Bench-v3: Benchmarking tool use for full-duplex voice agents under real-world disfluency,” arXiv preprint arXiv:2604.04847, 2026.
- [30]  S. Arora, Z. Lu, C.-C. Chiu, R. Pang, and S. Watanabe, “Talking turns: Benchmarking audio foundation models on turn-taking dynamics,” in Proceedings of the International Conference on Learning Representations (ICLR), 2025. [Online]. Available: [https://arxiv.org/abs/2503.01174](https://arxiv.org/abs/2503.01174)
- [31]  K. Inoue, B. Jiang, E. Ekstedt, T. Kawahara, and G. Skantze, “Multilingual turn-taking prediction using voice activity projection,” in Proceedings of the 2024 Joint International Conference on Computational Linguistics, Language Resources and Evaluation (LREC-COLING 2024), Torino, Italy, 2024, pp. 11 873–11 883.
- [32]  S. Duncan, “Some signals and rules for taking speaking turns in conversations,” Journal of Personality and Social Psychology, vol. 23, no. 2, pp. 283–292, 1972.
- [33]  V. H. Yngve, “On getting a word in edgewise,” in Papers from the Sixth Regional Meeting, Chicago Linguistic Society, Chicago, IL, 1970, pp. 567–578.
- [34]  S. Udupa, S. Watanabe, P. Schwarz, and J. Černocký, “Streaming endpointer for spoken dialogue using neural audio codecs and label-delayed training,” in Proceedings of the IEEE Automatic Speech Recognition and Understanding Workshop (ASRU), 2025, pp. 1–8.
- [35]  E. Ekstedt and G. Skantze, “Voice activity projection: Self-supervised learning of turn-taking events,” in Proceedings of Interspeech 2022, 2022, pp. 5190–5194.
- [36]  N. G. Ward, “Using interaction style dimensions to characterize spoken dialog corpora,” in Proceedings of the 23rd Annual Meeting of the Special Interest Group on Discourse and Dialogue (SIGDIAL). Edinburgh, UK: Association for Computational Linguistics, 2022.
- [37]  S. Calhoun, J. Carletta, J. M. Brenier, N. Mayo, D. Jurafsky, M. Steedman, and D. Beaver, “The NXT-format Switchboard corpus: A rich resource for investigating the syntax, semantics, pragmatics and prosody of dialogue,” Language Resources and Evaluation, vol. 44, no. 4, pp. 387–419, 2010.
- [38]  N. G. Ward, J. E. Avila, E. Rivas, and D. Marco, “Dialogs re-enacted across languages, version 2,” University of Texas at El Paso, Technical Report UTEP-CS-23-27, 2023.
- [39]  K. Inoue, B. Jiang, E. Ekstedt, T. Kawahara, and G. Skantze, “Real-time and continuous turn-taking prediction using voice activity projection,” in Proceedings of the International Workshop on Spoken Dialogue Systems Technology (IWSDS), 2024.
- [40]  S. Chen, C. Wang, Z. Chen, Y. Wu, S. Liu, Z. Chen, J. Li, N. Kanda, T. Yoshioka, X. Xiao, J. Wu, L. Zhou, S. Ren, Y. Qian, Y. Qian, J. Wu, M. Zeng, X. Yu, and F. Wei, “WavLM: Large-scale self-supervised pre-training for full stack speech processing,” IEEE Journal of Selected Topics in Signal Processing, vol. 16, no. 6, pp. 1505–1518, 2022.
- [41]  Z. Tao, J. Shi, H.-J. Shim, and S. Watanabe, “ANCHOR: Autoregressive non-intrusive chunk-ordered refinement for joint multi-resolution speech quality modeling,” arXiv preprint arXiv:2606.10233, 2026. [Online]. Available: [https://arxiv.org/abs/2606.10233](https://arxiv.org/abs/2606.10233)
- [42]  H. Bredin, R. Yin, J. M. Coria, G. Gelly, P. Korshunov, M. Lavechin, D. Fustes, H. Titeux, W. Bouaziz, and M.-P. Gill, “pyannote.audio: neural building blocks for speaker diarization,” in IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 2020.          Experimental support, please [view the build logs](https://arxiv.org/html/2608.25218v1/__stdout.txt) for errors. Generated by [  L A T E  xml  [IMAGE_ALT: [LOGO]]  ](https://math.nist.gov/~BMiller/LaTeXML/).

## Instructions for reporting errors

We are continuing to improve HTML versions of papers, and your feedback helps enhance accessibility and mobile support. To report errors in the HTML that will help us improve conversion and rendering, choose any of the methods listed below:

- Click the "Report Issue" () button, located in the page header.

Tip: You can select the relevant text first, to include it in your report.

Our team has already identified [the following issues](https://github.com/arXiv/html_feedback/issues). We appreciate your time reviewing and reporting rendering errors we may not have found yet. Your efforts will help us improve the HTML versions for all readers, because disability should not be a barrier to accessing research. Thank you for your continued support in championing open access for all.

Have a free development cycle? Help support accessibility at arXiv! Our collaborators at LaTeXML maintain a [list of packages that need conversion](https://github.com/brucemiller/LaTeXML/wiki/Porting-LaTeX-packages-for-LaTeXML), and welcome [developer contributions](https://github.com/brucemiller/LaTeXML/issues).
      We gratefully acknowledge support from our [major funders](https://info.arxiv.org/about/major_funders.html), [member institutions](https://info.arxiv.org/about/ourmembers.html), and all contributors.   [About](https://info.arxiv.org/about)  [Help](https://info.arxiv.org/help)  [Contact](https://info.arxiv.org/help/contact.html)  [Subscribe](https://info.arxiv.org/help/subscribe.html)  [Copyright](https://info.arxiv.org/help/license/index.html)  [Privacy](https://info.arxiv.org/help/policies/privacy_policy.html)  [Accessibility](https://info.arxiv.org/help/web_accessibility.html)  [Operational Status (opens in new tab)](https://status.arxiv.org/)

=== END UNTRUSTED EXTERNAL CONTENT ===
