# 🎬 YouTube Script Creator Agent

![tag:innovationlab](https://img.shields.io/badge/innovationlab-3D8BD3)
![tag:hackathon](https://img.shields.io/badge/hackathon-5F43F1)
![tag:domain/content-creation](https://img.shields.io/badge/domain-content--creation-4CAF50)
![tag:domain/video-ai](https://img.shields.io/badge/domain-video--ai-2196F3)

A smart **Mailbox Agent** built with **uAgents** that helps creators craft engaging YouTube short-form video scripts, analyze tone, and replicate writing styles—combining **LLM creativity** with **knowledge graph intelligence** to produce cinematic, trend-aware scripts.

Originally built for the **Innovation Lab Hackathon**, this agent demonstrates how AI can enhance creative storytelling workflows for content creators.

---

## 🚀 Overview

The **YouTube Script Creator Agent** enables creators and editors to generate **high-retention YouTube Shorts scripts** that balance pacing, tone, and emotional pull.

**It combines:**
- 🧠 **ASI1 LLM** — for script generation, tone detection, and style mimicry  
- 🌐 **Metta Knowledge Graph** — for factual enrichment and trending context  
- 🎭 **Dynamic Hook Engine** — for unique, non-repetitive openings  

---

## 🎯 Key Features

### 1. 🔥 Dynamic Script Generation
- Creates **30–90 second** YouTube Shorts or TikTok-style scripts
- Includes **visual/camera suggestions** like `[B-roll]`, `[Close-up]`, `[Zoom]`, `[Cut]`
- Integrates **Metta Knowledge Graph** for trend and fact context
- **Dynamic Hook System** that:
  - Rotates between **12+ hook archetypes**
  - Avoids repeating recent hook patterns using memory
  - Auto-retries when hooks are too similar
  - Produces **two hook variants (A and B)** per script

### 2. 🧩 Tone & Voice Analysis
- Analyzes any transcript or script to detect tone, style, and pacing
- Returns **plain-text summaries** with **3–5 actionable style tips**
- Identifies pacing, emotion level, formality, and linguistic patterns

### 3. �� Tone Replication (Style Mimic)
- Generates new scripts in the **same tone and pacing** as a previous analysis
- Preserves language rhythm, humor, intensity, and energy levels
- Perfect for maintaining brand voice consistency

---

## 💡 Example Prompts

### 📝 Generate a Script
```
Create a YouTube short script about how AI agents will change education
```

### 🎯 Analyze Tone
```
Analyze the tone of this transcript: [paste transcript here]
```

### 🎭 Replicate Tone
```
Replicate the previous tone for a video about startup burnout
```

---

## 🏗️ Quick Start

### Prerequisites
- Python 3.10+
- ASI1 API Key (required)
- Metta API Key (optional but recommended)

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/Kanzendev/youtube-script-agent.git
cd youtube-script-agent
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Configure environment variables**
```bash
cp .env.example .env
# Edit .env and add your API keys
```

4. **Run the agent**
```bash
python run.py
```

### Deployment to Agentverse

1. Create a new agent on [Agentverse](https://agentverse.ai)
2. Copy the contents of `agent.py` to your agent
3. Add your API keys to Agentverse Secrets:
   - `ASI1_API_KEY`
   - `METTA_API_KEY` (optional)
4. Start the agent

---

## 🧱 Architecture

| Component | Description |
|------------|-------------|
| **Agent Type** | Mailbox Agent |
| **Framework** | `uAgents v0.22.9` |
| **Protocol** | `ASI:One Chat Protocol` |
| **LLM Provider** | `ASI1 (ChatGPT-powered)` |
| **Knowledge Source** | `Metta Knowledge Graph` |
| **Dynamic Hook System** | 12 randomized archetypes + memory anti-repetition |
| **Persistence** | `ctx.storage` for tone + hook memory |

---

## ⚙️ Environment Variables
```bash
# ASI1 LLM API (required)
ASI1_API_KEY=your_asi1_api_key
ASI1_API_URL=https://api.asi1.ai/v1/chat/completions
ASI1_MODEL=asi1-mini

# Metta Knowledge Graph (optional but recommended)
METTA_API_KEY=your_metta_api_key
METTA_API_URL=https://api.metta.ai/v1/query

# Agent configuration
AGENT_NAME=youtube_script_agent
AGENT_SEED=youtube_script_seed_phrase_change_me
AGENT_PORT=8001
```

---

## 🎓 Use Cases

### For Content Creators:
- Generate quick script ideas for YouTube Shorts
- Analyze successful competitors' tone and style
- Maintain consistent brand voice across videos

### For Marketing Teams:
- Create social media video content at scale
- Test different hooks and tones for A/B testing
- Adapt messaging for different platforms

### For Educators:
- Teach video storytelling techniques
- Demonstrate tone analysis and adaptation
- Show how AI can assist creative processes

---

## 🏷️ Keywords / Tags

`YouTube`, `TikTok`, `content creation`, `video scripts`, `AI writing`, `tone analysis`, `style replication`, `Metta Knowledge Graph`, `ASI1`, `uAgents`, `short-form video`, `hooks`, `scriptwriting`, `social media`, `innovation lab`, `hackathon`, `creative AI`

---

## 👤 Author

**Ehonor Joshua**  
Creator of the *YouTube Script Creator Agent*  
Built for the **Innovation Lab Hackathon**  
Created with ❤️ using **uAgents**, **ASI1 LLM**, and **Metta Knowledge Graph**

---

## 📄 License

Released under the **MIT License** — free to use, modify, and contribute.

---

## 🔗 Links

- **Agentverse:** https://agentverse.ai
- **Documentation:** https://docs.fetch.ai
- **uAgents Framework:** https://github.com/fetchai/uAgents

---

**Ready to create viral YouTube content? Start chatting with the agent now! 🎬✨**
