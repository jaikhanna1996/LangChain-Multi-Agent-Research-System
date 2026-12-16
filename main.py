import sys

from src.pipeline.pipeline import run_research_pipeline

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(errors="backslashreplace")

topic = "gta 6 game and its popularity among the people"

state = run_research_pipeline(topic)

print("\n=== Research Report ===\n")
print(state["report"])

print("\n=== Critic Feedback ===\n")
print(state["critic_feedback"])