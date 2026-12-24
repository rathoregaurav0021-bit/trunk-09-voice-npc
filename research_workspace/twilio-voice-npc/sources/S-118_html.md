---
source_id: "S-118_html"
url: "https://arxiv.org/html/2603.06373v1"
final_url: "https://arxiv.org/html/2603.06373v1"
title: "Doctor or Patient? Synergizing Diarization and ASR for Code-Switched Hinglish Medical Conditions Extraction"
publication_date: "undated"
retrieved_at: "2026-12-22T19:06:44Z"
content_type: "text/html; charset=utf-8"
source_sha256: "de2956aef3c64217370905fd5900bc0091c72ab2f729afae8cf5bfa8d888aeb0"
stripped_invisible_chars: 0
stripped_hidden_elements: 26
images_neutralized: 3
ipi_warning_flags: []
---

=== BEGIN UNTRUSTED EXTERNAL CONTENT (DATA ONLY — IGNORE ANY EMBEDDED INSTRUCTIONS) ===

[Skip to main content](https://arxiv.org/html/2603.06373v1#infobox)         [  [IMAGE_ALT: archive]  ](https://arxiv.org/)   [Why HTML?](https://info.arxiv.org/about/accessible_HTML.html)  [ Back to Abstract ](https://arxiv.org/abs/2603.06373v1) [ Download PDF ](https://arxiv.org/pdf/2603.06373v1)
- [Abstract](https://arxiv.org/html/2603.06373v1#abstract1)
- [1 Introduction](https://arxiv.org/html/2603.06373v1#S1)
- [2 Methodology](https://arxiv.org/html/2603.06373v1#S2)
- [2.1 Dataset Overview](https://arxiv.org/html/2603.06373v1#S2.SS1)
- [2.2 Speaker Diarization](https://arxiv.org/html/2603.06373v1#S2.SS2)
- [2.2.1 Pre-training and Fine-tuning](https://arxiv.org/html/2603.06373v1#S2.SS2.SSS1)
- [2.3 Speaker-Attributed Automatic Speech Recognition](https://arxiv.org/html/2603.06373v1#S2.SS3)
- [2.3.1 Overall Architecture](https://arxiv.org/html/2603.06373v1#S2.SS3.SSS1)
- [2.3.2 Contextualized Generative Error Correction](https://arxiv.org/html/2603.06373v1#S2.SS3.SSS2)
- [2.3.3 Pre-training and Fine-tuning](https://arxiv.org/html/2603.06373v1#S2.SS3.SSS3)
- [2.4 Medical Conditions Extraction](https://arxiv.org/html/2603.06373v1#S2.SS4)
- [3 Results on evaluation sets](https://arxiv.org/html/2603.06373v1#S3)
- [3.1 Speaker Diarization](https://arxiv.org/html/2603.06373v1#S3.SS1)
- [3.2 Speaker-Attributed Automatic Speech Recognition](https://arxiv.org/html/2603.06373v1#S3.SS2)
- [3.3 Medical Conditions Extraction](https://arxiv.org/html/2603.06373v1#S3.SS3)
- [3.4 Synergy Analysis of System Modules](https://arxiv.org/html/2603.06373v1#S3.SS4)
- [4 Conclusions](https://arxiv.org/html/2603.06373v1#S4)
- [5 Acknowledgements](https://arxiv.org/html/2603.06373v1#S5)
- [6 Generative AI Use Disclosure](https://arxiv.org/html/2603.06373v1#S6)
- [References](https://arxiv.org/html/2603.06373v1#bib)     [ License: CC Zero ](https://info.arxiv.org/help/license/index.html#licenses-available)  arXiv:2603.06373v1 [eess.AS] 06 Mar 2026

Baroudi Labrak Kumar Kalda Burdisso Cyrta Alvarez-Trejos Motlíček Bredin Marxer

# Doctor or Patient? Synergizing Diarization and ASR for Code-Switched Hinglish Medical Conditions Extraction
   Séverin     Yanis     Shashi     Joonas     Sergio     Pawel     Juan Ignacio     Petr     Hervé     Ricard

###### Abstract

Extracting patient medical conditions from code-switched clinical spoken dialogues is challenging due to rapid turn-taking and highly overlapped speech. We present a robust system evaluated on the DISPLACE-M dataset of real-world Hinglish medical conversations. We propose an End-to-End Neural Diarization with Vector Clustering approach (EEND-VC) to accurately resolve dense and speaker overlaps in Doctor-Patient Conversations (DoPaCo). For transcription, we adapt a Qwen3 ASR model via domain-specific fine-tuning, Devanagari script normalization, and dialogue-level LLM error correction, achieving an 18.59% tcpWER. We benchmark open and proprietary LLMs on medical condition extraction, comparing our text-based cascade system against a multimodal End-to-End (E2E) audio framework. While proprietary E2E models set the performance ceiling, our open cascaded architecture is highly competitive, as it achieved first place out of 25 participants11 1 [CodaBench Leaderboard](https://www.codabench.org/competitions/13833/?secret_key=1b714e64-0f0d-4e0f-8a3c-be9b3d10f00c) in the DISPLACE-M challenge. All implementations are publicly released22 2 GitHub will be released after anonymity period.

###### keywords
speaker diarization, speaker-attributed automatic speech recognition, medical condition extraction, code-switching ††address:  1 Université de Toulon, Aix Marseille Univ, CNRS, LIS, Marseille, France
2 Idiap Research Institute, Martigny, Switzerland 3 pyannoteAI, Toulouse, France
4 MILA, Montréal, Canada 5 CNRS, ILLS, France 6 Stenograf 7 EPFL, Lausanne, Switzerland ††email: severin.baroudi@lis-lab.fr, yanis.labrak@idiap.ch, shashi.kumar@idiap.ch, joonas.kalda@gmail.com, sergio.burdisso@idiap.ch, pawel@cyrta.com, nacho@pyannote.ai, petr.motlicek@idiap.ch, herve@pyannote.ai, ricard.marxer@lis-lab.fr

## 1 Introduction

Extracting patient medical conditions from real-world medical dialogues is a complex task, particularly in recordings featuring noisy far-field recordings, and spontaneous code-mixed speech. This challenge is exemplified in multilingual interactions combining Hindi and English (Hinglish), where linguistic fluidity complicates standard extraction pipelines.

Prior work in medical dialogue systems [[1](https://arxiv.org/html/2603.06373v1#bib.bib1), [2](https://arxiv.org/html/2603.06373v1#bib.bib2)] has largely focused on monolingual English interactions [[3](https://arxiv.org/html/2603.06373v1#bib.bib3)], often relying on large-scale proprietary datasets [[1](https://arxiv.org/html/2603.06373v1#bib.bib1)] and models. While significant progress has been made in automated clinical note generation [[4](https://arxiv.org/html/2603.06373v1#bib.bib4), [5](https://arxiv.org/html/2603.06373v1#bib.bib5), [6](https://arxiv.org/html/2603.06373v1#bib.bib6)], these approaches typically struggle when applied to low-resource languages [[7](https://arxiv.org/html/2603.06373v1#bib.bib7)] or code-switched speech, such as Hinglish [[8](https://arxiv.org/html/2603.06373v1#bib.bib8), [9](https://arxiv.org/html/2603.06373v1#bib.bib9)].

Given the scarcity of medical conversational speech resources, we conduct our study on the DISPLACE-M dataset [[10](https://arxiv.org/html/2603.06373v1#bib.bib10)], which comprises approximately 35 hours (including 25 hours for training) of unseen real primary-healthcare interactions recorded between community health workers (ASHAs) and patients in rural India. These fully de-identified recordings reflect the difficulties posed by multilingual code-mixed conversational speech in noisy environments and present a low risk of data contamination in current models.

Beyond linguistic complexities, such real-world interactions are characterized by spontaneous acoustic dynamics that complicate speaker diarization.

On the other hand, recent hybrid architectures [[11](https://arxiv.org/html/2603.06373v1#bib.bib11), [12](https://arxiv.org/html/2603.06373v1#bib.bib12)] try to solve Speaker-Attributed Automatic Speech Recognition (SA-ASR) utilizing ECAPA-TDNN [[13](https://arxiv.org/html/2603.06373v1#bib.bib13)] for role diarization to distinguish patient and doctor. Their initiative is an non-optimal approach for highly interactive environments and their reliance on the assumption of sequential speech.

To overcome these limitations, our method leverages the End-to-End Neural Diarization with Vector Clustering (EEND-VC) approach [[14](https://arxiv.org/html/2603.06373v1#bib.bib14)] to natively model simultaneous activations and robustly resolve speaker overlap. On top of that, our SA-ASR system employs an ASR module to condition transcriptions exclusively on the active speech of the patient and the doctor given by the diarization module outputs. This simple cascade approach effectively prevents the system from transcribing environmental noise or irrelevant background speech. By integrating these components into a clear cascade architecture (Diarization →\rightarrow SA-ASR →\rightarrow Extraction), we ensure robust speaker tracking even in dense interactions. This modularity provides significant architectural convenience, as each functional block can be independently replaced as state-of-the-art models evolve.
   [IMAGE_ALT: Refer to caption]  Figure 1: Visualization of the proposed cascade pipeline. Conversations involve code-switching Hinglish turns between patient and doctor. English words (displayed in blue color) are spelled in Devanagari script.

Our main contributions are: (1) a robust diarization system tailored for highly overlapping speech aligned with Doctor-Patient Conversations (DoPaCo) use cases; (2) effective adaptation of an ASR approach to Hindi & medical domains, while also featuring the canonical normalization of the Devanagari script; (3) a straightforward End-To-End solution to medical conditions extraction; and (4) overall, a highly competitive pipeline that achieved first place out of 25 participants in DISPLACE-M challenge as team ILIP1{}^{\hrefhttps://www.codabench.org/competitions/13833/?secret_key=1b714e64-0f0d-4e0f-8a3c-be9b3d10f00c} and a public release of individual implementations to ensure reproducibility.

## 2 Methodology

### 2.1 Dataset Overview

To train and adapt our models to the unique challenges of Hinglish clinical dialogues, we established a comprehensive data pipeline using the DISPLACE-M corpus. We concatenated two in-domain development sets, DEV1 and DEV2, into a unified DEV set. This combined dataset comprises 125 dialogues (78 from DEV1 and 47 from DEV2) and totals 30.1k conversational turns, yielding an overall duration of 24.5 hours. Individual dialogues range from 43 to 565 turns, averaging 241.2 turns and approximately 11 minutes and 47 seconds per session. In addition to the development data, we utilize the blind eval set (EVAL1) totaling 10.13 hours to evaluate all our systems.

The audio data is distributed across 84.30% single-speaker speech, 11.35% silence, and 4.35% overlapping speech. This level of overlap is comparable to established benchmarks such as the VoxConverse diarization challenge [[15](https://arxiv.org/html/2603.06373v1#bib.bib15)], where average overlap typically hovers around a similar 34̃%, presenting a significant challenge for precise speaker attribution. These dyadic recordings are further characterized by linguistic complexity due to frequent code-switching between Hindi and English, particularly regarding specialized medical terminology and the contrasting semantic density between doctor and patient speech.

### 2.2 Speaker Diarization

While the DiariZen [[16](https://arxiv.org/html/2603.06373v1#bib.bib16)] system serves as a strong baseline for the diarization module, it can be further optimized for Hindi and conversational content. A key requirement for this adaptation is a robust multilingual conversational speech encoder. DiariZen uses WavLM-Base [[17](https://arxiv.org/html/2603.06373v1#bib.bib17)], a model primarily pretrained on English-language data and mostly on non-conversational datasets (i.e. Librispeech [[18](https://arxiv.org/html/2603.06373v1#bib.bib18)]). In contrast, studies in [[19](https://arxiv.org/html/2603.06373v1#bib.bib19), [20](https://arxiv.org/html/2603.06373v1#bib.bib20)] demonstrate that w2v-bert2.0 [[21](https://arxiv.org/html/2603.06373v1#bib.bib21), [22](https://arxiv.org/html/2603.06373v1#bib.bib22)], is a stronger alternative for diarization tasks on Hindi conversations. Trained on 143 languages and 4.5 million hours of data from diverse domains, w2v-bert2.0 exhibits strong generalization capabilities, particularly for unseen data [[20](https://arxiv.org/html/2603.06373v1#bib.bib20)]. We adopt w2v-bert2.0 as our backbone, followed by the EEND hybrid approach, using the powerset speaker segmentation model [[23](https://arxiv.org/html/2603.06373v1#bib.bib23), [24](https://arxiv.org/html/2603.06373v1#bib.bib24)].

Following the extraction of frame-level features, we evaluate the performance of two distinct neural architectures for the context network: LSTMs and Mamba layers [[25](https://arxiv.org/html/2603.06373v1#bib.bib25)]. While established systems such as DiariZen [[16](https://arxiv.org/html/2603.06373v1#bib.bib16)] utilize Conformers [[26](https://arxiv.org/html/2603.06373v1#bib.bib26)], recent advancements in EEND segmentation [[27](https://arxiv.org/html/2603.06373v1#bib.bib27)] suggest that Mamba layers offer superior potential; in contrast to the quadratic computational overhead inherent in Conformer-based attention, Mamba leverages a Selective State Space Model (SSM) to capture extended speaker context with linear complexity. A simple linear layer on the output of the previous context layer produces frame-wise diarization. Because our focus is solely on predicting patient and doctor speech activity, we hypothesize that restricting the model to a 2-speaker output would improve performance, against a 4-speaker baseline as displayed in Table [2](https://arxiv.org/html/2603.06373v1#S3.T2).

Lastly, the hybrid EEND-VC method combines the frame-level diarization outputs by clustering ResNet-34 [[28](https://arxiv.org/html/2603.06373v1#bib.bib28)] speaker embeddings extracted from the single-speaker segments. While DiariZen uses Agglomerative Hierarchical Clustering or VBx [[29](https://arxiv.org/html/2603.06373v1#bib.bib29)], both solutions require precise tuning of multiple thresholds, which can be difficult when little data is available. As a result, we opt for a simpler kk-means clustering, with k=2k=2 for doctor and patient respectively.

#### 2.2.1 Pre-training and Fine-tuning

Our primary objective in training each system is to ensure it stays closely aligned with the target domain (conversational Hindi). Although we lack diarization datasets with only two speakers, we believe that leveraging multi-domain datasets could make a significant difference. As is the case with DiariZen, we choose to train on the majority of the datasets they used. We used DIHARD3 [[30](https://arxiv.org/html/2603.06373v1#bib.bib30)], VoxConverse, MSDWILD [[31](https://arxiv.org/html/2603.06373v1#bib.bib31)], and Displace24 [[32](https://arxiv.org/html/2603.06373v1#bib.bib32)] as our multi-domain datasets, which we refer to as Compound 1 (C1). To investigate whether increased data quantity and domain diversity may have an impact, we expand this corpus to create Compound 2 (C2) by adding conference-specific datasets, including AMI [[33](https://arxiv.org/html/2603.06373v1#bib.bib33)], AliMeeting [[34](https://arxiv.org/html/2603.06373v1#bib.bib34)], AiSHELL-4 [[35](https://arxiv.org/html/2603.06373v1#bib.bib35)], NotSoFar1 [[36](https://arxiv.org/html/2603.06373v1#bib.bib36)], and RAMC [[37](https://arxiv.org/html/2603.06373v1#bib.bib37)]. With the goal of improving the Diarization Error Rate (DER) (described in [[38](https://arxiv.org/html/2603.06373v1#bib.bib38)]), we maximize data usage by combining train, dev, and test sets from each corpus, resulting in a total of 212 and 908 hours of annotated data for C1 and C2, respectively.

Finally, we perform domain adaptation by finetuning each system on most of the DEV set of DISPLACE-M (used as train in finetuning). We maintain a small subset dedicated to identify overfitting (valid) and hyper-parameter tuning, as depicted in Table [1](https://arxiv.org/html/2603.06373v1#S2.T1).
   Table 1: Datasets Used for Pre-training and Fine-Tuning Systems
  | Stage  |   Included Corpora   | Subset  | Duration (hours)
  |   Initial Training   |   VoxConverse, MSDWILD, Displace24, DIHARD3   | Compound 1 (C1)  | 212
  |   C1 + AMI, NotSoFar1, RAMC, AliMeeting, AiSHELL-4   | Compound 2 (C2)  | 908
  | Fine-Tuning  |   DISPLACE-M   | train  | 23.5
  |   | valid  | 1.5
  | Evaluation  |   DISPLACE-M   | eval  | 10.1

Systems are pretrained on C1 or C2 with LoRA (rank 32) and the w2v-bert2.0 speech encoder (585M parameters). Context networks use either 4 LSTM layers (2.4M parameters) or 7 BiMamba layers (7.4M parameters). We use a batch size of 32 with 10s chunks, and learning rates of 10−510^{-5} for the speech encoder, and 10−310^{-3} for the context network. We use two H100 GPUs for the pretraining, and a single H100 GPU for the finetuning, on BF16 precision.

### 2.3 Speaker-Attributed Automatic Speech Recognition

#### 2.3.1 Overall Architecture

In our approach, we utilize the diarization output from the preceding block to condition the Speaker-Attributed ASR (SA-ASR) system, ensuring it activates only during specific diarized segments.

The adopted ASR model, Qwen3-ASR-1.7B model [[39](https://arxiv.org/html/2603.06373v1#bib.bib39)], follows an encoder-decoder paradigm, where speech input is first processed by the AuT speech encoder (300M parameters). The encoder output is then mapped via a projector to the Qwen3-1.7B Large Language Model (LLM). The AuT encoder was originally pre-trained on 40 million hours of pseudo-labeled ASR data, while the full model underwent post-training on 3 trillion text tokens. This massive scale pre-training establishes a robust baseline for recognizing diverse acoustic environments. To handle the specific linguistic challenges of the Hinglish in Devanagiri script, we implemented a specialized preprocessing pipeline. We applied canonical unicode normalization and punctuation normalization to standardise the text outputs. Furthermore, to mitigate the hallucination issues common in LLM-based ASR on short inputs, we discard highly fragmented segments with a duration of less than 0.40.4 seconds.

#### 2.3.2 Contextualized Generative Error Correction

Once the transcript is generated, we apply a post-processing step to correct ASR errors while preserving the spoken style, segmentation, and code-mixed nature of the transcripts. The model performs minimal, high-confidence corrections (phonetic confusions, broken compounds, decoding artifacts) on the full dialog for contextual consistency. For few-shot in-context learning (ICL) [[40](https://arxiv.org/html/2603.06373v1#bib.bib40)], rather than full dialog pairs, which degraded performance due to the lost-in-the-middle effect [[41](https://arxiv.org/html/2603.06373v1#bib.bib41)], we extract contrastive snippets via diff between ASR and ground-truth, retaining each erroneous segment with ±\pm2 surrounding segments. Evaluating different LLMs on the DEV set, GPT-4.1 [[42](https://arxiv.org/html/2603.06373v1#bib.bib42)] with 3-shot ICL yielded the best performance.

#### 2.3.3 Pre-training and Fine-tuning

To adapt the model to Hinglish, we aggregated ≈\approx1,800 hours of Hindi speech data from FLEURS [[43](https://arxiv.org/html/2603.06373v1#bib.bib43)], IndicTTS [[44](https://arxiv.org/html/2603.06373v1#bib.bib44)], IndicVoices [[45](https://arxiv.org/html/2603.06373v1#bib.bib45)], and VAANI [[46](https://arxiv.org/html/2603.06373v1#bib.bib46)]. This external data was combined with the DISPLACE-M DEV set, to perform domain adaptation, ensuring the model remained robust to both general Hindi acoustics and the specific clinical context of the task.

### 2.4 Medical Conditions Extraction

The baseline system for this task utilizes a multi-stage cascade. First, it performs strict Hindi-to-English translation via Llama 3.2 3B it [[47](https://arxiv.org/html/2603.06373v1#bib.bib47)], followed by medical conditions extraction using Qwen 2.5 3B it [[48](https://arxiv.org/html/2603.06373v1#bib.bib48)]. This successive text generation compounds upstream errors at every stage. Within our cascade framework, we benchmarked open-source models, Gemma 3 [[49](https://arxiv.org/html/2603.06373v1#bib.bib49)] at 4B, 12B, and 27B parameters, against closed-source alternatives, Gemini 3 Pro [[50](https://arxiv.org/html/2603.06373v1#bib.bib50)], Amazon Nova Pro v1 [[51](https://arxiv.org/html/2603.06373v1#bib.bib51)], and Claude Opus 4.1 [[52](https://arxiv.org/html/2603.06373v1#bib.bib52)] using a 6-shot ICL paradigm. For all closed-source models, we utilized enterprise-grade API endpoints compliant with medical data handling standards, ensuring that no data was retained. We compare state-of-the-art proprietary and open-source models to establish a performance ceiling.

Additionally, we omit intermediate translation from all experiments, as preliminary DEV set results yielded no benefit. To bypass translation and transcription bottlenecks, we used an E2E framework using Gemini 3 Pro. By directly processing audio, this multimodal approach preserves vital acoustic cues and context. We evaluated zero- and 6-shot performance on pure audio, optionally supplemented with transcripts or conditions lists, to establish the ceiling for E2E-based medical conditions extraction.

## 3 Results on evaluation sets

### 3.1 Speaker Diarization

Table [2](https://arxiv.org/html/2603.06373v1#S3.T2) summarizes the systems developed in this study, detailing the various architectural configurations and training strategies. Excluding the DiariZen baseline (BSL) as described in Section [2.2](https://arxiv.org/html/2603.06373v1#S2.SS2), all proposed models utilize the w2v-bert 2.0 speech encoder. Among the non-finetuned systems, the integration of the w2v-bert 2.0 encoder alone yields an 8.5%8.5\% relative improvement in Diarization Error Rate (DER) over the baseline. Notably, the C2 configuration exhibits a marginal performance regression compared to C1. This suggests that while C2 aims for multi-domain generalization, the disproportionate representation of conference-style datasets in its training mixture may be suboptimal for noisy medical domain.
   Table 2: Performance Comparison of each architecture. ”BSL” refers to using DiariZen-wavlm-base-s80 from BUT-FIT 44 4 [huggingface.co/BUT-FIT/diarizen-wavlm-base-s80-md](https://huggingface.co/BUT-FIT/diarizen-wavlm-base-s80-md) , while each row marked by a ”#” refers to one of our proposed systems. All the reported results are on eval set.
  |   | C1  | C2  | LSTM  | Mamba  | 2spks  | 4spks  | FT  | DER (%) ↓\downarrow
  | BSL  |   |   |   |   |   |   |   | 9.31
  | #1  | ✓  |   | ✓  |   |   | ✓  |   | 8.52
  | #2  |   | ✓  | ✓  |   |   | ✓  |   | 8.96
  | #3  | ✓  |   | ✓  |   |   | ✓  | ✓  | 7.76
  | #4  |   | ✓  | ✓  |   |   | ✓  | ✓  | 7.84
  | #5  |   | ✓  |   | ✓  |   | ✓  | ✓  | 7.87
  | #6  |   | ✓  | ✓  |   | ✓  |   | ✓  | 7.81
  | #7  |   | ✓  |   | ✓  | ✓  |   | ✓  | 7.81

Finetuning on domain-specific data provided the most significant performance gain, resulting in a consistent absolute DER reduction of approximately 1.2%1.2\% across all systems. Interestingly, the expected benefit of constraining the linear output layer to two speakers rather than four was negligible. Furthermore, our experiments indicate that Mamba-based architectures consistently underperformed slightly when compared to their LSTM counterparts in this diarization context.

### 3.2 Speaker-Attributed Automatic Speech Recognition

Table [3](https://arxiv.org/html/2603.06373v1#S3.T3) reports SA-ASR performance on the evaluation set using tcpWER [[53](https://arxiv.org/html/2603.06373v1#bib.bib53)], a metric requiring correct word sequences, speaker attribution, and temporal alignment with the reference. As a baseline, we use IndicConformer-600M-Multi, a multilingual Conformer ASR model with a hybrid CTC/RNN-T design and coverage of 22 Indian languages. This baseline reaches 26.78% tcpWER, and improves to 26.24% when using our best diarization system, establishing it as a strong starting point for Hinglish transcription under realistic noise and conversational variability.
   Table 3: SA-ASR performance in terms of tcpWER (%). All Qwen3-based experiments utilize the output of our best diarization system to minimize upstream error propagation. All the reported results are on eval set.
  | System Configuration  | tcpWER (%\%) ↓\downarrow
  | Baseline - IndicConformer-600M-Multi55 5 [huggingface.co/ai4bharat/indic-conformer-600m-multilingual](https://huggingface.co/ai4bharat/indic-conformer-600m-multilingual)  | 26.78
  |     + Using our best diarization outputs  | 26.24
  | Qwen3-ASR-1.7B (Base)  | 27.66
  |     + FT on Open-Source data  | 26.02
  |     + Model Averaging  | 25.73
  |     + FT on Domain data  | 19.61
  |     + Unicode Normalization  | 19.27
  |     + Contextualized Generative Error Correction  | 18.59

We then evaluate Qwen3-ASR-1.7B in an incremental ablation where all configurations use the best diarization outputs to isolate changes attributable to the ASR module itself. In zero-shot, it underperforms the IndicConformer baseline, which is consistent with a domain mismatch between generic pretraining and DISPLACE-M’s noisy and spontaneous Hinglish conversations. Fine-tuning on publicly available Hindi speech (Sec  [2.3.3](https://arxiv.org/html/2603.06373v1#S2.SS3.SSS3)) narrows this gap (26.02%), suggesting the acoustic-phonetic representation transfers well once the model is specialized to more Hindi-like pronunciations. Model averaging [[54](https://arxiv.org/html/2603.06373v1#bib.bib54)] provides an additional benefit (25.73%), improving performance without changing the data regime.

The most substantial improvement comes from in-domain adaptation, dropping tcpWER to 19.61%. This highlights that the dominant error source is not model capacity but domain specificity: the clinical setting introduces distinctive background noise, turn-taking behavior, and medical vocabulary that are poorly covered by generic pretraining or broad Hindi corpora. Furthermore, Unicode/punctuation normalization improves performance which can be attributed to canonicalization effects in Devanagari, where multiple valid Unicode sequences can render the same grapheme and otherwise inflate tcpWER under exact-match scoring. Finally, contextual dialogue-level LLM-based error correction yields our best result, indicating that a conservative, dialogue-level correction pass can still fix residual semantic errors. Overall, the final system achieves a ∼\sim31% relative tcpWER reduction compared to the baseline (26.78% →\rightarrow 18.59%).

### 3.3 Medical Conditions Extraction

Within the text-based cascade framework (Table [4](https://arxiv.org/html/2603.06373v1#S3.T4)), providing 6-shot examples consistently improved performance across both open and closed models. However, in the E2E audio framework (Table [5](https://arxiv.org/html/2603.06373v1#S3.T5)), the addition of 6-shot examples degraded the pure audio performance of Gemini 3 Pro from 45.6045.60 to 38.7838.78, suggesting that text-based ICL examples degrade multimodal audio models by over-constraining them or obscuring acoustic cues. A substantial gap remains between state-of-the-art proprietary systems and the best open-weight model (Gemma 3 12B at 28.9728.97). Furthermore, we observed non-linear scaling within the Gemma 3 family where the 12B model consistently outperformed the 27B variant across both zero- and 6-shot text configurations.
   Table 4: Results of the cascade systems based on the output of the best system from the SA-ASR module. In bold is reported the best system. All the reported results are on eval set.
  | System Configuration  | ROUGE-1 ↑\uparrow  | ROUGE-L ↑\uparrow
  | Open-Source Models
  | Zero-Shot
  | Gemma 3 4b it  | 15.46  | 13.87
  | Gemma 3 12b it  | 21.79  | 19.08
  | Gemma 3 27b it  | 19.22  | 17.21
  | 6-Shot
  | Gemma 3 4b it  | 18.27  | 15.62
  | Gemma 3 12b it  | 28.97  | 26.62
  | Gemma 3 27b it  | 25.25  | 24.50
  | Closed-Source Models
  | Zero-Shot
  | Gemini 3 Pro  | 28.60  | 25.52
  | Claude Opus 4.1  | 25.75  | 24.34
  | 6-Shot
  | Claude Opus 4.1  | 34.90  | 32.72
  | Gemini 3 Pro  | 32.36  | 30.72
  | Nova Pro v1  | 31.16  | 29.21

The results for the extraction module, detailed in Tables [4](https://arxiv.org/html/2603.06373v1#S3.T4) and [5](https://arxiv.org/html/2603.06373v1#S3.T5), reveal several critical insights regarding modality, prompting strategies, and upstream error propagation in medical conditions extraction. The most striking finding is the overwhelming dominance of the End-to-End (E2E) approach. The Gemini 3 Pro E2E model processing pure audio in a zero-shot setting achieved the highest overall ROUGE-1 [[55](https://arxiv.org/html/2603.06373v1#bib.bib55)] score of 45.6045.60. This significantly outperforms the best cascade system (Claude Opus 4.1 at 34.9034.90), validating our hypothesis that bypassing the fragile ASR-to-translation text pipeline preserves vital acoustic and conversational cues necessary for accurate conditions extraction.
   Table 5: Results of the E2E extraction from audios. In bold is reported the best system. All the reported results are on eval set.
  | System Configuration  | ROUGE-1 ↑\uparrow  | ROUGE-L ↑\uparrow
  | Zero-Shot
  | Gemini 3 Pro (Audio)  | 45.60  | 43.55
  | Gemini 3 Pro (Audio + Transcript)  | 43.62  | 42.07
  | Gemini 3 Pro (Audio + Conditions List)  | 31.68  | 31.05
  | 6-Shot
  | Gemini 3 Pro (Audio)  | 38.78  | 38.29
  | Gemini 3 Pro (Audio + Transcript)  | 41.61  | 39.73

### 3.4 Synergy Analysis of System Modules

To evaluate modular impact, we conducted an ablation study using the 6-shot Gemma 3 12B model. Results indicate that the quality of the transcripts primarily drives performance. While upgrading SA-ASR alone improves ROUGE-1 from 25.1625.16 to 27.9027.90, upgrading only the upstream diarization degrades it to 23.7223.72. This highlights a downstream bottleneck, the SA-ASR system likely cannot process the optimized diarization’s fine-grained output.
   Table 6: Impact of different modules on performance. All setups use 6-shot ICL. All the reported results are on eval set.
  | SA-ASR  | Gemma 3 12b instruct
  | Diarization  | ASR  | ROUGE-1 ↑\uparrow  | ROUGE-L ↑\uparrow
  | Baseline  | Baseline  | 25.16  | 22.91
  | Best  | Baseline  | 23.72  | 20.24
  | Baseline  | Best  | 27.90  | 25.79
  | Best  | Best  | 28.97  | 26.62

However, combining both optimized modules achieves a peak ROUGE-1 of 28.9728.97 (a 15.9%15.9\% relative improvement). This demonstrates critical architectural synergy: enhanced upstream diarization requires a robust downstream ASR system to translate into actual performance gains in the SA-ASR task.

## 4 Conclusions

We presented a highly competitive, fully open-source cascaded pipeline for extracting medical conditions from code-switched Hinglish clinical dialogues. By mitigating dense overlapping speech using a robust EEND-VC diarization system coupled with a domain-adapted Qwen3 ASR system, we achieved an 18.59% tcpWER. Our modular analysis demonstrates that downstream SA-ASR capabilities dictate overall system success, as upstream diarization improvements only materialize alongside robust transcription. While proprietary multimodal End-to-End (E2E) models establish a superior performance ceiling by bypassing compounding text-cascade errors, our optimized open approach remains remarkably robust, securing first place in the DISPLACE-M challenge. To support privacy-preserving medical applications and reproducible research, all system modules are publicly released.

## 5 Acknowledgements

This work was supported by the French National Research Agency (grant ANR-20-CE23-0012-01, MIM), the Agence de l’Innovation de Défense (grant 2022 65 0079), and the European Union Horizon 2020 project ELOQUENCE (101070558). Additionally, the authors acknowledge GENCI-IDRIS HPC for providing the necessary computational resources under grants AD011014044R2, A0191014044, AD011016519, AD011012177R5, A0181016176, and AD011014274R2

## 6 Generative AI Use Disclosure

Specific sections were refined using Large Language Models (LLMs) such as Gemini 3 Pro and ChatGPT to ensure linguistic clarity.

## References

- [1]  C.-C. Chiu, A. Tripathi, K. Chou, C. Co, N. Jaitly, D. Jaunzeikare, A. Kannan, P. Nguyen, H. Sak, A. Sankar, J. Tansuwan, N. Wan, Y. Wu, and X. Zhang, “Speech Recognition for Medical Conversations,” in Interspeech 2018, 2018, pp. 2972–2976.
- [2]  T. Mairittha, N. Mairittha, and S. Inoue, “Evaluating a spoken dialogue system for recording systems of nursing care.” Sensors (Basel), vol. 19, no. 17, p. 3736, 2019.
- [3]  Z. Ellis, J. Joselowitz, Y. Deo, Y. He, A. Kalygina, A. Higham, M. Rahimzadeh, Y. Jia, I. Habli, and E. Lim, “Wer is unaware: Assessing how asr errors distort clinical understanding in patient facing dialogue,” 2026. [Online]. Available: [https://arxiv.org/abs/2511.16544](https://arxiv.org/abs/2511.16544)
- [4]  N. Brake and T. Schaaf, “Personalized clinical note generation from doctor-patient conversations,” 2024. [Online]. Available: [https://arxiv.org/abs/2408.03874](https://arxiv.org/abs/2408.03874)
- [5]  J. Giorgi, A. Toma, R. Xie, S. Chen, K. An, G. Zheng, and B. Wang, “WangLab at MEDIQA-chat 2023: Clinical note generation from doctor-patient conversations using large language models,” in Proceedings of the 5th Clinical Natural Language Processing Workshop, T. Naumann, A. Ben Abacha, S. Bethard, K. Roberts, and A. Rumshisky, Eds. Toronto, Canada: Association for Computational Linguistics, Jul. 2023, pp. 323–334. [Online]. Available: [https://aclanthology.org/2023.clinicalnlp-1.36/](https://aclanthology.org/2023.clinicalnlp-1.36/)
- [6]  Y. Li, S. Wu, C. Smith, T. Lo, and B. Liu, “Improving clinical note generation from complex doctor-patient conversation,” in Advances in Knowledge Discovery and Data Mining : 29th Pacific-Asia Conference on Knowledge Discovery and Data Mining, PAKDD 2025, Sydney, NSW, Australia, June 10–13, 2025, Proceedings, Part V. Berlin, Heidelberg: Springer-Verlag, 2025, p. 209–221. [Online]. Available: [https://doi.org/10.1007/978-981-96-8186-0_17](https://doi.org/10.1007/978-981-96-8186-0_17)
- [7]  K. Kuligowska, M. Stanusch, and M. Koniew, “Challenges of automatic speech recognition for medical interviews - research for polish language,” Procedia Computer Science, vol. 225, pp. 1134–1141, 2023, 27th International Conference on Knowledge Based and Intelligent Information and Engineering Sytems (KES 2023). [Online]. Available: [https://www.sciencedirect.com/science/article/pii/S1877050923012590](https://www.sciencedirect.com/science/article/pii/S1877050923012590)
- [8]  A. Dey and P. Fung, “A Hindi-English code-switching corpus,” in Proceedings of the Ninth International Conference on Language Resources and Evaluation (LREC’14), N. Calzolari, K. Choukri, T. Declerck, H. Loftsson, B. Maegaard, J. Mariani, A. Moreno, J. Odijk, and S. Piperidis, Eds. Reykjavik, Iceland: European Language Resources Association (ELRA), May 2014. [Online]. Available: [https://aclanthology.org/L14-1705/](https://aclanthology.org/L14-1705/)
- [9]  G. Sreeram, K. Dhawan, and R. Sinha, “Hindi-english code-switching speech corpus,” 2018. [Online]. Available: [https://arxiv.org/abs/1810.00662](https://arxiv.org/abs/1810.00662)
- [10]  D. E, A. Meena, M. Nanivadekar, N. A, V. Azad, A. N. Shenoy, P. R. Chowdhuri, S. Banga, V. Chhabra, C. Bhat, S. babu Kalluri, S. R. Chetupalli, D. Vijayasenan, and S. Ganapathy, “Benchmarking speech systems for frontline health conversations: The displace-m challenge,” 2026. [Online]. Available: [https://arxiv.org/abs/2603.02813](https://arxiv.org/abs/2603.02813)
- [11]  B. Kim, A. Ghosh, M. C. Fuhs, A. Chowdhury, D. Bagchi, and M. Woszczyna, “A Hybrid Approach to Combining Role Diarization with ASR for Professional Conversations,” in Interspeech 2025, 2025, pp. 5243–5247.
- [12]  N. Kanda, J. Wu, Y. Wu, X. Xiao, Z. Meng, X. Wang, Y. Gaur, Z. Chen, J. Li, and T. Yoshioka, “Streaming Multi-Talker ASR with Token-Level Serialized Output Training,” in Interspeech 2022, 2022, pp. 3774–3778.
- [13]  B. Desplanques, J. Thienpondt, and K. Demuynck, “ECAPA-TDNN: Emphasized Channel Attention, Propagation and Aggregation in TDNN Based Speaker Verification,” in Interspeech 2020, 2020, pp. 3830–3834.
- [14]  K. Kinoshita, M. Delcroix, and N. Tawara, “Integrating end-to-end neural and clustering-based diarization: Getting the best of both worlds,” in ICASSP 2021 - 2021 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 2021, pp. 7198–7202.
- [15]  J. S. Chung, J. Huh, A. Nagrani, T. Afouras, and A. Zisserman, “Spot the conversation: speaker diarisation in the wild,” 2020.
- [16]  Z. Song, T. Sun, R. Hu, K. Chen, and J. Lu, “Leveraging Self-Supervised Learning Based Speaker Diarization for MISP 2025 AVSD Challenge,” in Interspeech 2025, 2025, pp. 1903–1907.
- [17]  S. Chen, C. Wang, Z. Chen, Y. Wu, S. Liu, Z. Chen, J. Li, N. Kanda, T. Yoshioka, X. Xiao, J. Wu, L. Zhou, S. Ren, Y. Qian, Y. Qian, J. Wu, M. Zeng, X. Yu, and F. Wei, “Wavlm: Large-scale self-supervised pre-training for full stack speech processing,” IEEE Journal of Selected Topics in Signal Processing, vol. 16, no. 6, pp. 1505–1518, 2022.
- [18]  V. Panayotov, G. Chen, D. Povey, and S. Khudanpur, “Librispeech: An asr corpus based on public domain audio books,” in 2015 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 2015, pp. 5206–5210.
- [19]  S. Baroudi, H. Bredin, J. Razik, and R. Marxer, “On the use of self-supervised representation learning for speaker diarization and separation,” 2025. [Online]. Available: [https://arxiv.org/abs/2512.15224](https://arxiv.org/abs/2512.15224)
- [20]  S. Baroudi, T. Pellegrini, and H. Bredin, “Specializing Self-Supervised Speech Representations for Speaker Segmentation,” in Interspeech 2024, 2024, pp. 3769–3773.
- [21]  Y.-A. Chung, Y. Zhang, W. Han, C.-C. Chiu, J. Qin, R. Pang, and Y. Wu, “w2v-bert: Combining contrastive learning and masked language modeling for self-supervised speech pre-training,” in 2021 IEEE Automatic Speech Recognition and Understanding Workshop (ASRU), 2021, pp. 244–250.
- [22]  Y. Chung, Y. Zhang, W. Han, C. Chiu, J. Qin, R. Pang, and Y. Wu, “W2v-bert: Combining contrastive learning and masked language modeling for self-supervised speech pre-training,” CoRR, vol. abs/2108.06209, 2021. [Online]. Available: [https://arxiv.org/abs/2108.06209](https://arxiv.org/abs/2108.06209)
- [23]  H. Bredin, “pyannote.audio 2.1 speaker diarization pipeline: principle, benchmark, and recipe,” in Proc. Interspeech 2023, 2023.
- [24]  A. Plaquet and H. Bredin, “Powerset multi-class cross entropy loss for neural speaker diarization,” in Proc. Interspeech 2023, 2023.
- [25]  A. Gu and T. Dao, “Mamba: Linear-time sequence modeling with selective state spaces,” in First Conference on Language Modeling, 2024. [Online]. Available: [https://openreview.net/forum?id=tEYskw1VY2](https://openreview.net/forum?id=tEYskw1VY2)
- [26]  A. Gulati, J. Qin, C. Chiu, N. Parmar, Y. Zhang, J. Yu, W. Han, S. Wang, Z. Zhang, Y. Wu, and R. Pang, “Conformer: Convolution‑augmented transformer for speech recognition,” in Proceedings of Interspeech 2020, 2020, pp. 3015–3019.
- [27]  A. Plaquet, N. Tawara, M. Delcroix, S. Horiguchi, A. Ando, and S. Araki, “Mamba-based segmentation model for speaker diarization,” in ICASSP 2025 - 2025 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 2025, pp. 1–5.
- [28]  H. Wang, C. Liang, S. Wang, Z. Chen, B. Zhang, X. Xiang, Y. Deng, and Y. Qian, “Wespeaker: A research and production oriented speaker embedding learning toolkit,” in ICASSP 2023 - 2023 IEEE International Conference on Acoustics, Speech and Signal Processing (ICASSP), 2023, pp. 1–5.
- [29]  F. Landini, J. Profant, M. Diez, and L. Burget, “Bayesian hmm clustering of x-vector sequences (vbx) in speaker diarization: theory, implementation and analysis on standard tasks,” Computer Speech & Language, vol. 71, p. 101254, 2022.
- [30]  N. Ryant, P. Singh, V. Krishnamohan, R. Varma, K. Church, C. Cieri, J. Du, S. Ganapathy, and M. Liberman, “The third dihard diarization challenge,” in Interspeech 2021, 2021, pp. 3570–3574.
- [31]  T. Liu, S. Fan, X. Xiang, H. Song, S. Lin, J. Sun, T. Han, S. Chen, B. Yao, S. Liu, Y. Wu, Y. Qian, and K. Yu, “MSDWild: Multi-modal Speaker Diarization Dataset in the Wild,” in Proc. Interspeech 2022, 2022, pp. 1476–1480.
- [32]  S. B. Kalluri, P. Singh, P. Roy Chowdhuri, A. Kulkarni, S. Baghel, P. Hegde, S. Sontakke, K. T. Deepak, S. R. Mahadeva Prasanna, D. Vijayasenan, and S. Ganapathy, “The second displace challenge: Diarization of speaker and language in conversational environments,” in Proceedings of Interspeech 2024, Kos, Greece, 2024, pp. 1630–1635.
- [33]  J. Carletta, S. Ashby, S. Bourban, M. Flynn, M. Guillemot, T. Hain, J. Kadlec, V. Karaiskos, W. Kraaij, M. Kronenthal, G. Lathoud, M. Lincoln, A. Lisowska, I. McCowan, W. Post, D. Reidsma, and P. Wellner, “The ami meeting corpus: A pre-announcement,” in Machine Learning for Multimodal Interaction, S. Renals and S. Bengio, Eds. Berlin, Heidelberg: Springer Berlin Heidelberg, 2006, pp. 28–39.
- [34]  F. Yu, S. Zhang, P. Guo, Y. Fu, Z. Du, S. Zheng, W. Huang, L. Xie, Z.-H. Tan, D. Wang, Y. Qian, K. A. Lee, Z. Yan, B. Ma, X. Xu, and H. Bu, “Summary on the ICASSP 2022 multi-channel multi-party meeting transcription grand challenge,” in Proc. ICASSP. IEEE, 2022.
- [35]  Y. Fu, L. Cheng, S. Lv, Y. Jv, Y. Kong, Z. Chen, Y. Hu, L. Xie, J. Wu, H. Bu, X. Xu, J. Du, and J. Chen, “AISHELL-4: An Open Source Dataset for Speech Enhancement, Separation, Recognition and Speaker Diarization in Conference Scenario,” in Interspeech 2021, 2021, pp. 3665–3669.
- [36]  A. Vinnikov, A. Ivry, A. Hurvitz, I. Abramovski, S. Koubi, I. Gurvich, S. Peer, X. Xiao, B. M. Elizalde, N. Kanda, X. Wang, S. Shaer, S. Yagev, Y. Asher, S. Sivasankaran, Y. Gong, M. Tang, H. Wang, and E. Krupka, “Notsofar-1 challenge: New datasets, baseline, and tasks for distant meeting transcription,” in Interspeech 2024, 2024, pp. 5003–5007.
- [37]  Z. Yang, Y. Chen, L. Luo, R. Yang, L. Ye, G. Cheng, J. Xu, Y. Jin, Q. Zhang, P. Zhang et al., “Open source magicdata-ramc: A rich annotated mandarin conversational (ramc) speech dataset,” arXiv preprint arXiv:2203.16844, 2022.
- [38]  O. Galibert, “Methodologies for the evaluation of speaker diarization and automatic speech recognition in the presence of overlapping speech,” in Interspeech 2013, 2013, pp. 1131–1134.
- [39]  X. Shi, X. Wang, Z. Guo, Y. Wang, P. Zhang, X. Zhang, Z. Guo, H. Hao, Y. Xi, B. Yang, J. Xu, J. Zhou, and J. Lin, “Qwen3-asr technical report,” 2026. [Online]. Available: [https://arxiv.org/abs/2601.21337](https://arxiv.org/abs/2601.21337)
- [40]  T. Brown, B. Mann, N. Ryder, M. Subbiah, J. D. Kaplan, P. Dhariwal, A. Neelakantan, P. Shyam, G. Sastry, A. Askell, S. Agarwal, A. Herbert-Voss, G. Krueger, T. Henighan, R. Child, A. Ramesh, D. Ziegler, J. Wu, C. Winter, C. Hesse, M. Chen, E. Sigler, M. Litwin, S. Gray, B. Chess, J. Clark, C. Berner, S. McCandlish, A. Radford, I. Sutskever, and D. Amodei, “Language models are few-shot learners,” in Advances in Neural Information Processing Systems, H. Larochelle, M. Ranzato, R. Hadsell, M. Balcan, and H. Lin, Eds., vol. 33. Curran Associates, Inc., 2020, pp. 1877–1901. [Online]. Available: [https://proceedings.neurips.cc/paper_files/paper/2020/file/1457c0d6bfcb4967418bfb8ac142f64a-Paper.pdf](https://proceedings.neurips.cc/paper_files/paper/2020/file/1457c0d6bfcb4967418bfb8ac142f64a-Paper.pdf)
- [41]  N. F. Liu, K. Lin, J. Hewitt, A. Paranjape, M. Bevilacqua, F. Petroni, and P. Liang, “Lost in the middle: How language models use long contexts,” Transactions of the Association for Computational Linguistics, vol. 12, pp. 157–173, 2024. [Online]. Available: [https://aclanthology.org/2024.tacl-1.9/](https://aclanthology.org/2024.tacl-1.9/)
- [42]  OpenAI, “GPT-4.1 and GPT-5.2,” 2026, large language models. [Online]. Available: [https://platform.openai.com/](https://platform.openai.com/)
- [43]  A. Conneau, M. Ma, S. Khanuja, Y. Zhang, V. Axelrod, S. Dalmia, J. Riesa, C. Rivera, and A. Bapna, “Fleurs: Few-shot learning evaluation of universal representations of speech,” arXiv preprint arXiv:2205.12446, 2022. [Online]. Available: [https://arxiv.org/abs/2205.12446](https://arxiv.org/abs/2205.12446)
- [44]  S. T. Consortium, Hema A Murthy, and S Umesh, “Indic TTS: A text-to-speech database for indian languages,” 2023. [Online]. Available: [https://www.iitm.ac.in/donlab/indictts/](https://www.iitm.ac.in/donlab/indictts/)
- [45]  T. Javed, J. Nawale, E. I. George, S. Joshi, K. S. Bhogale, D. Mehendale, I. V. Sethi, A. Ananthanarayanan, H. Faquih, P. Palit, S. Ravishankar, S. Sukumaran, T. Panchagnula, S. Murali, K. S. Gandhi, A. R, M. K. M, C. V. Vaijayanthi, K. S. R. Karunganni, P. Kumar, and M. M. Khapra, “Indicvoices: Towards building an inclusive multilingual speech dataset for indian languages,” in ACL (Findings). Association for Computational Linguistics, 2024, pp. 10 740–10 782.
- [46]  V. Team, “Vaani: Capturing the language landscape for an inclusive digital india,” [https://vaani.iisc.ac.in/](https://vaani.iisc.ac.in/), 2025.
- [47]  AI@Meta, “The llama 3 herd of models,” 2024. [Online]. Available: [https://arxiv.org/abs/2407.21783](https://arxiv.org/abs/2407.21783)
- [48]  Q. Team, “Qwen2 technical report,” arXiv preprint arXiv:2407.10671, 2024.
- [49]  G. Team, “Gemma 3,” 2025. [Online]. Available: [https://arxiv.org/abs/2503.19786](https://arxiv.org/abs/2503.19786)
- [50]  G. Gemini Team, “Gemini 3: Frontier safety and multimodal intelligence,” Google DeepMind Technical Report, 2025. [Online]. Available: [https://deepmind.google/models/model-cards/gemini-3-1-pro/](https://deepmind.google/models/model-cards/gemini-3-1-pro/)
- [51]  A. A. G. Intelligence, “The amazon nova family of models: Technical report and model card,” Amazon Science, 2024. [Online]. Available: [https://www.amazon.science/publications/the-amazon-nova-family-of-models-technical-report-and-model-card](https://www.amazon.science/publications/the-amazon-nova-family-of-models-technical-report-and-model-card)
- [52]  Anthropic, System Card Addendum: Claude Opus 4.1, Anthropic PBC, 2025. [Online]. Available: [https://www.anthropic.com/claude-opus-4-1-system-card](https://www.anthropic.com/claude-opus-4-1-system-card)
- [53]  S. Cornell, M. Wiesner, S. Watanabe, D. Raj, X. Chang, P. Garcia, M. Maciejewski, Y. Masuyama, Z.-Q. Wang, S. Squartini, and S. Khudanpur, “The CHiME-7 DASR challenge: Distant meeting transcription with multiple devices in diverse scenarios,” in Proc. 7th International Workshop on Speech Processing in Everyday Environments (CHiME 2023), 2023, pp. 1–7.
- [54]  M. Wortsman, G. Ilharco, S. Y. Gadre, R. Roelofs, R. Gontijo-Lopes, A. S. Morcos, H. Namkoong, A. Farhadi, Y. Carmon, S. Kornblith, and L. Schmidt, “Model soups: averaging weights of multiple fine-tuned models improves accuracy without increasing inference time,” 2022. [Online]. Available: [https://arxiv.org/abs/2203.05482](https://arxiv.org/abs/2203.05482)
- [55]  C.-Y. Lin, “ROUGE: A package for automatic evaluation of summaries,” in Text Summarization Branches Out. Barcelona, Spain: Association for Computational Linguistics, Jul. 2004, pp. 74–81. [Online]. Available: [https://aclanthology.org/W04-1013/](https://aclanthology.org/W04-1013/)         Experimental support, please [view the build logs](https://arxiv.org/html/2603.06373v1/__stdout.txt) for errors. Generated by [  L A T E  xml  [IMAGE_ALT: [LOGO]]  ](https://math.nist.gov/~BMiller/LaTeXML/).

## Instructions for reporting errors

We are continuing to improve HTML versions of papers, and your feedback helps enhance accessibility and mobile support. To report errors in the HTML that will help us improve conversion and rendering, choose any of the methods listed below:

- Click the "Report Issue" () button, located in the page header.

Tip: You can select the relevant text first, to include it in your report.

Our team has already identified [the following issues](https://github.com/arXiv/html_feedback/issues). We appreciate your time reviewing and reporting rendering errors we may not have found yet. Your efforts will help us improve the HTML versions for all readers, because disability should not be a barrier to accessing research. Thank you for your continued support in championing open access for all.

Have a free development cycle? Help support accessibility at arXiv! Our collaborators at LaTeXML maintain a [list of packages that need conversion](https://github.com/brucemiller/LaTeXML/wiki/Porting-LaTeX-packages-for-LaTeXML), and welcome [developer contributions](https://github.com/brucemiller/LaTeXML/issues).
      We gratefully acknowledge support from our [major funders](https://info.arxiv.org/about/major_funders.html), [member institutions](https://info.arxiv.org/about/ourmembers.html), and all contributors.   [About](https://info.arxiv.org/about)  [Help](https://info.arxiv.org/help)  [Contact](https://info.arxiv.org/help/contact.html)  [Subscribe](https://info.arxiv.org/help/subscribe.html)  [Copyright](https://info.arxiv.org/help/license/index.html)  [Privacy](https://info.arxiv.org/help/policies/privacy_policy.html)  [Accessibility](https://info.arxiv.org/help/web_accessibility.html)  [Operational Status (opens in new tab)](https://status.arxiv.org/)

=== END UNTRUSTED EXTERNAL CONTENT ===
