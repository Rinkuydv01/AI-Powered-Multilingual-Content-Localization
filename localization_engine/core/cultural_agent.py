# cultural_agent.py
import re
import uuid
from typing import List, Dict, Any, Tuple
from localization_engine.database.seed_glossaries import CULTURAL_ANALOGIES

class CulturalAdaptationReviewerAgent:
    """
    Specialized Agent that reviews translated instructional text for cultural relevance,
    regional understanding, and pedagogical suitability for Indian vocational trainees.
    Substitutes alien foreign metaphors with locally understandable trade analogies
    while strictly preserving mathematical formulas, numbers, and technical safety codes.
    Generates structured, reviewable suggestions for human evaluation.
    """
    def __init__(self, analogies: List[Dict] = None):
        self.analogies = analogies if analogies is not None else CULTURAL_ANALOGIES

    def audit_section(self, 
                      source_text: str, 
                      translated_text: str, 
                      target_lang: str = "hi", 
                      section_idx: int = 0) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Audits text for foreign analogies, generates structured review suggestions,
        and optionally provides an auto-adapted text preview.
        """
        suggestions = []
        adapted_text = translated_text

        for item in self.analogies:
            triggers = item.get("foreign_trigger", [])
            repl_dict = item.get("local_replacement", {})
            explanation = item.get("explanation", "")

            # Target language specific replacement
            replacement = ""
            if isinstance(repl_dict, dict):
                replacement = repl_dict.get(target_lang) or repl_dict.get("default") or list(repl_dict.values())[0]
            elif isinstance(repl_dict, str):
                replacement = repl_dict

            for trig in triggers:
                # Check if trigger phrase is present in source text
                pattern = rf'\b{re.escape(trig)}\b'
                match = re.search(pattern, source_text, re.IGNORECASE)
                if match:
                    detected_phrase = match.group(0)
                    suggestion_id = f"sug_{uuid.uuid4().hex[:8]}"

                    # Check what the translated text currently contains (literal transliteration / translation)
                    indic_patterns = {
                        "snow-melting roof cable": r'(?:बर्फ\s+पिघलाने|स्नो\s*मेल्टिंग|ਛੱਤ\s*ਦੀ\s*ਬਰਫ਼\s*ਪਿਘਲਾਉਣ)',
                        "snow melting": r'(?:बर्फ\s+पिघल|ਬਰਫ਼\s+ਪਿਘਲਾ)',
                        "home heating oil furnace": r'(?:तेल\s+भट्टी|फर्नेस|ਹੀਟਿੰਗ\s*ਫਰਨੇਸ|ਤੇਲ\s*ਦੀ\s*ਭੱਠੀ)',
                        "residential oil furnace": r'(?:तेल\s+भट्टी|ਫਰਨੇਸ)',
                        "110V toaster": r'(?:110V\s+टोस्टर|110\s*ਵੋਲਟ\s*ਟੋਸਟਰ|टोस्टर)',
                        "four-slice toaster": r'(?:चार\s+स्लाइस\s+टोस्टर|ਟੋਸਟਰ)'
                    }
                    
                    target_detect_pattern = indic_patterns.get(trig.lower(), None)
                    current_indic_snippet = ""
                    if target_detect_pattern:
                        m_indic = re.search(target_detect_pattern, adapted_text, re.IGNORECASE)
                        if m_indic:
                            current_indic_snippet = m_indic.group(0)

                    suggestion = {
                        "id": suggestion_id,
                        "section_index": section_idx,
                        "foreign_concept": trig,
                        "detected_source_phrase": detected_phrase,
                        "current_translated_snippet": current_indic_snippet or detected_phrase,
                        "suggested_replacement": replacement,
                        "pedagogical_rationale": explanation,
                        "target_lang": target_lang,
                        "status": "pending"  # pending, accepted, rejected
                    }
                    suggestions.append(suggestion)

                    # Auto-substitute in adapted_text if appropriate
                    if target_detect_pattern and current_indic_snippet:
                        adapted_text = re.sub(target_detect_pattern, replacement, adapted_text, count=1)
                    break

        return adapted_text, suggestions

    def apply_suggestion(self, 
                         translated_text: str, 
                         current_snippet: str, 
                         suggested_replacement: str) -> str:
        """Applies a confirmed suggestion to the translated text"""
        if current_snippet and current_snippet in translated_text:
            return translated_text.replace(current_snippet, suggested_replacement, 1)
        return translated_text
