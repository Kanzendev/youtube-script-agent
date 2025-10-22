"""
YouTube Script Creator Agent
A smart Mailbox Agent that generates engaging YouTube short-form video scripts,
analyzes tone, and replicates writing styles.

Author: Ehonor Joshua
Built for Innovation Lab Hackathon
"""

import os
import json
import re
import random
from datetime import datetime, timezone
from uuid import uuid4
from typing import Optional
from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    chat_protocol_spec,
    ChatMessage,
    ChatAcknowledgement,
    TextContent,
    StartSessionContent,
    EndSessionContent,
    MetadataContent,
)
import httpx

# =============================================================================
# Environment configuration
# =============================================================================
AGENT_NAME = os.environ.get("AGENT_NAME", "youtube_script_agent")
AGENT_SEED = os.environ.get("AGENT_SEED", "youtube_script_seed_phrase_change_me")
AGENT_PORT = int(os.environ.get("AGENT_PORT", "8001"))

# API Keys
ASI1_API_KEY = os.environ.get("ASI1_API_KEY", "")
ASI1_API_URL = os.environ.get("ASI1_API_URL", "https://api.asi1.ai/v1/chat/completions")
ASI1_MODEL = os.environ.get("ASI1_MODEL", "asi1-mini")

METTA_API_KEY = os.environ.get("METTA_API_KEY", "")
METTA_API_URL = os.environ.get("METTA_API_URL", "https://api.metta.ai/v1/query")

# Initialize Mailbox Agent
agent = Agent(
    name=AGENT_NAME,
    seed=AGENT_SEED,
    port=AGENT_PORT,
    mailbox=True
)

chat_proto = Protocol(spec=chat_protocol_spec)

# =============================================================================
# System prompts (PLAIN TEXT OUTPUT)
# =============================================================================
SCRIPT_GENERATION_SYSTEM = """You are an expert YouTube short-form video scriptwriter.

Goal: Produce a 30–90 second script the user can read aloud as-is.

Requirements:
- Open with a strong hook in the first 3 seconds
- High-energy pacing with short lines
- Use timestamps like (0–3s), (3–8s) to guide pacing
- Include clear visual/camera/clip suggestions inline in square brackets [like this]
- Make it conversational and engaging
- Keep the whole answer as plain readable text (no code blocks, no JSON)
- Do NOT wrap the response in quotes or parentheses
- Do NOT include any preamble—start with the script itself"""

TONE_ANALYSIS_SYSTEM = """You are an expert video content analyst.

Task: Analyze the provided transcript and describe its tone and voice in plain text.

Include:
- Primary tone (e.g., Active, Professional, Casual, Passive, Persuasive)
- Pacing, emotion level, formality
- Delivery style (e.g., fast/slow, energetic/calm, humorous/serious)
- Target audience
- Notable linguistic patterns (bullets allowed)
- 3–5 actionable tips to replicate this tone

Output rules:
- Plain text only (no code fences, no JSON)
- Use short paragraphs and/or bullets for readability"""

REPLICATE_TONE_SYSTEM = """You are a skilled writing mimic.

Task: Given a tone description (plain text) and a new topic, write a 30–90 second short-form script that MATCHES that tone.

Requirements:
- Start with a strong hook
- Use timestamps like (0–3s), (3–8s)
- Include brief visual/camera/clip suggestions in square brackets [like this]
- Keep the whole answer as plain readable text (no code blocks, no JSON)
- Do NOT add any preamble—start with the script"""

# =============================================================================
# Hook diversity utilities
# =============================================================================
HOOK_STYLES = [
    "Contrarian take (break a common belief in 1 line).",
    "Shock stat (lead with a surprising number).",
    "High-stakes question (direct, urgent).",
    "Cold-open anecdote (1–2 vivid lines, then reveal).",
    "Pattern interrupt (start mid-action, finish the thought).",
    "Mystery box (hint at the payoff without revealing it).",
    "Timeline jump (start at the climax, then rewind).",
    "Challenge the viewer (call-out, mini-dare).",
    "Hyper-specific scenario (relatable micro-scene).",
    "Analogy/metaphor (unexpected comparison).",
    "Authority signal (quote/source then flip it).",
    "Humorous twist (dry, fast punch)."
]

_word_re = re.compile(r"\w+")


def choose_hook_style(ctx: Context, sender: str) -> str:
    """Select a hook style that hasn't been used recently."""
    key = f"recent_hook_styles_{sender}"
    recent = ctx.storage.get(key) or []
    candidates = [s for s in HOOK_STYLES if s not in recent]
    style = random.choice(candidates or HOOK_STYLES)
    recent = ([style] + recent)[:5]
    try:
        ctx.storage.set(key, recent)
    except Exception:
        pass
    return style


def extract_first_hook_line(script_text: str) -> str:
    """Extract the first substantial line from the script."""
    lines = [ln.strip() for ln in script_text.split("\n") if ln.strip()]
    for ln in lines:
        if len(ln) > 15 and not ln.startswith("#") and not ln.startswith("**"):
            return ln
    return lines[0] if lines else ""


def tokenize(text: str) -> set:
    """Simple word tokenization."""
    return set(_word_re.findall(text.lower()))


def similarity(a: str, b: str) -> float:
    """Calculate Jaccard similarity between two texts."""
    ta, tb = tokenize(a), tokenize(b)
    if not ta or not tb:
        return 0.0
    return len(ta & tb) / len(ta | tb)


def is_too_similar_to_history(ctx: Context, sender: str, new_hook: str, threshold=0.5) -> bool:
    """Check if new hook is too similar to recent hooks."""
    key = f"hook_history_{sender}"
    history = ctx.storage.get(key) or []
    for old in history:
        if similarity(new_hook, old) >= threshold:
            return True
    return False


def remember_hook(ctx: Context, sender: str, hook: str):
    """Store hook in history for similarity checking."""
    key = f"hook_history_{sender}"
    history = ctx.storage.get(key) or []
    history = ([hook] + history)[:10]
    try:
        ctx.storage.set(key, history)
    except Exception:
        pass


# =============================================================================
# Metta Knowledge Graph integration
# =============================================================================
async def query_metta_knowledge(topic: str, ctx: Context, limit: int = 3) -> Optional[str]:
    """Query Metta Knowledge Graph for contextual information."""
    if not METTA_API_KEY:
        return None
    
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                METTA_API_URL,
                json={"query": topic, "limit": limit},
                headers={"Authorization": f"Bearer {METTA_API_KEY}"}
            )
            if resp.status_code == 200:
                data = resp.json()
                if "results" in data and data["results"]:
                    snippets = [r.get("text", "") for r in data["results"][:limit]]
                    return "\n".join(f"- {s}" for s in snippets if s)
    except Exception as e:
        ctx.logger.warning(f"Metta query failed: {e}")
    
    return None


# =============================================================================
# ASI1 LLM integration
# =============================================================================
async def call_asi1_llm(
    system_prompt: str,
    user_prompt: str,
    knowledge_context: Optional[str],
    ctx: Context
) -> str:
    """Call ASI1 LLM with context and return response."""
    if not ASI1_API_KEY:
        return "❌ Error: ASI1_API_KEY not configured"
    
    messages = [{"role": "system", "content": system_prompt}]
    
    if knowledge_context:
        messages.append({
            "role": "system",
            "content": f"Background knowledge:\n{knowledge_context}"
        })
    
    messages.append({"role": "user", "content": user_prompt})
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            resp = await client.post(
                ASI1_API_URL,
                json={
                    "model": ASI1_MODEL,
                    "messages": messages,
                    "temperature": 0.8,
                    "max_tokens": 1000
                },
                headers={"Authorization": f"Bearer {ASI1_API_KEY}"}
            )
            
            if resp.status_code == 200:
                data = resp.json()
                return data["choices"][0]["message"]["content"]
            else:
                ctx.logger.error(f"ASI1 API error: {resp.status_code} {resp.text}")
                return f"❌ LLM API error: {resp.status_code}"
    
    except Exception as e:
        ctx.logger.error(f"ASI1 call failed: {e}")
        return f"❌ LLM request failed: {str(e)}"


def _maybe_is_error_payload(text: str) -> Optional[str]:
    """Check if response is an error message."""
    if text.startswith("❌"):
        return text
    return None


# =============================================================================
# Intent classification
# =============================================================================
def classify_intent(text: str) -> str:
    """Classify user intent based on message content."""
    lower = text.lower()
    
    if any(kw in lower for kw in ["replicate", "same tone", "same style", "match", "mimic"]):
        return "replicate_tone"
    
    if any(kw in lower for kw in ["analyze", "what tone", "what style", "voice", "pacing"]):
        return "analyze_tone"
    
    return "generate_script"


# =============================================================================
# Message handlers
# =============================================================================
def create_text_message(text: str) -> ChatMessage:
    """Create a text chat message."""
    return ChatMessage(
        msg_id=str(uuid4()),
        timestamp=datetime.now(timezone.utc),
        text_content=TextContent(body=text)
    )


@chat_proto.on_message(ChatMessage)
async def handle_chat_message(ctx: Context, sender: str, msg: ChatMessage):
    """Handle incoming chat messages."""
    ctx.logger.info(f"Received message from {sender}")
    
    # Handle session start
    if msg.start_session_content:
        welcome = (
            "👋 Welcome to **YouTube Script Creator**!\n\n"
            "I can help you:\n"
            "1️⃣ **Generate** YouTube Shorts scripts (just describe your topic)\n"
            "2️⃣ **Analyze** tone from existing transcripts\n"
            "3️⃣ **Replicate** tone for new scripts\n\n"
            "What would you like to create today?"
        )
        await ctx.send(sender, create_text_message(welcome))
        return
    
    # Handle session end
    if msg.end_session_content:
        await ctx.send(
            sender,
            create_text_message("👋 Thanks for using YouTube Script Creator! See you next time!")
        )
        return
    
    # Handle text messages
    if msg.text_content:
        user_text = msg.text_content.body.strip()
        
        if not user_text:
            return
        
        intent = classify_intent(user_text)
        ctx.logger.info(f"Classified intent: {intent}")
        
        # Handle different intents
        if intent == "generate_script":
            # Generate script with dynamic hooks
            knowledge = await query_metta_knowledge(
                f"YouTube trends and facts about: {user_text}",
                ctx
            )
            
            hook_style = choose_hook_style(ctx, sender)
            enhanced_user = f"""
Topic/request:
{user_text}

Hook requirement:
- Use this hook style: {hook_style}
- The first line MUST embody that style.
- Write 2 alternative hooks (A and B) that both follow this style and feel distinctly different.
- Then continue the script with one of them (pick the stronger one) and complete a 30–90s script.

If you use knowledge context, weave 1 unique fact into the hook or its immediate follow-up.
"""
            out = await call_asi1_llm(SCRIPT_GENERATION_SYSTEM, enhanced_user, knowledge, ctx)
            err = _maybe_is_error_payload(out)
            if err:
                await ctx.send(sender, create_text_message(err))
                return
            
            script_txt = out.strip()
            
            # Check for similarity and regenerate if needed
            first_line = extract_first_hook_line(script_txt)
            if is_too_similar_to_history(ctx, sender, first_line):
                alt_style = choose_hook_style(ctx, sender)
                enhanced_alt = enhanced_user.replace(hook_style, alt_style)
                out2 = await call_asi1_llm(SCRIPT_GENERATION_SYSTEM, enhanced_alt, knowledge, ctx)
                err2 = _maybe_is_error_payload(out2)
                if not err2:
                    alt_txt = out2.strip()
                    alt_first = extract_first_hook_line(alt_txt)
                    if similarity(alt_first, first_line) < 0.6 and not is_too_similar_to_history(ctx, sender, alt_first):
                        script_txt = alt_txt
                        first_line = alt_first
            
            remember_hook(ctx, sender, first_line)
            await ctx.send(sender, create_text_message(f"✅ **YouTube Script Generated**\n\n{script_txt}"))
        
        elif intent == "analyze_tone":
            # Analyze tone of provided transcript
            transcript = user_text
            knowledge = await query_metta_knowledge(
                "video content tone analysis patterns and creator styles",
                ctx
            )
            out = await call_asi1_llm(TONE_ANALYSIS_SYSTEM, transcript, knowledge, ctx)
            err = _maybe_is_error_payload(out)
            if err:
                await ctx.send(sender, create_text_message(err))
                return
            
            # Store analysis for replication
            try:
                ctx.storage.set(f"last_tone_analysis_{sender}", out.strip())
            except Exception:
                pass
            
            await ctx.send(sender, create_text_message(f"🎯 **Tone Analysis**\n\n{out.strip()}"))
        
        elif intent == "replicate_tone":
            # Generate script matching previous tone analysis
            last = ctx.storage.get(f"last_tone_analysis_{sender}")
            if not last:
                await ctx.send(
                    sender,
                    create_text_message("⚠️ No previous tone analysis found. Please analyze a transcript first!")
                )
                return
            
            knowledge = await query_metta_knowledge(
                f"content ideas and trends for: {user_text}",
                ctx
            )
            hook_style = choose_hook_style(ctx, sender)
            enhanced = f"""Use the following tone description to write a new short-form script matching that style.

Tone description:
{last}

New topic:
{user_text}

Hook requirement:
- Use this hook style: {hook_style}
- The first line MUST embody that style.
- Write 2 alternative hooks (A and B) that both follow this style and feel distinctly different.
- Then continue the script with one of them (pick the stronger one) and complete a 30–90s script.

If you use knowledge context, weave 1 unique fact into the hook or its immediate follow-up.

Remember: plain text only, with timestamps and bracketed clip directions."""
            
            out = await call_asi1_llm(REPLICATE_TONE_SYSTEM, enhanced, knowledge, ctx)
            err = _maybe_is_error_payload(out)
            if err:
                await ctx.send(sender, create_text_message(err))
                return
            
            script_txt = out.strip()
            
            # Check for similarity and regenerate if needed
            first_line = extract_first_hook_line(script_txt)
            if is_too_similar_to_history(ctx, sender, first_line):
                alt_style = choose_hook_style(ctx, sender)
                enhanced_alt = enhanced.replace(hook_style, alt_style)
                out2 = await call_asi1_llm(REPLICATE_TONE_SYSTEM, enhanced_alt, knowledge, ctx)
                err2 = _maybe_is_error_payload(out2)
                if not err2:
                    alt_txt = out2.strip()
                    alt_first = extract_first_hook_line(alt_txt)
                    if similarity(alt_first, first_line) < 0.6 and not is_too_similar_to_history(ctx, sender, alt_first):
                        script_txt = alt_txt
                        first_line = alt_first
            
            remember_hook(ctx, sender, first_line)
            await ctx.send(sender, create_text_message(f"✅ **Script Created in Replicated Tone**\n\n{script_txt}"))


@chat_proto.on_message(ChatAcknowledgement)
async def handle_acknowledgement(ctx: Context, sender: str, msg: ChatAcknowledgement):
    """Handle message acknowledgements."""
    ctx.logger.info(f"Received ACK from {sender} for message {msg.acknowledged_msg_id}")


# Include protocol and run
agent.include(chat_proto, publish_manifest=True)

if __name__ == "__main__":
    agent.run()
