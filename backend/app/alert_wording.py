"""Words of a "স্মার্ট সতর্কতা" (smart alert) for a teacher.

The alert itself is decided by the engine (app/help_alerts.py): numbers from real answers, never a guess.
This module only turns those facts into a short Bangla sentence, with fixed templates.

AI wording layer (OFF by default, and not connected):
    ALERT_AI_WORDING=1 in backend/.env would let a language model rephrase the template text later.
    No provider is wired for alerts today, so even with the switch on the template text is used and
    `wording` stays 'template'. Gemini is kept for the student chatbot only (decision of 17 Dec 2026).
    If a provider is ever added, it may only receive `ai_payload(facts)`: topic, subject and numbers,
    never the student's name, phone, roll or any id. The name is put in locally, after the wording.
"""
import os

SUBJECT_BN = {'math': 'গণিত', 'higher_math': 'উচ্চতর গণিত', 'physics': 'পদার্থবিজ্ঞান', 'chemistry': 'রসায়ন',
              'biology': 'জীববিজ্ঞান'}
LEVEL_BN = {'urgent': 'জরুরি', 'high': 'বেশি দরকার', 'watch': 'নজরে রাখুন'}
NAME = '{student}'          # placeholder the wording works with; the real name is filled in on this server only
DIGITS = str.maketrans('0123456789', '০১২৩৪৫৬৭৮৯')


def bn(x) -> str:
    return str(x).translate(DIGITS)


def ai_switched_on() -> bool:
    return os.getenv('ALERT_AI_WORDING', '0').strip().lower() in ('1', 'true', 'on', 'yes')


def ai_payload(facts: dict) -> dict:
    """The only data an AI wording layer could ever be given: no name, no phone, no roll, no ids."""
    keep = ('subject', 'topic', 'chapter', 'mastery', 'level', 'reasons')
    return {k: facts[k] for k in keep if k in facts}


def _ai_rewrite(payload: dict) -> str | None:
    """Placeholder for a later AI wording layer. Not connected: always None, so the template is used."""
    return None


def compose(facts: dict, name: str) -> tuple[str, str, str]:
    """(title, body, wording) for one alert. `facts` come from help_alerts.evaluate (no name inside)."""
    topic = facts['topic'] or SUBJECT_BN.get(facts['subject'], facts['subject'])
    subject = SUBJECT_BN.get(facts['subject'], facts['subject'])
    title = f'{NAME}-এর {topic} টপিকে সাহায্য দরকার'
    body = ' · '.join(r['text'] for r in facts['reasons'][:4])
    body = f'{subject}: {body}' if body else subject
    wording = 'template'
    if ai_switched_on():
        better = _ai_rewrite(ai_payload(facts))
        if better:
            body, wording = better, 'ai'
    return title.replace(NAME, name)[:200], body[:600], wording
