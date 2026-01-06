import yaml
import os


def load_prompt(prompt_name: str, file: str = None) -> str:
    """
    Load prompt from YAML file
    
    Args:
        prompt_name: Name of the prompt (e.g., 'tldr_tone', 'document_analyzer')
    
    Returns:
        Prompt string
    """
    prompts_dir = os.path.dirname(__file__)

    # If file is specified, use that, otherwise use prompt_name as filename
    yaml_file = file if file else prompt_name
    prompt_file = os.path.join(prompts_dir, f"{yaml_file}.yaml")
    
    if not os.path.exists(prompt_file):
        raise FileNotFoundError(f"Prompt file not found: {prompt_file}")
    
    with open(prompt_file, 'r') as f:
        prompts = yaml.safe_load(f)
    
    return prompts[prompt_name]