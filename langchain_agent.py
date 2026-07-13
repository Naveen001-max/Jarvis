# langchain_agent.py — compatible with latest langchain_ollama
import json
import re
import socket
from langchain_ollama import OllamaLLM
from langdetect import detect

# simple conversation memory
history_messages = []

def detect_lang_simple(text: str) -> str:
    try:
        return detect(text)
    except:
        return "en"

# -------------------------
# LOAD MODELS (NO OPTIONS)
# -------------------------
def load_llm(model_name="llama3.2"):
    try:
        print("[LLM] Loading model:", model_name)
        return OllamaLLM(model=model_name)   # ← NO OPTIONS ALLOWED
    except Exception as e:
        print("[LLM] Failed:", e)
        return None

reason_model = load_llm("mistral")
chat_model   = load_llm("llama3.2")      # backup chat brain

# -------------------------
# JSON extraction
# -------------------------
def extract_first_json(text: str):
    if not text:
        return None
    start = text.find("{")
    if start == -1:
        return None

    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                return text[start:i+1]
    return None

def clean_text_answer(text: str):
    t = re.sub(r'^\s*Answer:\s*', '', text, flags=re.IGNORECASE)
    t = re.sub(r'\{.*\}$', '', t, flags=re.DOTALL).strip()
    return t

SEARCH_WORDS = [
        "search",
        "google",
        "look up",
        "find on internet",
        "search online",
        "open website",
        "खोजो",
        "गूगल",
        "इंटरनेट पर",
        "वेब पर"
]    
def has_internet():
    try:
        socket.create_connection(("8.8.8.8", 53), timeout=2)
        return True
    except:
        return False
# -------------------------
# MAIN AGENT
# -------------------------
def run_agent(user_text: str, active_app: str = "", lang_hint: str = ""):
    global history_messages
    
    
    if not lang_hint:
        lang_hint = detect_lang_simple(user_text)
    
    internet = has_internet()
    text_lower = user_text.lower()
    
    if any(word in text_lower for word in SEARCH_WORDS):

        if internet:
            return "", {
                "action": "search_web",
                "query": user_text
            }

        else:
            return (
                "",
                {
                    "action": "answer",
                    "text": "I don't have an internet connection right now."
                }
            )
    
    # decision prompt
    reason_prompt = """
    You are Jarvis, an offline AI assistant.
    You must return ONLY valid JSON.

    Rules:

    1. If the user asks for information, explanations, facts, definitions, coding help, general knowledge, mathematics, or conversation,
    return:

    {
    "action":"answer",
    "text":"your answer"
    }

    2. You never use search_web.
    Always answer the user unless asked to open an app.

    3. Use open_app only if the user clearly wants to open an application.

    Examples:

    User: What is machine learning?
    {
    "action":"answer",
    "text":"Machine learning is a branch of AI..."
    }

    User: Tell me about India.
    {
    "action":"answer",
    "text":"India is a country in South Asia..."
    }

    User: Search machine learning on Google.
    {
    "action":"search_web",
    "query":"machine learning"
    }
    
    To open applications return:

    {
    "action":"open_app",
    "target":"notepad"
    }

    Never use "app".
    Always use "target".

    User:
    """ + user_text

    try:
        print("[DEBUG] Sending to Mistral...")
        decision_raw = reason_model.invoke(reason_prompt)
        print("[DEBUG] Mistral replied:")
        print(decision_raw)
    except Exception as e:
        print("[Agent Decision Error]:", e)
        decision_raw = ""

    j = extract_first_json(decision_raw)

    if j:
        try:
            action_data = json.loads(j)
            reply_text = action_data.get("text", "")
            return reply_text, action_data
        except:
            pass

    # fallback → natural chat
    chat_prompt = f"""
You are Jarvis. Reply naturally in {lang_hint}.

History:
{history_messages}

User: {user_text}
"""

    try:
        print("[DEBUG] Sending to Llama...")
        reply = chat_model.invoke(chat_prompt)
        print("[DEBUG] Llama replied:")
        print(reply)
        reply = clean_text_answer(reply)
    except:
        reply = "Sorry, I had an error."

    history_messages.append(f"User: {user_text}")
    history_messages.append(f"Jarvis: {reply}")
    history_messages = history_messages[-10:]

    return reply, { "action": "answer", "text": reply }
