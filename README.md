🎙️ Day-4-of-Murf-Falcon-AI

🎓 Teach-the-Tutor: Active Recall Learning Coach

Welcome to Day 4 of the 10 Days of Voice Agents 2025 🚀!
Today’s mission: Transform your voice agent into an Active Recall Tutor that teaches concepts, quizzes the user, and then asks them to teach it back — evaluating how well they understood!

✅ Day 4 Objective

Build a real-time learning coach that:

✅ Supports three interactive learning modes
✅ Uses a course content JSON file to drive responses
✅ Explains concepts in Learn mode
✅ Asks concept questions in Quiz mode
✅ Listens and evaluates user explanations in Teach-Back mode
✅ Allows switching modes naturally through voice
✅ Uses Murf voices to differentiate roles

This agent doesn’t just lecture — it engages, challenges, and reflects.

🎭 Persona — Active Recall Tutor

Your agent should:

🗣️ Greet the user and ask what concept they want
🎚️ Ask which mode they prefer — learn, quiz, or teach-back
📘 Use content from JSON, not memorized responses
🧠 Adapt based on user choice
🔁 Allow switching modes anytime

Tone example:

“Would you like to learn, be quizzed, or teach the concept back to me?”

🎛️ The Three Learning Modes
✅ 1) Learn Mode

Agent should:

📖 Explain concepts using the summary field
🧩 Add small clarifications or examples
🎤 Speak clearly and concisely
🎙️ Uses Murf Falcon Voice – Matthew

✅ 2) Quiz Mode

Agent should:

❓ Ask questions from sample_question
🎯 Wait for the user’s answer
🔍 Ask follow-ups to assess depth
✅ Give supportive feedback
🎙️ Uses Murf Falcon Voice – Alicia

✅ 3) Teach-Back Mode

Agent should:

🎤 Ask user to explain the topic in their own words
👂 Listen attentively
📝 Evaluate clarity, correctness, completeness
💡 Suggest improvements
🎙️ Uses Murf Falcon Voice – Ken

📚 Course Content File

Stored at:

shared-data/day4_tutor_content.json

Example structure:
[
  {
    "id": "variables",
    "title": "Variables",
    "summary": "Variables store values so you can reuse them later...",
    "sample_question": "What is a variable and why is it useful?"
  },
  {
    "id": "loops",
    "title": "Loops",
    "summary": "Loops let you repeat an action multiple times...",
    "sample_question": "Explain the difference between a for loop and a while loop."
  }
]


✅ Human-readable
✅ Easily extendable
✅ Drives all learning behavior

🔁 Mode Switching

Users can change direction anytime:

“Let’s switch to quiz mode.”
“Teach-back for loops.”
“Can we go back to learning variables?”

Agent must:

✅ Detect new request
✅ Confirm mode switch
✅ Continue smoothly

📍 Where to Make Changes
✅ Backend

backend/src/agent.py

You will:

✅ Load tutor content JSON
✅ Pass content into Assistant class
✅ Add concept lookup helpers
✅ Add get_concept_summary and get_sample_question tools
✅ Update system prompt with mode flow instructions
✅ Route behavior based on user mode selection

✅ TTS Voice Assignment

You may optionally switch Murf voices dynamically per mode.

✅ Voice Pipeline Reminder

User 🎤 → Deepgram STT → Gemini → Murf TTS → Audio 🔊

✨ Silero VAD handles turn-taking

✅ Frontend

Optional — but may display:

✅ Current mode
✅ Current concept
✅ Transcript history

Not required for task completion.

🔧 Suggested Implementation Steps

✅ Step 1 — Add course JSON file
✅ Step 2 — Load content into backend
✅ Step 3 — Add lookup tools for summary & sample question
✅ Step 4 — Update system prompt with mode logic
✅ Step 5 — Track concept + mode through conversation
✅ Step 6 — Enable natural mode switching
✅ Step 7 — Test each mode independently
✅ Step 8 — Test switching mid-session

🧪 How to Test
✅ Test Learn Mode

User:
“Teach me about variables.”

Agent should explain using JSON summary.

✅ Test Quiz Mode

User:
“Quiz me on loops.”

Agent should ask sample question and follow-ups.

✅ Test Teach-Back Mode

User:
“Let me explain variables.”

Agent should listen, assess, and give feedback.

✅ Test Mode Switching

User:
“Okay now quiz me.”
“Let’s switch to teach-back.”

Agent must respond fluidly.

🚀 Day 4 of #10DaysofAIVoiceAgents — I Built an Active Recall Tutor!

🎓 My agent can now:

✅ Explain concepts clearly
✅ Quiz based on stored content
✅ Evaluate user explanations
✅ Switch modes naturally
✅ Use JSON to drive knowledge


#MurfAI #VoiceAI #LiveKit #Gemini #BuildInPublic
#AIAgents #ActiveRecall #EdTech #TTS #STT #GenAI
