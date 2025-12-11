import os
import requests

HF_API_KEY = os.getenv("HF_API_KEY", "default_if_missing")
headers = {"Authorization": f"Bearer {HF_API_KEY}"}

BASE_URL = "https://router.huggingface.co"



def summarize(text):

    url = f"{BASE_URL}/model/facebook/bart-large-cnn"
    payload = {"inputs": text}

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=20)

        if response.status_code == 200:
            result = response.json()
            if isinstance(result, list) and "summary_text" in result[0]:
                return "Résumé (IA) : " + result[0]["summary_text"]

            return fallback_summary(text)

        print("HF Summary error:", response.status_code, response.text)
        return fallback_summary(text)

    except Exception as e:
        print("Summary exception:", e)
        return fallback_summary(text)


def fallback_summary(text):
    words = text.split()
    short = " ".join(words[:30])
    return "Résumé (fallback local) : " + short




def task_urgency(text):

    url = f"{BASE_URL}/model/facebook/bart-large-mnli"
    
    payload = {
        "inputs": text,
        "parameters": {
            "candidate_labels": ["high urgency", "medium urgency", "low urgency"],
            "multi_label": False
        }
    }

    try:
        response = requests.post(url, headers=headers, json=payload, timeout=15)

        if response.status_code == 200:
            result = response.json()
            label = result["labels"][0]
            score = round(result["scores"][0], 2)
            return f"Urgency (IA) : {label} (score={score})"

        print("HF urgency error:", response.status_code, response.text)
        return fallback_urgency(text)

    except Exception as e:
        print("Urgency exception:", e)
        return fallback_urgency(text)


def fallback_urgency(text):
    text_lower = text.lower()

    if any(w in text_lower for w in ["urgent", "immédiat", "critique", "asap"]):
        return "Urgency (fallback) : high urgency"

    if any(w in text_lower for w in ["aujourd'hui", "demain", "bientôt"]):
        return "Urgency (fallback) : medium urgency"

    return "Urgency (fallback) : low urgency"
