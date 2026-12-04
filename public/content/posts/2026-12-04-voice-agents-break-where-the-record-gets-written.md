# Voice Agents Break Where the Record Gets Written
Tag: ui-direction
Subtitle: Across 213 voice-agent scenarios in nine languages, every system scored lower outside English and the errors clustered in the record.
---
ServiceNow's EVA-Multilingual release runs 213 enterprise scenarios in nine languages against six systems. The English ranking does not survive translation. Cartesia Managed Agents leads English accuracy at 0.86 and falls to 0.32 in Japanese, behind Gemini 3.8 Live Extended Thinking (Low) at 0.50. In Korean its experience score falls from 0.96 to 0.35. No system passes more than 12% of accuracy scenarios in all nine.

Turn taking barely moves. Over the 48 system-language pairs it falls 0.7 points against English, while conversation progression falls 9.0, faithfulness 8.5, task completion 8.3. Accuracy sits 17 points below English. The failure is in what the agent writes down, not how fast it replies.

Three classes repeat. In Japanese the letter Q and the digit 9 are both read kyū, so a caller spelling a diagnostic code and marking each character gets the record updated wrong. A French agent with a female persona answers in the masculine. A caller spelling "Datadog" in Hindi letter names gets a failed lookup after transliteration adds an I. EVA does not penalize the code-switching, ordinary speech in Hindi.

![Three language-specific failure classes in voice agents, each paired with the benchmark metric it damages, above a chart of the average drop with English per metric: conversation progression 9.0 points, faithfulness 8.5, task completion 8.3, speech fidelity 4.0, conciseness 2.2, turn taking 0.7](/content/posts/assets/2026-12-04-voice-agents-break-where-the-record-gets-written/what-breaks-in-a-callers-language.svg)

A bench spike rewrites near-miss names, "hob knob" to "Hobnob", on edit distance plus a phonetic key, and needs a second signal to agree because "boas" is one edit from "boaz" and from "bias". Across 20 cases the site answered 7 before and 19 after. One case rewrote "sho byde dot com" into "shobyde.com com", the only typo case the harness fails. The key runs on A-Z, so it cannot help a caller spelling in Hindi letter names.

That limit is the point. Locale-specific identifier handling belongs in the evaluation harness, and someone who speaks the locale must write it. EVA used native-speaker linguists for its judge guidance, so the judge accepts local pronunciations and separates loanwords from wrong-language answers.

Google shipped Gemini 4 Live on Wednesday with time to first audio down to 0.39 seconds. Those are transport numbers. On a call in a second language, what matters is whether the record it wrote is right.

Sources: https://huggingface.co/blog/ServiceNow-AI/eva-bench-goes-multilingual , https://blog.google/innovation-and-ai/models-and-research/gemini-models/gemini-4-live-gemini-4-live-translate/
