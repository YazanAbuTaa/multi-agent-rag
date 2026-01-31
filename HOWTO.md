1. The "Base Document" Strategy
Don't start with a blank file. Start with a plan.md or todo.md in the root of your project. This is your "Vibe Compass."

The Initial Prompt for your AI (Cursor/Windsurf/Claude):

"I want to build [PoC Name]. Before we write code, let's create a JOURNAL.md. In it, create a section for 'Architecture Decisions' where we log why we chose specific tools (e.g., FastAPI over Express) and 'Technical Debt' for things we are skipping for speed."

2. The "Vibe-to-Spec" Workflow
The best way to document "on the fly" is to use your AI as a technical scribe.

Step 1: The Brain Dump. Tell the AI: "I want to use Redis Pub/Sub for the camera stream metadata. Explain to me the trade-offs vs. MQTT and put that into ADR-001.md." (This forces you to learn the depth while it documents).

Step 2: The Implementation. Code the feature.

Step 3: The "Closing" Prompt. Before you stop for the day, tell the AI: "Look at the code we wrote today. Update JOURNAL.md with a 'How it Works' section and list 3 things a Senior Engineer would refactor here if this were going to production."


2. Architectural drawings
Maintain all your drawings in the architecture.drawio file
