import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

API_KEY = os.getenv("GROQ_API_KEY")
if not API_KEY:
    raise ValueError("GROQ_API_KEY not found in .env file")

client = Groq(api_key=API_KEY)
MODEL = "llama-3.1-8b-instant"

TEMPERATURE_GENERATOR = 0.8
TEMPERATURE_CRITIC = 0.3
TEMPERATURE_REVISOR = 0.6

MAX_ITERATIONS = 3

DOMAIN_STARTUP  = "startup"
DOMAIN_RESEARCH = "research"
DOMAIN_SOFTWARE = "software"
ALL_DOMAINS = [DOMAIN_STARTUP, DOMAIN_RESEARCH, DOMAIN_SOFTWARE]

METHOD_BASELINE    = "single_llm"
METHOD_SEQUENTIAL  = "sequential"
METHOD_ADVERSARIAL = "adversarial"
METHOD_SELF_REFINE = "self_refine"
ALL_METHODS = [METHOD_BASELINE, METHOD_SEQUENTIAL, METHOD_ADVERSARIAL, METHOD_SELF_REFINE]

RESULTS_DIR = "results"