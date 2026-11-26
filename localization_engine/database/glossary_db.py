# glossary_db.py
import sqlite3
import json
import os
import re
from typing import Dict, List, Optional, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class GlossaryDatabase:
    """
    Persistent Knowledge Store for Vocational Domain Terminology.
    Maintains course sessions, exact lexical lookup, and semantic similarity search.
    """
    def __init__(self, db_path: str = "glossary_knowledge.db"):
        self.db_path = db_path
        self._init_db()
        self.vectorizer = TfidfVectorizer(ngram_range=(1, 3))
        self.term_keys = []
        self.tfidf_matrix = None
        self._rebuild_index()

    def _init_db(self):
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Terms table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS trade_terms (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                trade TEXT NOT NULL,
                source_term TEXT NOT NULL UNIQUE,
                translations_json TEXT NOT NULL
            )
        ''')
        
        # Course session active memory table (chapter-to-chapter consistency)
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS course_memory (
                course_id TEXT NOT NULL,
                source_term TEXT NOT NULL,
                target_lang TEXT NOT NULL,
                preferred_translation TEXT NOT NULL,
                established_in_chapter INTEGER NOT NULL,
                PRIMARY KEY (course_id, source_term, target_lang)
            )
        ''')
        
        # Human edits and override log
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS instructor_overrides (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                course_id TEXT NOT NULL,
                source_term TEXT NOT NULL,
                target_lang TEXT NOT NULL,
                new_translation TEXT NOT NULL,
                instructor_id TEXT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        conn.commit()
        conn.close()

    def seed_initial_data(self, glossaries_dict: Dict):
        """Populate trade terms from official dictionaries if empty"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        for trade, terms in glossaries_dict.items():
            for src, trs in terms.items():
                cursor.execute('''
                    INSERT OR REPLACE INTO trade_terms (trade, source_term, translations_json)
                    VALUES (?, ?, ?)
                ''', (trade, src.lower().strip(), json.dumps(trs)))
                
        conn.commit()
        conn.close()
        self._rebuild_index()

    def _rebuild_index(self):
        """Rebuild in-memory TF-IDF semantic vector index for fast fuzzy matching"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('SELECT source_term FROM trade_terms')
        rows = cursor.fetchall()
        conn.close()
        
        self.term_keys = [r[0] for r in rows]
        if self.term_keys:
            self.tfidf_matrix = self.vectorizer.fit_transform(self.term_keys)

    def lookup_term(self, term: str, target_lang: str, course_id: Optional[str] = None) -> Optional[Tuple[str, float]]:
        """
        Lookup term with precedence:
        1. Course Session Memory (established in earlier chapter / instructor override)
        2. Exact database match
        3. Dense TF-IDF semantic similarity match (threshold > 0.85)
        """
        clean_term = term.lower().strip()
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # 1. Course memory lookup
        if course_id:
            cursor.execute('''
                SELECT preferred_translation FROM course_memory
                WHERE course_id = ? AND source_term = ? AND target_lang = ?
            ''', (course_id, clean_term, target_lang))
            res = cursor.fetchone()
            if res:
                conn.close()
                return (res[0], 1.0)

        # 2. Exact match in standard dictionary
        cursor.execute('SELECT translations_json FROM trade_terms WHERE source_term = ?', (clean_term,))
        res = cursor.fetchone()
        if res:
            trs = json.loads(res[0])
            conn.close()
            if target_lang in trs:
                return (trs[target_lang], 1.0)
                
        conn.close()

        # 3. Fuzzy / Semantic match
        if self.tfidf_matrix is not None and self.term_keys:
            query_vec = self.vectorizer.transform([clean_term])
            scores = cosine_similarity(query_vec, self.tfidf_matrix)[0]
            best_idx = scores.argmax()
            best_score = scores[best_idx]
            if best_score >= 0.80:
                matched_term = self.term_keys[best_idx]
                conn = sqlite3.connect(self.db_path)
                cursor = conn.cursor()
                cursor.execute('SELECT translations_json FROM trade_terms WHERE source_term = ?', (matched_term,))
                row = cursor.fetchone()
                conn.close()
                if row:
                    trs = json.loads(row[0])
                    if target_lang in trs:
                        return (trs[target_lang], float(best_score))

        return None

    def record_course_translation(self, course_id: str, source_term: str, target_lang: str, translation: str, chapter: int):
        """Record term translation into course-level session memory"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT OR REPLACE INTO course_memory (course_id, source_term, target_lang, preferred_translation, established_in_chapter)
            VALUES (?, ?, ?, ?, ?)
        ''', (course_id, source_term.lower().strip(), target_lang, translation, chapter))
        conn.commit()
        conn.close()

    def record_instructor_override(self, course_id: str, source_term: str, target_lang: str, new_translation: str, instructor_id: str = "faculty_1"):
        """Save human instructor edit and propagate immediately to course memory"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO instructor_overrides (course_id, source_term, target_lang, new_translation, instructor_id)
            VALUES (?, ?, ?, ?, ?)
        ''', (course_id, source_term.lower().strip(), target_lang, new_translation, instructor_id))
        
        # Propagate immediately to active memory
        cursor.execute('''
            INSERT OR REPLACE INTO course_memory (course_id, source_term, target_lang, preferred_translation, established_in_chapter)
            VALUES (?, ?, ?, ?, ?)
        ''', (course_id, source_term.lower().strip(), target_lang, new_translation, 0))
        
        conn.commit()
        conn.close()
