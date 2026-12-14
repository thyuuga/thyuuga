# hyuuga

I’m a software engineer in Japan. I build [**Mio**](https://thyuuga.com/mio/about/), an AI companion, and tools I use every day.

<a href="https://thyuuga.com/mio/about/#atmosphere">
  <picture>
    <source media="(max-width: 600px)" srcset="./assets/mio-seasons-mobile.jpg">
    <img src="./assets/mio-seasons.jpg" alt="Mio’s room through four seasons, from spring blossoms and summer rain to an autumn sunset and winter snow.">
  </picture>
</a>

*What should Mio remember in December about a conversation we had in April?*

I want Mio to sound like herself as we get to know each other, whether we’re catching up or talking about a photo. The hard part of long-term memory is knowing when a joke we shared in April still fits the mood and when to let it rest.

[Architecture&nbsp;preview](https://github.com/thyuuga/mio-ai-companion-public#english) · [NLP&nbsp;Gateway](https://github.com/thyuuga/nlp-gateway-public) · [Emotion&nbsp;AI](https://github.com/thyuuga/emotion-ai-demo) · [Voice&nbsp;Playground](https://github.com/thyuuga/voice-assistant-playground)

## More from 2026

- [**Thy Recorder**](https://thyuuga.com/software/thy-recorder/) *(beta)* records a window or screen with Mac audio and mic input.
- [**BonStock**](https://thyuuga.com/software/bonstock/) pairs historical US stock and index data with investment tracking.
- [**Private Zone**](https://thyuuga.com/software/private-zone/) holds my journal and voice notes. I’m adding AI-assisted reflections.
- [**Memo Pad**](https://thyuuga.com/software/memo-pad/) is a self-hosted notebook for focused writing and daily tasks.

`TypeScript` `React` `Node.js` `Python` `Swift` `SQLite` `LLM APIs` `Vector search`

## Building with AI

I use Codex, Claude Code, and Gemini to design features and troubleshoot deployments. I often ask one agent to implement a change and another to look for the edge case we missed.

For Mio, I test whether different models can tell a plan from a memory. I also track latency and token costs. My regression tests cover BonStock’s drawdown calculations and Private Zone’s journal reflections. I’ve explored running Qwen locally with Ollama.

<picture>
  <source media="(max-width: 620px), (min-width: 768px) and (max-width: 940px)" srcset="./assets/codex-activity-mobile.svg">
  <img src="./assets/codex-activity.svg" alt="Daily token activity reported by Codex. Teal shows relative usage. Gray marks dates with no record.">
</picture>

---

🌙 [thyuuga.com](https://thyuuga.com/) · [GCP&nbsp;notes](https://github.com/thyuuga/gcp-ace-notes) · [Contact](https://thyuuga.com/#contact)
