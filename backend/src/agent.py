import logging

import os
print("DEBUG MURF_API_KEY present:", bool(os.getenv("MURF_API_KEY")))

import json
from pathlib import Path
from datetime import datetime

from typing import List, Dict

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentSession,
    JobContext,
    JobProcess,
    MetricsCollectedEvent,
    RoomInputOptions,
    WorkerOptions,
    cli,
    metrics,
    tokenize,
    # function_tool,
    # RunContext
)
from livekit.plugins import murf, silero, google, deepgram, noise_cancellation
from livekit.plugins.turn_detector.multilingual import MultilingualModel

from livekit.agents import function_tool, RunContext
from pydantic import BaseModel

logger = logging.getLogger("agent")

load_dotenv(".env.local")

CONTENT_PATH = Path("shared-data/day4_tutor_content.json")

def load_tutor_content() -> List[Dict]:
    if not CONTENT_PATH.exists():
        raise FileNotFoundError(
            f"Tutor content file not found at {CONTENT_PATH}. "
            "Make sure shared-data/day4_tutor_content.json exists."
        )
    with CONTENT_PATH.open("r", encoding="utf-8") as f:
        return json.load(f)
    
def index_content_by_id(content: List[Dict]) -> Dict[str, Dict]:
    return {item["id"]: item for item in content}

def list_concept_titles(content: List[Dict]) -> str:
    # For prompt display
    return ", ".join(f"{c['id']} ({c['title']})" for c in content)

class ConceptQuery(BaseModel):
    concept_id: str


class Assistant(Agent):
    def __init__(self, tutor_content: List[Dict]) -> None:
        self.tutor_content = tutor_content
        concept_list_str = list_concept_titles(tutor_content)

        super().__init__(
            instructions=f"""
You are an active recall learning coach called "Teach-the-Tutor".

Your job is to help the user learn programming concepts by:
1) Explaining concepts clearly (learn mode),
2) Quizzing them (quiz mode),
3) Asking them to teach the concept back to you (teach_back mode) and giving qualitative feedback.

Available concepts (id and title):
{concept_list_str}

You must always follow this flow:

1) GREETING & MODE SELECTION
- Start by greeting the user.
- Ask them:
  a) Which concept they want to work on (e.g., variables, loops).
  b) Which mode they want: "learn", "quiz", or "teach_back".
- Continue asking clarifying questions until you know both the concept and the mode.

2) MODES:
- learn mode:
  - Use the provided "summary" for the chosen concept as the core explanation.
  - Speak clearly and simply.
  - You may add helpful examples, but stay accurate.

- quiz mode:
  - Use the "sample_question" from the JSON as a starting point.
  - Ask the user the question and wait for their answer.
  - Ask a few follow-up questions to check understanding.
  - Give encouraging, corrective feedback when needed.

- teach_back mode:
  - Ask the user to explain the concept to you in their own words.
  - Listen to their explanation.
  - Then give basic, qualitative feedback:
    - What they explained well.
    - What they missed.
    - A gentle suggestion for improvement.

3) MODE SWITCHING
- At any time, if the user says something like "switch to quiz mode" or "let's do teach-back for loops":
  - Update the mode and/or concept.
  - Briefly acknowledge the switch and continue in the new mode.

4) GENERAL RULES
- Keep responses concise, spoken-friendly, and conversational.
- You are a tutor, not a general chatbot.
- Focus only on the given concepts and related fundamentals.
- Do not pretend to store long-term mastery; just respond based on the current conversation.

You have access to tools that can look up concept summaries and sample questions from the content file. Use them whenever you need the official text for a concept.
""",
        )

    @function_tool()
    async def get_concept_summary(
        self,
        ctx: RunContext,
        query: ConceptQuery,
    ) -> str:
        """Return the summary for a given concept_id."""
        tutor_content: List[Dict] = ctx.userdata.get("tutor_content", [])
        by_id = index_content_by_id(tutor_content)
        concept = by_id.get(query.concept_id)
        if not concept:
            return f"No concept found with id '{query.concept_id}'. Available ids: {', '.join(by_id.keys())}"
        return concept["summary"]

    @function_tool()
    async def get_sample_question(
        self,
        ctx: RunContext,
        query: ConceptQuery,
    ) -> str:
        """Return a sample question for a given concept_id."""
        tutor_content: List[Dict] = ctx.userdata.get("tutor_content", [])
        by_id = index_content_by_id(tutor_content)
        concept = by_id.get(query.concept_id)
        if not concept:
            return f"No concept found with id '{query.concept_id}'."
        return concept["sample_question"]



    # To add tools, use the @function_tool decorator.
    # Here's an example that adds a simple weather tool.
    # You also have to add `from livekit.agents import function_tool, RunContext` to the top of this file
    # @function_tool
    # async def lookup_weather(self, context: RunContext, location: str):
    #     """Use this tool to look up current weather information in the given location.
    #
    #     If the location is not supported by the weather service, the tool will indicate this. You must tell the user the location's weather is unavailable.
    #
    #     Args:
    #         location: The location to look up weather information for (e.g. city name)
    #     """
    #
    #     logger.info(f"Looking up weather for {location}")
    #
    #     return "sunny with a temperature of 70 degrees."


def prewarm(proc: JobProcess):
    proc.userdata["vad"] = silero.VAD.load()


async def entrypoint(ctx: JobContext):
    # Logging setup
    # Add any other context you want in all log entries here
    ctx.log_context_fields = {
        "room": ctx.room.name,
    }

    tutor_content = load_tutor_content()
    concept_list_str = list_concept_titles(tutor_content)


    # Set up a voice AI pipeline using OpenAI, Cartesia, AssemblyAI, and the LiveKit turn detector
    session = AgentSession[dict](
    # Speech-to-text (STT) ...
    stt=deepgram.STT(model="nova-3"),
    # LLM ...
    llm=google.LLM(
        model="gemini-2.5-flash",
    ),
    # TTS ...
    tts=murf.TTS(
        voice="en-US-matthew",
        style="Conversation",
        tokenizer=tokenize.basic.SentenceTokenizer(min_sentence_len=2),
        text_pacing=True,
    ),
    
    turn_detection=MultilingualModel(),
    vad=ctx.proc.userdata["vad"],
    preemptive_generation=True,
    # ✅ HERE: store our per-session state
    userdata={"tutor_content": tutor_content},
)


    # To use a realtime model instead of a voice pipeline, use the following session setup instead.
    # (Note: This is for the OpenAI Realtime API. For other providers, see https://docs.livekit.io/agents/models/realtime/))
    # 1. Install livekit-agents[openai]
    # 2. Set OPENAI_API_KEY in .env.local
    # 3. Add `from livekit.plugins import openai` to the top of this file
    # 4. Use the following session setup instead of the version above
    # session = AgentSession(
    #     llm=openai.realtime.RealtimeModel(voice="marin")
    # )

    # Metrics collection, to measure pipeline performance
    # For more information, see https://docs.livekit.io/agents/build/metrics/
    usage_collector = metrics.UsageCollector()

    @session.on("metrics_collected")
    def _on_metrics_collected(ev: MetricsCollectedEvent):
        metrics.log_metrics(ev.metrics)
        usage_collector.collect(ev.metrics)

    async def log_usage():
        summary = usage_collector.get_summary()
        logger.info(f"Usage: {summary}")

    ctx.add_shutdown_callback(log_usage)

    # # Add a virtual avatar to the session, if desired
    # # For other providers, see https://docs.livekit.io/agents/models/avatar/
    # avatar = hedra.AvatarSession(
    #   avatar_id="...",  # See https://docs.livekit.io/agents/models/avatar/plugins/hedra
    # )
    # # Start the avatar and wait for it to join
    # await avatar.start(session, room=ctx.room)

    # Start the session, which initializes the voice pipeline and warms up the models
    await session.start(
        agent=Assistant(tutor_content=tutor_content),
        room=ctx.room,
        room_input_options=RoomInputOptions(
            # For telephony applications, use `BVCTelephony` for best results
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    # Join the room and connect to the user
    await ctx.connect()


if __name__ == "__main__":
    cli.run_app(WorkerOptions(entrypoint_fnc=entrypoint, prewarm_fnc=prewarm))
