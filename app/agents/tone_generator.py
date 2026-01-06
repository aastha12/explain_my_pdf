# app/agents/tone_generator.py
from google.adk.agents import Agent
from app.prompts.loader import load_prompt
from app.config import LLMConfig

def create_tone_generator_agent(tone: str):
    model = LLMConfig.MODEL_NAME
    tone_prompt = load_prompt(tone)
    
    agent = Agent(
        name=f"ToneGenerator_{tone}",
        model=model,
        instruction=tone_prompt,
        output_key="summary"
    )
    
    return agent