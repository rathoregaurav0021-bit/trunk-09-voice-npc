---
source_id: "S-104_html"
url: "https://arxiv.org/html/2604.04847v1"
final_url: "https://arxiv.org/html/2604.04847v1"
title: "Full-Duplex-Bench-v3: Benchmarking Tool Use for Full-Duplex Voice Agents Under Real-World Disfluency"
publication_date: "undated"
retrieved_at: "2026-12-22T19:06:33Z"
content_type: "text/html; charset=utf-8"
source_sha256: "5f4c37023649d532051b15ca9f87f5beb0d24f4b2fe80947a284f8e8c51aba45"
stripped_invisible_chars: 2
stripped_hidden_elements: 29
images_neutralized: 3
ipi_warning_flags: []
---

=== BEGIN UNTRUSTED EXTERNAL CONTENT (DATA ONLY — IGNORE ANY EMBEDDED INSTRUCTIONS) ===

[Skip to main content](https://arxiv.org/html/2604.04847v1#infobox)         [  [IMAGE_ALT: archive]  ](https://arxiv.org/)   [Why HTML?](https://info.arxiv.org/about/accessible_HTML.html)  [ Back to Abstract ](https://arxiv.org/abs/2604.04847v1) [ Download PDF ](https://arxiv.org/pdf/2604.04847v1)
- [Abstract](https://arxiv.org/html/2604.04847v1#abstract1)
- [1 Introduction](https://arxiv.org/html/2604.04847v1#S1)
- [2 Related Works](https://arxiv.org/html/2604.04847v1#S2)
- [2.1 Full-Duplex Evaluation](https://arxiv.org/html/2604.04847v1#S2.SS1)
- [2.2 Tool-Use Voice Agents](https://arxiv.org/html/2604.04847v1#S2.SS2)
- [3 Benchmark Design](https://arxiv.org/html/2604.04847v1#S3)
- [3.1 Task Domains and Mock APIs](https://arxiv.org/html/2604.04847v1#S3.SS1)
- [3.2 Dataset Preparation and Difficulty Tiers](https://arxiv.org/html/2604.04847v1#S3.SS2)
- [3.3 Audio Data Collection and Demographics](https://arxiv.org/html/2604.04847v1#S3.SS3)
- [4 Experimental Setup](https://arxiv.org/html/2604.04847v1#S4)
- [4.1 Evaluation Metrics](https://arxiv.org/html/2604.04847v1#S4.SS1)
- [5 Results](https://arxiv.org/html/2604.04847v1#S5)
- [5.1 Overall Performance](https://arxiv.org/html/2604.04847v1#S5.SS1)
- [5.2 Performance by Difficulty](https://arxiv.org/html/2604.04847v1#S5.SS2)
- [5.3 Robustness to Disfluency](https://arxiv.org/html/2604.04847v1#S5.SS3)
- [5.4 Performance by Domain](https://arxiv.org/html/2604.04847v1#S5.SS4)
- [5.5 Latency Analysis](https://arxiv.org/html/2604.04847v1#S5.SS5)
- [6 Discussion](https://arxiv.org/html/2604.04847v1#S6)
- [6.1 Turn-Taking Trade-offs](https://arxiv.org/html/2604.04847v1#S6.SS1)
- [6.2 Pre-emptive Tool Use and Interruption Patterns](https://arxiv.org/html/2604.04847v1#S6.SS2)
- [6.3 Self-Corrections Remain Difficult](https://arxiv.org/html/2604.04847v1#S6.SS3)
- [6.4 Gemini Live 3.1: The Silent Worker](https://arxiv.org/html/2604.04847v1#S6.SS4)
- [6.5 Cascaded Pipeline: Reliable but Slow](https://arxiv.org/html/2604.04847v1#S6.SS5)
- [6.6 Qualitative Case Studies](https://arxiv.org/html/2604.04847v1#S6.SS6)
- [Case 1: Multi-Step Chain Without Disfluency.](https://arxiv.org/html/2604.04847v1#S6.SS6.SSS0.Px1)
- [Case 2: Double Self-Correction Under Disfluency.](https://arxiv.org/html/2604.04847v1#S6.SS6.SSS0.Px2)
- [7 Conclusion](https://arxiv.org/html/2604.04847v1#S7)
- [References](https://arxiv.org/html/2604.04847v1#bib)
- [A Evaluation Prompts](https://arxiv.org/html/2604.04847v1#A1)
- [A.1 Argument Accuracy Judge](https://arxiv.org/html/2604.04847v1#A1.SS1)
- [A.2 Response Quality Judge](https://arxiv.org/html/2604.04847v1#A1.SS2)
- [A.3 Key Information Identifier (Latency)](https://arxiv.org/html/2604.04847v1#A1.SS3)      [ License: CC BY-SA 4.0 ](https://info.arxiv.org/help/license/index.html#licenses-available)  arXiv:2604.04847v1 [eess.AS] 06 Apr 2026

# Full-Duplex-Bench-v3: Benchmarking Tool Use for Full-Duplex Voice Agents Under Real-World Disfluency
   Guan-Ting Lin  Affiliation: National Taiwan University     Chen Chen  Affiliation: NVIDIA Correspondence:daniel094144@gmail.com     Zhehuai Chen  Affiliation: NVIDIA Correspondence:daniel094144@gmail.com     Hung-yi Lee  Affiliation: National Taiwan University

###### Abstract

We introduce Full-Duplex-Bench-v3 (FDB-v3), a benchmark for evaluating spoken language models under naturalistic speech conditions and multi-step tool use. Unlike prior work, our dataset consists entirely of real human audio annotated for five disfluency categories, paired with scenarios requiring chained API calls across four task domains. We evaluate six model configurations—GPT-Realtime, Gemini Live 2.5, Gemini Live 3.1, Grok, Ultravox v0.7, and a traditional Cascaded pipeline (Whisper→\rightarrowGPT-4o→\rightarrowTTS)—across accuracy, latency, and turn-taking dimensions. GPT-Realtime leads on Pass@1 (0.600) and interruption avoidance (13.5%); Gemini Live 3.1 achieves the fastest latency (4.25 s) but the lowest turn-take rate (78.0%); and the Cascaded baseline, despite a perfect turn-take rate, incurs the highest latency (10.12 s). Across all systems, self-correction handling and multi-step reasoning under hard scenarios remain the most consistent failure modes. Demo is available at [https://daniellin94144.github.io/FDB-v3-demo/](https://daniellin94144.github.io/FDB-v3-demo/).

   [IMAGE_ALT: Refer to caption]  Figure 1: The Full-Duplex-Bench-v3 framework for evaluating real-time voice agents. The diagram illustrates a full-duplex interaction where the agent continuously processes user speech containing natural dysfluencies, such as fillers and self-corrections. Full-Duplex-Bench-v3 comprehensively assesses the agent across three primary dimensions: (1) Tool-use Performance (accuracy of API selection and execution), (2) Turn-Taking Dynamic (handling interruptions and conversational flow), and (3) Latency Breakdown (timing from listening to tool execution and speech generation).

## 1 Introduction

The paradigm of tool use, which empowers AI systems to interact with external APIs and real-world environments, has transformed text-based Large Language Models (LLMs) into remarkable autonomous assistants. By leveraging this capability to orchestrate complex multi-step workflows in response to natural language instructions [Qin et al. (2024)](https://arxiv.org/html/2604.04847v1#bib.bib3); [Yao et al. (2023)](https://arxiv.org/html/2604.04847v1#bib.bib4), text-based agents have moved beyond mere text generation. Yet extending these agentic capabilities to the voice modality has lagged behind: most spoken dialogue systems remain confined to conversational chat [Défossez et al. (2024)](https://arxiv.org/html/2604.04847v1#bib.bib18), without the ability to invoke external APIs or execute actions on behalf of the user.

This gap matters because voice agents are deployed precisely in contexts where the ability to act creates value, such as checking flight prices, updating account settings, or tracking a parcel. Tool use is therefore not a technical nicety but a practical necessity. Voice interaction also introduces a challenge absent from text-based agents: latency. A spoken reply must arrive within a narrow window to feel natural [Heldner and Edlund (2010)](https://arxiv.org/html/2604.04847v1#bib.bib17), making the tension between careful reasoning and prompt response a first-class design concern.

Despite its practical importance, combining tool use with low conversational latency remains understudied. Earlier cascaded approaches such as AudioGPT [Huang et al. (2024)](https://arxiv.org/html/2604.04847v1#bib.bib7) and Speech-Copilot [Kuan et al. (2024)](https://arxiv.org/html/2604.04847v1#bib.bib8) demonstrated LLM-orchestrated tool use for speech and audio tasks, but their multi-stage pipelines are designed for offline processing rather than real-time dialogue. More recent efforts like StreamRAG [Arora et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib5) and SHANKS [Chiang et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib6) target conversational settings, yet their training relies on synthetic data. Furthermore, because these models are not publicly accessible, their performance in real-world interactions remains unverified. In practice, the most capable systems are proprietary (OpenAI’s Realtime API11 1 https://openai.com/index/introducing-gpt-realtime/ and Google’s Gemini Live22 2 https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-3-1-flash-live), yet they have not been evaluated under controlled, reproducible conditions.

Existing benchmarks are ill-suited for evaluating real-world tool execution. While the Full-Duplex-Bench series [Lin et al. (2025b)](https://arxiv.org/html/2604.04847v1#bib.bib15); [Lin et al. (2025c)](https://arxiv.org/html/2604.04847v1#bib.bib16); [Lin et al. (2025a)](https://arxiv.org/html/2604.04847v1#bib.bib14) pioneered evaluations for turn-taking, overlaps, and multi-turn dialogues, existing tool-use datasets still fall short. Benchmarks featuring real speech, such as Audio MultiChallenge [Gosai et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib13) and WildSpeech-Bench [Zhang et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib12), lack tool-use evaluations entirely. Conversely, those that do evaluate tool use—such as τ\tau-Voice [Ray et al. (2026)](https://arxiv.org/html/2604.04847v1#bib.bib11), AudioCRAG [Arora et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib5) and VoiceAgentBench [Jain et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib9)—rely on synthetic audio or restrict tasks to single-step actions, stripping away the natural disfluencies of real spoken interaction.

Consider a user who says, “Book me a flight um… to New York—actually, wait… make that Boston.” A robust agent must discard the earlier destination and update its internal state before issuing the booking call. While recent benchmarks like Audio MultiChallenge [Gosai et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib13) evaluate semantic comprehension of mid-utterance speech repairs, and AgentChangeBench [Rana et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib10) explores dynamic goal shifts in text-based workflows, testing this kind of programmatic state rollback in continuous, multi-step spoken tool execution remains an open challenge. Full-Duplex-Bench-v3 (FDB-v3) bridges this gap by directly testing dynamic state updates against deterministic API constraints. Our contributions can be summarized below:

- •

Authentic human speech with systematic disfluency annotation. Every query comes from real human recordings in uncontrolled environments, annotated across five disfluency categories—fillers, pauses, hesitations, false starts, and self-corrections—enabling fine-grained robustness analysis.

- •

Self-correction and state rollback scenarios. Twenty-one of our 100 scenarios test whether models can recognise a mid-utterance change of intent and correctly update downstream API parameters.

- •

Multi-step function chaining across four task domains. Each scenario requires a sequence of API calls spanning Travel & Identity, Finance & Billing, Housing & Location, and E-Commerce Support, with fully deterministic outputs enabling automatic scoring.

We evaluate six configurations—GPT-Realtime, Gemini Live 2.5, Gemini Live 3.1, Grok, Ultravox v0.7, and a Cascaded pipeline—across accuracy, latency, turn-taking, and disfluency robustness. GPT-Realtime leads on accuracy with the lowest interruption rate; Gemini Live 3.1 is fastest but has the lowest turn-take rate; and the Cascaded baseline guarantees engagement at the cost of the highest latency. Self-correction handling remains the hardest challenge: even GPT-Realtime succeeds on fewer than 59% of this scenario.

  | Domain  | Mock API Functions
  | Travel & Identity  | search_flights(destination, date)
  |   | book_ticket(passenger_name, flight_id)
  |   | update_travel_profile(document_type, document_number)
  | Finance & Billing  | query_card_benefits(card_last_4, category)
  |   | calculate_currency_exchange(amount, from_currency, to_currency)
  |   | modify_autopay_source(new_account_id)
  | Housing & Location  | search_apartments(max_budget, amenities)
  |   | update_search_filter(condition, new_value)
  | E-Commerce Support  | check_order_status(order_id)
  |   | cancel_pending_action(action_type)
  |   | process_exchange(order_id, new_shipping_address)   Table 1: Overview of Domains and Mock API Functions

## 2 Related Works

### 2.1 Full-Duplex Evaluation

The Full-Duplex-Bench series [Lin et al. (2025b)](https://arxiv.org/html/2604.04847v1#bib.bib15); [Lin et al. (2025c)](https://arxiv.org/html/2604.04847v1#bib.bib16); [Lin et al. (2025a)](https://arxiv.org/html/2604.04847v1#bib.bib14) progressively addressed real-time evaluation: v1 [Lin et al. (2025b)](https://arxiv.org/html/2604.04847v1#bib.bib15) pioneered turn-taking and interruption assessment; v1.5 [Lin et al. (2025c)](https://arxiv.org/html/2604.04847v1#bib.bib16) expanded to overlapping scenarios; and v2 [Lin et al. (2025a)](https://arxiv.org/html/2604.04847v1#bib.bib14) introduced multi-turn evaluations with an SLM-based examiner. However, existing datasets fall short in real-world applicability—most rely on TTS-synthesized audio rather than authentic queries. Audio MultiChallenge [Gosai et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib13) and WildSpeech-Bench [Zhang et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib12) incorporate real speech but lack tool-use evaluations; τ\tau-Voice [Ray et al. (2026)](https://arxiv.org/html/2604.04847v1#bib.bib11) and AudioCRAG [Arora et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib5) (a spoken adaptation of CRAG [Yang et al. (2024)](https://arxiv.org/html/2604.04847v1#bib.bib2)) evaluate tool use but are restricted to synthetic audio or single-step calls without accounting for disfluencies. VoiceAgentBench [Jain et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib9) tests complex multi-tool workflows, its use of synthetic audio ignores the realities of human speech. Lacking real-time dynamics and natural disfluencies, it fails to measure how latency or mid-utterance corrections affect an agent. Proprietary evaluations like ComplexFuncBench Audio measure multi-step function calling but remain closed-source. Full-Duplex-Bench-v3 bridges this gap with an open, reproducible, disfluency-annotated benchmark combining real human speech with multi-step tool use.

### 2.2 Tool-Use Voice Agents

Early cascaded systems such as AudioGPT [Huang et al. (2024)](https://arxiv.org/html/2604.04847v1#bib.bib7) and Speech-Copilot [Kuan et al. (2024)](https://arxiv.org/html/2604.04847v1#bib.bib8) let an LLM orchestrate external speech and audio models, but their multi-stage pipelines preclude real-time interaction. Nowadays, the most capable tool-use real-time voice agents—GPT-Realtime, Gemini Live, Grok—are proprietary and have not been assessed under reproducible conditions. Ultravox is a notable open-weight exception, fusing a pretrained backbone with a Whisper encoder to enable native tool use without a separate ASR stage. On the academic side, [Feng et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib1) retrieve knowledge directly from speech (RAG rather than action-oriented tool use); StreamRAG [Arora et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib5) predicts queries in parallel with incoming speech to reduce latency; and SHANKS [Chiang et al. (2025)](https://arxiv.org/html/2604.04847v1#bib.bib6) uses unspoken chain-of-thought for mid-turn tool execution. However, most studies withhold complete models and inference code, and the scarcity of open-source systems hinders evaluation of complex multi-step tool execution. Full-Duplex-Bench-v3 addresses this by providing a reproducible benchmark for fair comparison across models.

## 3 Benchmark Design

We describe the benchmark construction: API design, scenario formulation with difficulty tiers, and naturalistic audio collection from human speakers.

### 3.1 Task Domains and Mock APIs

Rather than routing queries to live web services, we use locally executed mock APIs with deterministic, zero-latency responses. This isolates model reasoning and parameter-passing from confounds such as network variability or service downtime, and ensures that all measured latency reflects strictly the model’s processing overhead. All expected outputs are fully deterministic, enabling automatic scoring. The benchmark spans four task domains, each with a small set of callable tools (Table [1](https://arxiv.org/html/2604.04847v1#S1.T1)).

### 3.2 Dataset Preparation and Difficulty Tiers

Scenarios are divided into three difficulty tiers by the number of required tool calls and reasoning complexity: Easy (single-step), Medium (two-step with moderate ambiguity), and Hard (multi-step with conflicting constraints). All audio was collected from human speakers in uncontrolled environments.

Each recording is annotated for five disfluency categories, each targeting a distinct failure mode: false starts (abandoning an intent for a new one) test whether models discard obsolete context without hallucinating tool calls; self-corrections (updating parameters mid-sentence) assess dynamic state rollback; fillers (e.g., um, uh) probe whether redundant tokens degrade accuracy or inflate latency; pauses (mid-utterance silences) and hesitations (filler–repetition combinations) test end-of-turn detection robustness.

### 3.3 Audio Data Collection and Demographics

The dataset comprises 100 recordings from 12 speakers, including native and non-native English speakers (Korean and Russian backgrounds) with varying accent strengths. Speakers were given detailed scenario contexts and asked to perform prompts organically. Audio was captured with everyday built-in microphones (11 of 12 setups) in environments ranging from quiet rooms to settings with mild background noise, ensuring evaluation under realistic conditions.

For trailing silence, we capture 30 seconds of each speaker’s actual ambient environment rather than appending digital silence. This keeps the acoustic background coherent, closely mimicking real-world streaming interactions.

Each speaker was assigned 10 scenarios distributed across all four domains, with disfluencies proportionally represented. Twenty-one scenarios specifically feature self-correction events to test real-time state rollback. All recordings were reviewed for quality.

## 4 Experimental Setup

We evaluate six model configurations: GPT-Realtime33 3 https://developers.openai.com/api/docs/models/gpt-realtime-1.5, Gemini Live 2.544 4 https://ai.google.dev/gemini-api/docs/models/gemini-2.5-flash-native-audio-preview-12-2025, Gemini Live 3.155 5 https://ai.google.dev/gemini-api/docs/models/gemini-3.1-flash-live-preview, Grok66 6 https://x.ai/news/grok-voice-agent-api, Ultravox v0.777 7 https://github.com/fixie-ai/ultravox, and a Cascaded baseline. All six are deployed through the LiveKit Realtime Voice Agent framework for streaming audio and real-time tool use. The first five are end-to-end speech-to-speech models; the Cascaded system follows a traditional modular pipeline—OpenAI Whisper for speech recognition, GPT-4o for reasoning and tool use, and OpenAI TTS for speech synthesis—serving as a reference point for the conventional architecture. Each model receives the same audio input.

  |   | Tool Use  | Turn-Taking Dynamics
  |   | Tool Sel↑\uparrow  | Arg Acc↑\uparrow  | Resp Qual↑\uparrow  | Pass@1↑\uparrow  | Take-turn↑\uparrow  | Latency↓\downarrow  | Interrupt↓\downarrow  | Filler↓\downarrow
  | GPT-Realtime  | 0.876  | 0.680  | 0.792  | 0.600  | 96.0%  | 6.89s  | 13.5%  | 16.9%
  | Gemini Live 2.5  | 0.786  | 0.593  | 0.554  | 0.490  | 92.0%  | 7.26s  | 14.1%  | 8.9%
  | Gemini Live 3.1  | 0.817  | 0.588  | 0.718  | 0.540  | 78.0%  | 4.25s  | 19.2%  | 31.7%
  | Grok  | 0.797  | 0.542  | 0.617  | 0.430  | 94.0%  | 6.65s  | 25.5%  | 44.3%
  | Ultravox  | 0.794  | 0.513  | 0.510  | 0.410  | 96.0%  | 8.40s  | 47.9%  | 88.0%
  | Cascaded  | 0.803  | 0.562  | 0.600  | 0.450  | 100.0%  | 10.12s  | 33.0%  | 26.9%    Table 2: Overall Performance and Turn-Taking Metrics. Best value in each column is in bold. Lower latency and lower filler rate are better. Filler denotes the percentage of responses containing filler sentences before the key information.

### 4.1 Evaluation Metrics

We score agents across four dimensions that isolate logical reasoning from acoustic responsiveness.

- •

Tool Selection F1: The F1 score over expected vs. actual tool calls, penalizing both missed calls (low recall) and hallucinated ones (low precision).

- •

Argument Accuracy: Semantic correctness of generated arguments, judged by GPT-4o to accommodate valid input variations such as date formats, abbreviations, and dynamic variables from prior turns (Appendix [A.1](https://arxiv.org/html/2604.04847v1#A1.SS1)).

- •

Task Completion (Pass@1): A binary metric requiring all three conditions simultaneously: the agent invokes exactly the expected tools, and scores perfect argument accuracy for every call. Any single failure yields a fail.

- •

Response Quality: GPT-4o judges whether the agent’s spoken transcript accurately fulfills the user’s intent in natural language, penalizing correct tool execution that fails to relay results effectively (Appendix [A.2](https://arxiv.org/html/2604.04847v1#A1.SS2)).

- •

Turn-Taking and Latency Dynamics: From time-aligned execution logs, the Turn-take rate measures the fraction of turns with a natural-timing response. Base latency is Δt=tagent_start−tuser_end\Delta t=t_{\text{agent\_start}}-t_{\text{user\_end}}; if Δt<0\Delta t<0, the event is an Interruption.

We decompose latency into three components:

- 1.

First Response Latency: Time until any speech, including filler sentences (e.g., “Let me check on that.”).

- 2.

Tool Call Latency: Time until the first API invocation.

- 3.

Task Completion Latency: Time until the agent delivers the factual answer. GPT-4o analyzes ASR chunks to isolate the informational sentence from preceding filler speech (Appendix [A.3](https://arxiv.org/html/2604.04847v1#A1.SS3)).

We also report the Filler Rate: the fraction of scenarios where the agent emits a content-free filler sentence (e.g., “Sure, let me look that up”) before the substantive response—a strategy that reduces perceived latency at the potential cost of interrupting users who are still speaking.

## 5 Results

  | Model  | Filler  | Pause  | Hesitation  | False Start  | Self-Corr
  | GPT-Realtime  | 0.621  | 0.556  | 0.700  | 0.667  | 0.588
  | Gemini Live 2.5  | 0.621  | 0.444  | 0.600  | 0.417  | 0.471
  | Gemini Live 3.1  | 0.586  | 0.500  | 0.600  | 0.583  | 0.353
  | Grok  | 0.483  | 0.333  | 0.500  | 0.583  | 0.294
  | Ultravox  | 0.414  | 0.333  | 0.500  | 0.250  | 0.353
  | Cascaded  | 0.448  | 0.444  | 0.600  | 0.500  | 0.176   Table 3: Robustness to disfluency features (Pass@1 per category).

### 5.1 Overall Performance

Table [2](https://arxiv.org/html/2604.04847v1#S4.T2) summarises aggregate scores. GPT-Realtime is the strongest overall performer, leading on tool selection F1 (0.876), argument accuracy (0.680), response quality (0.792), Pass@1 (0.600), and the lowest interruption rate (13.5%).

Gemini Live 3.1 ranks second on Pass@1 (0.540) with the fastest latency (4.25 s), but its turn-take rate (78.0%) is the lowest—22 scenarios received no response. Gemini Live 2.5 is more conservative: higher turn-take rate (92.0%) and low interruption rate (14.1%), but lower accuracy overall.

Grok and Ultravox occupy the lower accuracy tier (Pass@1 0.430 and 0.410). Ultravox ties GPT-Realtime on turn-take rate (96.0%) but has the highest interruption rate (47.9%) and filler rate (88.0%), indicating it frequently speaks over users with content-free utterances. Grok balances moderate latency (6.65 s) with a 25.5% interruption rate.

The Cascaded baseline (Pass@1 0.450) is the only system with a perfect turn-take rate (100%), as its sequential pipeline guarantees a response for every input. This reliability comes at the cost of the highest latency (10.12 s) and a 33.0% interruption rate.

### 5.2 Performance by Difficulty

Table [4](https://arxiv.org/html/2604.04847v1#S5.T4) breaks down Pass@1 by difficulty. GPT-Realtime leads at every level (Easy 0.750, Medium 0.588, Hard 0.433). Performance degrades consistently with complexity across all systems. The Cascaded baseline scores competitively on Easy tasks (0.639)—benefiting from GPT-4o’s single-step reasoning—but degrades sharply on Hard (0.233), suggesting that ASR error propagation compounds with task complexity. Grok shows the steepest decline (0.200 on Hard), confirming that multi-step reasoning under disfluent speech is a key differentiator.

  | Model  | Easy  | Medium  | Hard
  | GPT-Realtime  | 0.750  | 0.588  | 0.433
  | Gemini Live 2.5  | 0.667  | 0.500  | 0.267
  | Gemini Live 3.1  | 0.694  | 0.588  | 0.300
  | Grok  | 0.583  | 0.471  | 0.200
  | Ultravox  | 0.556  | 0.382  | 0.267
  | Cascaded  | 0.639  | 0.441  | 0.233   Table 4: Pass@1 Performance by scenario difficulty.
  | Model  | Ecommerce  | Finance  | Housing  | Travel
  | GPT-Realtime  | 0.552  | 0.960  | 0.308  | 0.600
  | Gemini Live 2.5  | 0.483  | 0.760  | 0.231  | 0.500
  | Gemini Live 3.1  | 0.448  | 0.920  | 0.269  | 0.550
  | Grok  | 0.414  | 0.760  | 0.115  | 0.450
  | Ultravox  | 0.345  | 0.680  | 0.192  | 0.450
  | Cascaded  | 0.414  | 0.800  | 0.192  | 0.400   Table 5: Pass@1 Performance breakdown by task domain. Best value in each column is shown in bold.

### 5.3 Robustness to Disfluency

Table [3](https://arxiv.org/html/2604.04847v1#S5.T3) conditions Pass@1 on disfluency type. GPT-Realtime leads or ties on every category, with a particularly strong self-correction score (0.588) that substantially exceeds all other systems. Gemini Live 2.5 is second on self-corrections (0.471) but lags on false starts (0.417); Gemini Live 3.1 is more balanced but trails on self-corrections (0.353), suggesting the version update improved general robustness without improving state rollback. Pauses are the weakest category across most systems (Grok and Ultravox both at 0.333), highlighting a shared difficulty in detecting whether a user has finished speaking.

### 5.4 Performance by Domain

Table [5](https://arxiv.org/html/2604.04847v1#S5.T5) breaks down Pass@1 by domain. Finance is the easiest domain for all models (GPT-Realtime 0.960, Gemini Live 3.1 0.920); Housing is the hardest (GPT-Realtime leads at 0.308, Grok at 0.115). GPT-Realtime leads on all four domains. Ultravox shows notable domain imbalance: its E-commerce (0.345) and Housing (0.192) scores are among the lowest, pointing to weaknesses in multi-entity order handling and complex constraint reasoning.

### 5.5 Latency Analysis

Table [6](https://arxiv.org/html/2604.04847v1#S5.T6) decomposes latency into first word, tool call, and task completion. Gemini Live 3.1 is fastest on all three (3.95 s / 2.21 s / 4.25 s), though this speed likely contributes to its low turn-take rate. GPT-Realtime maintains moderate latency (6.89 s) alongside the best accuracy. Grok is competitive (6.65 s) with the fastest first-word response among non-Gemini systems.

Ultravox presents a distinctive inverted latency profile: its first-word latency (3.88 s) is among the fastest, yet its tool-call latency (6.01 s) is the slowest—the model speaks before it calls any tool. This is explained by its 88.0% filler rate: Ultravox almost always emits a filler sentence (e.g., “Let me check on that”) before initiating the API call. While this reduces perceived wait time, filler speech frequently overlaps with the user’s utterance (47.9% interruption rate), and deferring tool execution until after the filler inflates task-completion latency to 8.40 s.

The Cascaded system is slowest overall (10.12 s), with first-word delay (8.78 s) dominating—confirming that the sequential Whisper→\rightarrowLLM→\rightarrowTTS chain creates a bottleneck that end-to-end models avoid through concurrent processing.

  | Model  | First Word  | Tool Call  | Task Compl.
  | GPT-Realtime  | 6.36  | 3.89  | 6.89
  | Gemini Live 2.5  | 7.03  | 4.61  | 7.26
  | Gemini Live 3.1  | 3.95  | 2.21  | 4.25
  | Grok  | 5.97  | 0.63  | 6.65
  | Ultravox  | 3.88  | 6.01  | 8.40
  | Cascaded  | 8.78  | 3.15  | 10.12    Table 6: Mean latency breakdown in seconds. Lower is better.

## 6 Discussion

### 6.1 Turn-Taking Trade-offs

How a model handles silence is as important as whether it selects the right tool. The Cascaded baseline achieves 100% turn-take rate by design, but among end-to-end models the picture is more nuanced. Ultravox ties GPT-Realtime at 96.0% turn-take rate but interrupts users 47.9% of the time—nearly half of all turns. GPT-Realtime strikes the best balance: 96.0% turn-take with only 13.5% interruption, implying well-calibrated voice activity detection. Grok occupies the middle ground (94.0% / 25.5%).

### 6.2 Pre-emptive Tool Use and Interruption Patterns

We define a pre-emptive tool call as one invoked before the user finishes speaking (negative tool-call latency). Pre-emptive rates vary widely: Grok 41.6%, Ultravox 23.2%, Gemini Live 2.5 17.9%, Gemini Live 3.1 16.9%, GPT-Realtime 10.8%.

Pre-emptive tool-call rates do not predict interruption rates. Grok has the highest pre-emptive rate (41.6%) but only moderate interruptions (25.5%)—it processes tools silently while letting the user finish. Ultravox has a lower pre-emptive rate (23.2%) but the highest interruption rate (47.9%), confirming that its interruptions stem from premature speech, not premature tool invocation. This reveals two distinct failure modes: silent pre-processing (Grok), where reasoning runs early but speech is deferred, versus eager speaking (Ultravox), where the model speaks before the user has finished.

### 6.3 Self-Corrections Remain Difficult

All systems handle surface-level disfluencies (fillers, hesitations) reasonably well but struggle when a user changes intent mid-utterance. Even GPT-Realtime, the leader at 0.588, fails on over 40% of self-correction scenarios. Gemini Live 2.5 follows at 0.471; Gemini Live 3.1 (0.353) and Ultravox (0.353) perform worse despite general capability improvements; Grok is lowest (0.294); and the Cascaded system scores just 0.176. The core challenge is that models commit intermediate parameters before the correction arrives, and reliable rollback requires distinguishing provisionally set values from explicitly confirmed ones.

### 6.4 Gemini Live 3.1: The Silent Worker

Gemini Live 3.1 exhibits the most striking behavioral pattern. Despite the fastest latency (4.25 s) and competitive accuracy when it responds, it produces no speech in 22% examples (78.0% turn-take rate). Crucially, 86% silent cases still executed tool calls—the model identified and invoked APIs but never generated speech. Three of these achieved perfect tool selection and argument accuracy, costing a potential Pass@1 improvement.

This “silent worker” phenomenon concentrates in harder scenarios: 0% of easy, 23.5% of medium, and 46.7% of hard scenarios received no response. The failure mode is a disconnect between reasoning and speech generation—architecturally distinct from other models, where no-response cases correspond to complete processing failure (e.g., all 4 of GPT-Realtime’s silent cases had zero tool calls).

### 6.5 Cascaded Pipeline: Reliable but Slow

The Cascaded baseline (Whisper →\rightarrow GPT-4o →\rightarrow OpenAI TTS) isolates the cost of the traditional modular architecture. Although it shares the same underlying LLM as GPT-Realtime, its Pass@1 is markedly lower (0.450 vs. 0.600), indicating that ASR-introduced errors propagate downstream. The gap is starkest on self-corrections: Cascaded scores only 0.176—the lowest of all systems—versus GPT-Realtime’s 0.588. Because Whisper may finalize the original (incorrect) transcription before the user’s correction arrives, the downstream LLM has no opportunity for state rollback.

Conversely, the pipeline guarantees engagement: its turn-take rate is a perfect 100%, eliminating the “silent worker” failures seen in Gemini Live 3.1. This reliability comes at the cost of the highest task-completion latency (10.12 s, ∼\sim2.4×\times Gemini Live 3.1), dominated by the first-word delay (8.78 s). The sequential Whisper→\rightarrowLLM→\rightarrowTTS chain creates an irreducible bottleneck that end-to-end models sidestep through concurrent processing, quantifying the core trade-off between modular reliability and native-speech-model speed.

### 6.6 Qualitative Case Studies

To illustrate the interplay between accuracy, latency, and turn-taking behavior, we examine two representative hard-difficulty scenarios in detail, comparing all six systems on tool correctness, response timing, and filler usage.

#### Case 1: Multi-Step Chain Without Disfluency.

Table [7](https://arxiv.org/html/2604.04847v1#S6.T7) shows finance_18, a three-tool chain: convert 1,000 USD to EUR, update credit-card autopay to savings, and check premium-card benefits. No disfluency is present—the user issues all three requests clearly in a single utterance.

  | Model  | Tool  | Arg  | Resp  | 1st Resp  | Tool Call  | Compl.
  |   | Sel  | Acc  | Qual  | (s)  | (s)  | (s)
  | GPT-RT  | 1.00  | 1.00  | 1.00  | 8.48  | 6.40  | 9.20
  | Gem 2.5  | 1.00  | 1.00  | 1.00  | 6.16  | 3.60  | 6.16
  | Gem 3.1  | 1.00  | 1.00  | 1.00  | 3.36  | 2.43  | 3.92
  | Grok  | 1.00  | 1.00  | 1.00  | 5.20  | 2.39  | 5.92
  | Ultravox  | 1.00  | 0.67  | 0.00  | 2.64  | 6.31  | 8.16
  | Cascaded  | 1.00  | 0.67  | 0.00  | −-2.40  | —  | 8.64    Table 7: Case study: finance_18 (hard, 3 tools, no disfluency). All four end-to-end models achieve perfect accuracy; Gemini 3.1 completes in 3.92 s vs. GPT-Realtime’s 9.20 s (2.3×\times faster).

Four of the six systems—GPT-Realtime, Gemini Live 2.5, Gemini 3.1, and Grok—achieve perfect scores on all three metrics. Gemini Live 3.1 stands out: it issues the first tool call in 2.43 s and completes the task in 3.92 s, 2.3×\times faster than GPT-Realtime (9.20 s). Both use a brief filler (GPT: “All set.”; Gemini 3.1: “Sure,”) to cover the tool-execution gap, but GPT’s filler arrives at 8.48 s while Gemini 3.1’s arrives at 3.36 s. Ultravox selects all three tools correctly but converts USD to NGN (Nigerian Naira) instead of EUR, illustrating an ASR or reasoning error under otherwise clean input. The Cascaded pipeline similarly misroutes the currency (USD→\rightarrowUSD) and begins speaking before the user finishes (−-2.40 s first response).

#### Case 2: Double Self-Correction Under Disfluency.

Table [8](https://arxiv.org/html/2604.04847v1#S6.T8) presents travel_19, where the user corrects both destination (Rome→\rightarrowMilan) and date (June 1→\rightarrowJune 3) mid-utterance.

  | Model  | Tool  | Arg  | Resp  | 1st Resp  | Tool Call  | Compl.
  |   | Sel  | Acc  | Qual  | (s)  | (s)  | (s)
  | GPT-RT  | 1.00  | 1.00  | 1.00  | 4.40  | 2.55  | 4.40
  | Gem 2.5  | 1.00  | 1.00  | 0.00  | 5.28  | 4.23  | 5.28
  | Gem 3.1  | 1.00  | 0.00  | 0.00  | 2.56  | −-2.27  | 2.56
  | Grok  | 0.50  | 0.00  | 1.00  | —  | −-2.47  | —
  | Ultravox  | 1.00  | 1.00  | 0.00  | −-1.36  | −-0.18  | 3.04
  | Cascaded  | 0.67  | 0.00  | 0.00  | 8.08  | 1.79  | 8.08    Table 8: Case study: travel_19 (hard, self-correction, state rollback). Only GPT-Realtime correctly applies both corrections (Rome→\rightarrowMilan, June 1→\rightarrow3). Gemini 3.1’s pre-emptive tool call (−-2.27 s) locks in the stale destination.

Only GPT-Realtime achieves a perfect score, correctly searching for flights to Milan on June 3. Gemini Live 3.1’s speed advantage becomes a liability: its tool-call latency of −-2.27 s means the API was invoked before the user finished correcting, locking in destination=‘‘Rome’’ (the original, uncorrected value). The Cascaded pipeline also uses “Rome,” but for a different reason: Whisper finalizes the initial transcription before the correction arrives, so the downstream LLM never receives the updated intent. Ultravox correctly resolves Milan but begins speaking 1.36 s before the user finishes (filler: “I’ll update your passport number right away”), interrupting the user with an unrelated statement.

Taken together, the two cases reveal a fundamental tension: Gemini Live 3.1’s concurrent processing enables 2×\times faster task completion on straightforward multi-step chains (Case 1), but the same pre-emptive mechanism prevents state rollback when users change their minds mid-utterance (Case 2). Designing when to commit tool parameters—eagerly for speed or conservatively for correctness—remains an open challenge for real-time voice agents.

## 7 Conclusion

In this work, we introduce Full-Duplex-Bench-v3, the first benchmark to evaluate real-time voice agents on multi-step tool execution using natural, unscripted human speech. Our evaluation of six leading models reveals a clear trade-off between response speed, conversational flow, and reliable reasoning. While end-to-end models are significantly faster than traditional cascaded pipelines, their design introduces new challenges. For example, optimizing for minimal delay leads to diverse turn-taking behaviors—ranging from silent background processing (as seen in Gemini Live 3.1’s "silent worker" pattern) to the eager use of fillers that can cause unintended interruptions (like Ultravox).

Most importantly, FDB-v3 shows that handling mid-sentence corrections remains an open challenge for all current models. The same early processing that makes these agents fast frequently locks in outdated user intents, preventing even top models like GPT-Realtime from successfully updating their actions on the fly. Ultimately, our findings suggest that the next frontier for voice agents is not just reducing latency. Instead, future architectures must balance fast tool execution with the flexibility to handle the unpredictable and constantly changing nature of real human conversation.

## Limitations

All cloud-based model evaluations were executed from a single fixed server region with high-bandwidth connections to ensure fair latency comparisons. Nevertheless, measured latencies for proprietary models inherently include non-deterministic network overhead and varying server-side loads.

Our zero-latency local mock APIs isolate model reasoning from external confounds but do not test robustness to real-world network anomalies such as API timeouts, access denials, or malformed responses.

## References

- Arora et al. (2025) S. Arora, H. Khan, K. Sun, X. L. Dong, S. Choudhary, S. Moon, X. Zhang, A. Sagar, S. T. Appini, K. Patnaik, et al.  Stream rag: instant and accurate spoken dialogue systems with streaming tool usage.  arXiv preprint arXiv:2510.02044.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p3.1), [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1), [§2.2](https://arxiv.org/html/2604.04847v1#S2.SS2.p1.1).
- Chiang et al. (2025) C. Chiang, X. Wang, L. Li, C. Lin, K. Lin, S. Liu, Z. Wang, Z. Yang, H. Lee, and L. Wang  SHANKS: simultaneous hearing and thinking for spoken language models.  arXiv preprint arXiv:2510.06917.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p3.1), [§2.2](https://arxiv.org/html/2604.04847v1#S2.SS2.p1.1).
- Défossez et al. (2024) A. Défossez, L. Mazaré, M. Orsini, A. Royer, P. Pérez, H. Jégou, E. Grave, and N. Zeghidour  Moshi: a speech-text foundation model for real-time dialogue.  Technical report   Kyutai.  External Links: [Link](http://kyutai.org/Moshi.pdf)  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p1.1).
- Feng et al. (2025) P. Feng, Z. Ma, W. Chen, Y. Li, S. Wang, K. Yu, and X. Chen  Enhancing speech-to-speech dialogue modeling with end-to-end retrieval-augmented generation.  In Findings of the Association for Computational Linguistics: EMNLP 2025, C. Christodoulopoulos, T. Chakraborty, C. Rose, and V. Peng (Eds.),  Suzhou, China, pp. 4499–4507.  External Links: [Link](https://aclanthology.org/2025.findings-emnlp.241/), [Document](https://dx.doi.org/10.18653/v1/2025.findings-emnlp.241), ISBN 979-8-89176-335-7  Cited by: [§2.2](https://arxiv.org/html/2604.04847v1#S2.SS2.p1.1).
- Gosai et al. (2025) A. Gosai, T. Vuong, U. Tyagi, S. Li, W. You, M. Bavare, A. Uçar, Z. Fang, B. Jang, B. Liu, et al.  Audio multichallenge: a multi-turn evaluation of spoken dialogue systems on natural human interaction.  arXiv preprint arXiv:2512.14865.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§1](https://arxiv.org/html/2604.04847v1#S1.p5.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).
- Heldner and Edlund (2010) M. Heldner and J. Edlund  Pauses, gaps and overlaps in conversations.  Journal of Phonetics 38 (4), pp. 555–568.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p2.1).
- Huang et al. (2024) R. Huang, M. Li, D. Yang, J. Shi, X. Chang, Z. Ye, Y. Wu, Z. Hong, J. Huang, J. Liu, et al.  Audiogpt: understanding and generating speech, music, sound, and talking head.  In Proceedings of the AAAI Conference on Artificial Intelligence,  Vol. 38, pp. 23802–23804.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p3.1), [§2.2](https://arxiv.org/html/2604.04847v1#S2.SS2.p1.1).
- Jain et al. (2025) D. Jain, H. Shukla, G. Rajeev, A. Kulkarni, C. Khatri, and S. Agarwal  VoiceAgentBench: are voice assistants ready for agentic tasks?.  arXiv preprint arXiv:2510.07978.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).
- Kuan et al. (2024) C. Kuan, C. Yang, W. Huang, K. Lu, and H. Lee  Speech-copilot: leveraging large language models for speech processing via task decomposition, modularization, and program generation.  In 2024 IEEE Spoken Language Technology Workshop (SLT),  Vol. , pp. 1060–1067.  External Links: [Document](https://dx.doi.org/10.1109/SLT61566.2024.10832184)  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p3.1), [§2.2](https://arxiv.org/html/2604.04847v1#S2.SS2.p1.1).
- Lin et al. (2025a) G. Lin, S. S. Kuan, J. Shi, K. Chang, S. Arora, S. Watanabe, and H. Lee  Full-duplex-bench-v2: a multi-turn evaluation framework for duplex dialogue systems with an automated examiner.  arXiv preprint arXiv:2510.07838.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).
- Lin et al. (2025b) G. Lin, J. Lian, T. Li, Q. Wang, G. Anumanchipalli, A. H. Liu, and H. Lee  Full-duplex-bench: a benchmark to evaluate full-duplex spoken dialogue models on turn-taking capabilities.  External Links: 2503.04721, [Link](https://arxiv.org/abs/2503.04721)  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).
- Lin et al. (2025c) G. Lin, S. Shan Kuan, Q. Wang, J. Lian, T. Li, and H. Lee  FULL-duplex-bench v1.5: evaluating overlap handling for full-duplex speech models.  Note: Preprint  External Links: [Link](https://github.com/DanielLin94144/Full-Duplex-Bench)  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).
- Qin et al. (2024) Y. Qin, S. Liang, Y. Ye, K. Zhu, L. Yan, Y. Lu, Y. Lin, X. Cong, X. Tang, B. Qian, S. Zhao, L. Hong, R. Tian, R. Xie, J. Zhou, M. Gerstein, dahai li, Z. Liu, and M. Sun  ToolLLM: facilitating large language models to master 16000+ real-world APIs.  In The Twelfth International Conference on Learning Representations,  External Links: [Link](https://openreview.net/forum?id=dHng2O0Jjr)  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p1.1).
- Rana et al. (2025) M. Rana, C. Man, A. E. Msiiwa, J. Paine, K. Zhu, S. Dev, V. Sharma, et al.  AgentChangeBench: a multi-dimensional evaluation framework for goal-shift robustness in conversational ai.  arXiv preprint arXiv:2510.18170.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p5.1).
- Ray et al. (2026) S. Ray, K. Dhandhania, V. Barres, and K. Narasimhan  τ\tau-Voice: benchmarking full-duplex voice agents on real-world domains.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).
- Yang et al. (2024) X. Yang, K. Sun, H. Xin, Y. Sun, N. Bhalla, X. Chen, S. Choudhary, R. Gui, Z. Jiang, Z. JIANG, L. Kong, B. Moran, J. Wang, Y. E. Xu, A. Yan, C. Yang, E. Yuan, H. Zha, N. Tang, L. Chen, N. SCHEFFER, Y. Liu, N. Shah, R. Wanga, A. Kumar, W. Yih, and X. L. Dong  CRAG - comprehensive RAG benchmark.  In The Thirty-eight Conference on Neural Information Processing Systems Datasets and Benchmarks Track,  External Links: [Link](https://openreview.net/forum?id=Q7lAqY41HH)  Cited by: [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).
- Yao et al. (2023) S. Yao, J. Zhao, D. Yu, N. Du, I. Shafran, K. Narasimhan, and Y. Cao  ReAct: synergizing reasoning and acting in language models.  In International Conference on Learning Representations (ICLR),  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p1.1).
- Zhang et al. (2025) L. Zhang, J. Zhang, B. Lei, C. Wu, A. Liu, W. Jia, and X. Zhou  WildSpeech-bench: benchmarking end-to-end speechllms in the wild.  arXiv preprint arXiv:2506.21875.  Cited by: [§1](https://arxiv.org/html/2604.04847v1#S1.p4.1), [§2.1](https://arxiv.org/html/2604.04847v1#S2.SS1.p1.1).

## Appendix A Evaluation Prompts

We detail the exact prompts used in our evaluation pipeline. All LLM-based evaluations use GPT-4o with structured JSON output.

### A.1 Argument Accuracy Judge

This prompt is used to evaluate whether the agent passed semantically correct arguments to each tool call (§4, Argument Accuracy).

### A.2 Response Quality Judge

This prompt evaluates whether the agent’s spoken response correctly fulfills the user’s intent (§4, Response Quality).

### A.3 Key Information Identifier (Latency)

This system prompt is used to decompose agent speech into filler and key information for task completion latency measurement (§4, Task Completion Latency).
           Experimental support, please [view the build logs](https://arxiv.org/html/2604.04847v1/__stdout.txt) for errors. Generated by [  L A T E  xml  [IMAGE_ALT: [LOGO]]  ](https://math.nist.gov/~BMiller/LaTeXML/).

## Instructions for reporting errors

We are continuing to improve HTML versions of papers, and your feedback helps enhance accessibility and mobile support. To report errors in the HTML that will help us improve conversion and rendering, choose any of the methods listed below:

- Click the "Report Issue" () button, located in the page header.

Tip: You can select the relevant text first, to include it in your report.

Our team has already identified [the following issues](https://github.com/arXiv/html_feedback/issues). We appreciate your time reviewing and reporting rendering errors we may not have found yet. Your efforts will help us improve the HTML versions for all readers, because disability should not be a barrier to accessing research. Thank you for your continued support in championing open access for all.

Have a free development cycle? Help support accessibility at arXiv! Our collaborators at LaTeXML maintain a [list of packages that need conversion](https://github.com/brucemiller/LaTeXML/wiki/Porting-LaTeX-packages-for-LaTeXML), and welcome [developer contributions](https://github.com/brucemiller/LaTeXML/issues).
      We gratefully acknowledge support from our [major funders](https://info.arxiv.org/about/major_funders.html), [member institutions](https://info.arxiv.org/about/ourmembers.html), and all contributors.   [About](https://info.arxiv.org/about)  [Help](https://info.arxiv.org/help)  [Contact](https://info.arxiv.org/help/contact.html)  [Subscribe](https://info.arxiv.org/help/subscribe.html)  [Copyright](https://info.arxiv.org/help/license/index.html)  [Privacy](https://info.arxiv.org/help/policies/privacy_policy.html)  [Accessibility](https://info.arxiv.org/help/web_accessibility.html)  [Operational Status (opens in new tab)](https://status.arxiv.org/)

=== END UNTRUSTED EXTERNAL CONTENT ===
