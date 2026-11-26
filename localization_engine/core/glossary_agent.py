# localization_engine/core/glossary_agent.py
"""
Component 3: Technical Terminology Preservation Service
Identifies domain-specific technical terms, maintains approved trade glossaries,
detects terminology inconsistencies throughout the document, flags literal or
awkward mistranslations, and suggests authoritative CSTT/NIMI trade terms.
"""
import re
from typing import Dict, List, Tuple, Any, Optional

# Common generic machine translation errors in vocational technical content
GENERIC_MISTRANSLATIONS = {
    "earth electrode": {
        "hi": ["ग्राउंडिंग इलेक्ट्रोड", "ग्राउंड इलेक्ट्रोड", "पृथ्वी इलेक्ट्रोड", "जमीन इलेक्ट्रोड", "मिट्टी इलेक्ट्रोड"],
        "pa": ["ਮਿੱਟੀ ਦਾ ਇਲੈਕਟ੍ਰੋਡ", "ਜ਼ਮੀਨੀ ਇਲੈਕਟ੍ਰੋਡ", "ਗਰਾਊਂਡਿੰਗ ਇਲੈਕਟ੍ਰੋਡ"],
        "mr": ["पृथ्वी इलेक्ट्रोड", "जमीन इलेक्ट्रोड", "माती इलेक्ट्रोड", "ग्राउंडिंग इलेक्ट्रोड"],
        "bn": ["মাটি ইলেক্ট্রোড", "পৃথিবী ইলেক্ট্রোড", "গ্রাউন্ড ইলেক্ট্রোড"],
        "ta": ["தரை மின்முனை", "மண் மின்முனை", "கிரவுண்டிங் மின்முனை"],
        "te": ["భూమి ఎలక్ట్రోడ్", "గ్రౌండింగ్ ఎలక్ట్రోడ్", "మట్టి ఎలక్ట్రోడ్"]
    },
    "earth pit": {
        "hi": ["पृथ्वी गड्ढा", "जमीन का गड्ढा", "ग्राउंडिंग पिट"],
        "pa": ["ਮਿੱਟੀ ਦਾ ਟੋਆ", "ਧਰਤੀ ਦਾ ਟੋਆ"],
        "mr": ["जमीन खड्डा", "मातीचा खड्डा"],
        "bn": ["মাটির গর্ত", "পৃথিবীর গর্ত"],
        "ta": ["தரை குழி", "மண் குழி"],
        "te": ["మట్టి గుంత", "నేల గుంత"]
    },
    "earthing": {
        "hi": ["मिट्टी करना", "जमीन करना"],
        "pa": ["ਮਿੱਟੀ ਕਰਨਾ", "ਜ਼ਮੀਨ ਕਰਨਾ"],
        "mr": ["जमीन करणे", "माती जोडणे"],
        "bn": ["মাটি করা"],
        "ta": ["தரை இணைப்பு"],
        "te": ["భూసంధానం"]
    },
    "earth continuity conductor": {
        "hi": ["पृथ्वी निरंतरता चालक", "ग्राउंड निरंतरता कंडक्टर", "पृथ्वी सातत्य चालक"],
        "pa": ["ਧਰਤੀ ਨਿਰੰਤਰਤਾ ਕੰਡਕਟਰ", "ਮਿੱਟੀ ਨਿਰੰਤਰਤਾ ਤਾਰ"],
        "mr": ["पृथ्वी सातत्य वाहक", "जमीन सलगता वाहक"],
        "bn": ["পৃথিবী ধারাবাহিকতা পরিবাহী", "মাটি ধারাবাহিকতা তার"],
        "ta": ["தரை தொடர்ச்சி கடத்தி", "பூமி தொடர்ச்சி கம்பி"],
        "te": ["భూమి నిరంతర కండక్టర్"]
    },
    "trip curve": {
        "hi": ["यात्रा वक्र", "सफर वक्र", "ट्रिप वक्र"],
        "pa": ["ਯਾਤਰਾ ਕਰਵ", "ਸਫ਼ਰ ਕਰਵ"],
        "mr": ["प्रवास वक्र", "सफर वक्र"],
        "bn": ["ভ্রমণ বক্ররেখা", "ভ্রমণ কার্ভ"],
        "ta": ["பயண வளைவு", "சுற்றுலா வளைவு"],
        "te": ["ప్రయాణ వక్రం", "టూర్ కర్వ్"]
    },
    "prospective fault current": {
        "hi": ["संभावित गलती वर्तमान", "गलती धारा", "दोष वर्तमान", "भावी गलती धारा"],
        "pa": ["ਸੰਭਾਵੀ ਗਲਤੀ ਕਰੰਟ", "ਨੁਕਸ ਵਰਤਮਾਨ"],
        "mr": ["संभाव्य चूक प्रवाह", "चूक वर्तमान"],
        "bn": ["সম্ভাব্য ভুল प्रवाह", "ভুল কারেন্ট"],
        "ta": ["சாத்தியமான தவறு மின்னோட்டம்", "பிழை மின்னோட்டம்"],
        "te": ["సంభావ్య తప్పు కరెంట్", "లోపం కరెంట్"]
    },
    "live wire": {
        "hi": ["जीवित तार", "जिंदा तार", "सक्रिय तार"],
        "pa": ["ਜ਼ਿੰਦਾ ਤਾਰ", "ਜੀਵਤ ਤਾਰ"],
        "mr": ["जिवंत वायर", "जिवंत तार"],
        "bn": ["জীবন্ত তার", "সজীব তার"],
        "ta": ["உயிர் கம்பி", "உயிருள்ள கம்பி"],
        "te": ["ప్రత్యక్ష వైర్", "సజీవ తీగ"]
    },
    "neutral wire": {
        "hi": ["तटस्थ तार", "उदासीन तार"],
        "pa": ["ਨਿਰਪੱਖ ਤਾਰ"],
        "mr": ["तटस्थ वायर", "उदासीन तार"],
        "bn": ["নিরপেক্ষ তার"],
        "ta": ["நடுநிலை கம்பி"],
        "te": ["తటస్థ తీగ"]
    },
    "miniature circuit breaker": {
        "hi": ["लघु सर्किट ब्रेकर", "लघु परिपथ वियोजक", "सूक्ष्म परिपथ ब्रेकर"],
        "pa": ["ਛੋਟਾ ਸਰਕਟ ਬ੍ਰੇਕਰ"],
        "mr": ["लहान सर्किट ब्रेकर"],
        "bn": ["ছোট সার্কিট ব্রেকার"],
        "ta": ["நுண்ணிய மின்சுற்று உடைப்பான்"],
        "te": ["చిన్న సర్క్యూట్ బ్రేకర్"]
    },
    "insulation resistance": {
        "hi": ["अलगाव प्रतिरोध", "रोधन प्रतिरोध"],
        "pa": ["ਵੱਖ ਕਰਨ ਦਾ ਵਿਰੋਧ"],
        "mr": ["इन्सुलेशन रोध", "अलिप्तता रोध"],
        "bn": ["অন্তরণ প্রতিরোধ", "বিচ্ছিন্নতা প্রতিরোধ"],
        "ta": ["காப்பு எதிர்ப்பு", "மின்னழுத்த எதிர்ப்பு"],
        "te": ["ఇన్సులేషన్ నిరోధం", "వేరుచేసే నిరోధం"]
    },
    "pipe tap": {
        "hi": ["पाइप का नल", "पानी का नल", "पाइप टोंटी"],
        "pa": ["ਪਾਈਪ ਦੀ ਟੂਟੀ", "ਪਾਣੀ ਦੀ ਟੂਟੀ"],
        "mr": ["पाण्याचा नळ", "नळ"],
        "bn": ["পাইপের কল", "জলের কল"],
        "ta": ["குழாய் குழாய்", "தண்ணீர் குழாய்"],
        "te": ["పైపు పంపు", "నీటి పంపు"]
    },
    "internal threads": {
        "hi": ["आंतरिक धागे", "भीतरी धागे"],
        "pa": ["ਅੰਦਰੂਨੀ ਧਾਗੇ"],
        "mr": ["आतील धागे"],
        "bn": ["অভ্যন্তরীণ সুতো", "ভেতরের সুতো"],
        "ta": ["உள் நூல்கள்", "உள் நூலிழை"],
        "te": ["అంతర్గత దారాలు"]
    }
}

class TerminologyConsistencyAgent:
    """
    Specialized Agent responsible for identifying technical and trade-specific terms
    and maintaining consistent, standardized translations across entire course modules.
    """
    def __init__(self, db):
        self.db = db

    def extract_source_terms(self, text: str) -> List[str]:
        """Extract all domain technical terms present in the source text"""
        detected = []
        for term in self.db.term_keys:
            pattern = rf'\b{re.escape(term)}\b'
            if re.search(pattern, text, re.IGNORECASE):
                detected.append(term)
        return detected

    def audit_and_standardize(self, 
                              source_text: str, 
                              translated_text: str, 
                              target_lang: str, 
                              course_id: str = "electrician", 
                              chapter_num: int = 1) -> Tuple[str, List[Dict[str, Any]]]:
        """
        Audits translated text against verified domain glossaries and course memory.
        Enforces consistent trade nomenclature, flags inconsistencies, and records findings.
        """
        matched_annotations = []
        modified_text = translated_text
        target_lang = target_lang.lower().strip()
        
        # Scan source text against all known glossary keys
        for term in self.db.term_keys:
            pattern = rf'\b{re.escape(term)}\b'
            if re.search(pattern, source_text, re.IGNORECASE):
                lookup_res = self.db.lookup_term(term, target_lang, course_id=course_id)
                if lookup_res:
                    standard_term, confidence = lookup_res
                    
                    # Record into course session memory so future chapters inherit this exact term
                    self.db.record_course_translation(course_id, term, target_lang, standard_term, chapter_num)
                    
                    fixed = False
                    status = "Verified Standard"
                    
                    # 1. Check known literal mistranslations
                    mistrans_list = GENERIC_MISTRANSLATIONS.get(term, {}).get(target_lang, [])
                    for bad_variant in mistrans_list:
                        if bad_variant in modified_text and standard_term not in modified_text:
                            modified_text = modified_text.replace(bad_variant, standard_term)
                            fixed = True
                            status = "Corrected Mistranslation"
                            break
                            
                    # 2. Check if English term was left untranslated
                    if term.lower() in modified_text.lower() and standard_term.lower() not in modified_text.lower():
                        # Replace untranslated English term with official target term
                        modified_text = re.sub(rf'\b{re.escape(term)}\b', standard_term, modified_text, flags=re.IGNORECASE)
                        fixed = True
                        status = "Substituted Untranslated Jargon"
                        
                    # 3. Check language-specific heuristics
                    if target_lang == "hi":
                        if "earth" in term and ("मिट्टी" in modified_text or "जमीन" in modified_text):
                            modified_text = re.sub(r'मिट्टी(?:\s+का\s+तार|\s+लीड|\s+इलेक्ट्रोड|\s+गड्ढा)?', standard_term, modified_text)
                            fixed = True
                            status = "Corrected Literal 'Mud' Mistranslation"
                        elif "tap" in term and ("नल" in modified_text or "टोंटी" in modified_text):
                            modified_text = re.sub(r'नल(?:\s+सेट)?', standard_term, modified_text)
                            fixed = True
                            status = "Disambiguated Threading Tap vs Water Faucet"
                        elif "trip curve" in term and "यात्रा" in modified_text:
                            modified_text = re.sub(r'यात्रा(?:\s+वक्र)?', standard_term, modified_text)
                            fixed = True
                            status = "Corrected 'Trip/Journey' Mistranslation"
                    elif target_lang == "pa":
                        if "earth" in term and ("ਮਿੱਟੀ" in modified_text or "ਜ਼ਮੀਨ" in modified_text):
                            modified_text = re.sub(r'ਮਿੱਟੀ(?:\s+ਦੀ\s+ਤਾਰ|\s+ਲੀਡ|\s+ਦਾ\s+ਇਲੈਕਟ੍ਰੋਡ|\s+ਦਾ\s+ਟੋਆ)?', standard_term, modified_text)
                            fixed = True
                            status = "Corrected Literal 'Mud' Mistranslation"
                        elif "tap" in term and ("ਟੂਟੀ" in modified_text or "ਨਲਕਾ" in modified_text):
                            modified_text = re.sub(r'ਟੂਟੀ(?:\s+ਸੈੱਟ)?', standard_term, modified_text)
                            fixed = True
                            status = "Disambiguated Threading Tap vs Water Faucet"
                        elif "trip curve" in term and "ਯਾਤਰਾ" in modified_text:
                            modified_text = re.sub(r'ਯਾਤਰਾ(?:\s+ਕਰਵ)?', standard_term, modified_text)
                            fixed = True
                            status = "Corrected 'Trip/Journey' Mistranslation"

                    matched_annotations.append({
                        "source_term": term,
                        "standard_term": standard_term,
                        "confidence": confidence,
                        "was_corrected": fixed,
                        "status": status
                    })
                    
        return modified_text, matched_annotations
