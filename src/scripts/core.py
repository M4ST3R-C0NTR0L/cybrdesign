#!/usr/bin/env python3
"""
CybrDesign - Advanced Hybrid Search Engine
==========================================
An upgraded search engine combining BM25, fuzzy matching, synonym expansion,
and multi-field weighted scoring for intelligent design system discovery.

Features:
- Hybrid Search (BM25 + Levenshtein fuzzy matching + weighted field scoring)
- Synonym Expansion (e.g., "saas" → "software as a service")
- Multi-field Weighted Scoring (name=3x, keywords=2x, description=1x)
- Auto-domain Detection with TF-IDF
- Fuzzy Matching for typos ("glasmorphism" → "glassmorphism")
- Confidence scoring (0-1 scale)
- In-memory caching

Pure Python 3.x - No external dependencies required.
"""

import json
import math
import re
import os
from collections import defaultdict
from typing import Dict, List, Tuple, Any, Optional, Set


# =============================================================================
# SYNONYM EXPANSION
# =============================================================================

SYNONYM_MAP = {
    # Product types
    "saas": ["software as a service", "b2b", "subscription", "cloud"],
    "ecommerce": ["e-commerce", "online store", "shop", "retail"],
    "e commerce": ["e-commerce", "online store", "shop"],
    "app": ["application", "mobile app", "web app"],
    "landing page": ["landing", "sales page", "squeeze page"],
    "dashboard": ["admin", "analytics", "panel"],
    "micro saas": ["micro-saas", "indie", "solo", "niche"],
    "b2b": ["business to business", "enterprise", "corporate"],
    "b2c": ["business to consumer", "retail", "direct to consumer"],
    "cms": ["content management", "blog", "publishing"],
    "crm": ["customer relationship", "sales", "pipeline"],
    "erp": ["enterprise resource", "business management"],
    "hr": ["human resources", "recruiting", "hiring"],
    "ai": ["artificial intelligence", "machine learning", "ml", "llm"],
    "ml": ["machine learning", "ai", "model"],
    "ui": ["user interface", "interface", "design"],
    "ux": ["user experience", "experience", "usability"],
    "cta": ["call to action", "button", "conversion"],
    "seo": ["search engine", "organic", "ranking"],
    "api": ["application programming interface", "endpoint", "integration"],
    "sdk": ["software development kit", "library", "toolkit"],
    "db": ["database", "data", "storage"],
    "auth": ["authentication", "login", "security"],
    "crypto": ["cryptocurrency", "bitcoin", "blockchain", "web3"],
    "web3": ["blockchain", "decentralized", "crypto", "dapp"],
    "nft": ["non-fungible", "digital collectible"],
    "dev": ["developer", "development", "coding"],
    "cli": ["command line", "terminal", "shell"],
    "ide": ["integrated development environment", "editor"],
    "git": ["version control", "github", "repository"],
    "ci": ["continuous integration", "automation", "pipeline"],
    "cd": ["continuous deployment", "delivery"],
    "uxr": ["user research", "research", "testing"],
    "pm": ["product manager", "product management"],
    "kpi": ["key performance indicator", "metric"],
    "roi": ["return on investment", "profit"],
    "mvp": ["minimum viable product", "prototype"],
    "beta": ["early access", "preview", "testing"],
    "v1": ["version 1", "first release", "launch"],
    "v2": ["version 2", "second", "update"],
    # Design styles
    "glass": ["glassmorphism", "frosted", "transparent"],
    "neu": ["neumorphism", "soft ui", "embossed"],
    "newmorphism": ["neumorphism", "soft ui"],
    "flat": ["flat design", "material", "minimal"],
    "material": ["material design", "google", "flat"],
    "skeuo": ["skeuomorphism", "realistic", "3d"],
    "brutal": ["brutalism", "raw", "stark"],
    "minimal": ["minimalism", "clean", "simple", "swiss"],
    "dark": ["dark mode", "night", "oled"],
    "light": ["light mode", "day", "white"],
    "grad": ["gradient", "color blend", "vibrant"],
    "3d": ["three dimensional", "hyperrealism", "depth"],
    "2d": ["flat", "illustration", "vector"],
    "iso": ["isometric", "3d", "dimensional"],
    "retro": ["vintage", "old school", "classic"],
    "futuristic": ["future", "sci-fi", "modern"],
    "cyber": ["cyberpunk", "neon", "tech"],
    "clay": ["claymorphism", "soft", "playful"],
    "aurora": ["aurora ui", "gradient", "flowing"],
    "liquid": ["liquid glass", "fluid", "smooth"],
    # Typography
    "font": ["typeface", "typography", "text"],
    "serif": ["serif font", "times", "elegant"],
    "sans": ["sans-serif", "sans serif", "clean", "modern"],
    "mono": ["monospace", "code", "developer"],
    "display": ["heading", "title", "hero"],
    "body": ["text", "paragraph", "content"],
    # Colors
    "color": ["palette", "scheme", "theme"],
    "primary": ["main", "brand", "dominant"],
    "secondary": ["accent", "supporting"],
    "bg": ["background", "backdrop"],
    "fg": ["foreground", "text", "content"],
    # Charts/Data
    "chart": ["graph", "visualization", "plot"],
    "viz": ["visualization", "chart", "graph"],
    "pie": ["donut", "part-to-whole", "proportion"],
    "bar": ["column", "histogram", "comparison"],
    "line": ["trend", "time series", "timeline"],
    "scatter": ["correlation", "distribution", "xy"],
    "heatmap": ["heat map", "density", "matrix"],
    "table": ["grid", "data table", "spreadsheet"],
    # Icons
    "icon": ["symbol", "glyph", "pictogram"],
    "nav": ["navigation", "menu", "header"],
    "btn": ["button", "control", "input"],
    "form": ["input", "field", "control"],
    # Landing
    "hero": ["header", "banner", "intro"],
    "feat": ["features", "capabilities", "functions"],
    "pricing": ["plans", "cost", "payment"],
    "testimonial": ["review", "social proof", "quote"],
    "faq": ["questions", "answers", "help"],
    "footer": ["bottom", "end", "links"],
    # Development
    "react": ["reactjs", "javascript", "frontend"],
    "vue": ["vuejs", "javascript", "framework"],
    "angular": ["angularjs", "google", "framework"],
    "svelte": ["sveltejs", "compiler", "frontend"],
    "next": ["nextjs", "react", "ssr"],
    "nuxt": ["nuxtjs", "vue", "ssr"],
    "node": ["nodejs", "javascript", "backend"],
    "py": ["python", "backend", "scripting"],
    "ts": ["typescript", "typed", "javascript"],
    "js": ["javascript", "web", "frontend"],
    "css": ["stylesheet", "style", "design"],
    "html": ["markup", "structure", "semantic"],
    "mobile": ["ios", "android", "app"],
    "ios": ["iphone", "apple", "mobile"],
    "android": ["google", "mobile", "apk"],
    "rn": ["react native", "mobile", "cross-platform"],
    "flutter": ["google", "dart", "mobile"],
}


def expand_synonyms(query: str) -> List[str]:
    """Expand query with synonyms for better recall."""
    words = query.lower().split()
    expanded = set(words)
    
    for word in words:
        if word in SYNONYM_MAP:
            expanded.update(SYNONYM_MAP[word])
        # Check for partial matches
        for key, values in SYNONYM_MAP.items():
            if key in word or word in key:
                expanded.add(key)
                expanded.update(values)
    
    return list(expanded)


# =============================================================================
# LEVENSHTEIN DISTANCE (Fuzzy Matching)
# =============================================================================

def levenshtein_distance(s1: str, s2: str) -> int:
    """Calculate edit distance between two strings."""
    if len(s1) < len(s2):
        return levenshtein_distance(s2, s1)
    if len(s2) == 0:
        return len(s1)
    
    previous_row = range(len(s2) + 1)
    for i, c1 in enumerate(s1):
        current_row = [i + 1]
        for j, c2 in enumerate(s2):
            insertions = previous_row[j + 1] + 1
            deletions = current_row[j] + 1
            substitutions = previous_row[j] + (c1 != c2)
            current_row.append(min(insertions, deletions, substitutions))
        previous_row = current_row
    
    return previous_row[-1]


def fuzzy_match(query: str, target: str, max_distance: int = 2) -> Tuple[bool, float]:
    """
    Check if query fuzzy matches target.
    Returns (matched, similarity_score).
    """
    query_lower = query.lower()
    target_lower = target.lower()
    
    # Exact match
    if query_lower == target_lower:
        return True, 1.0
    
    # Substring match
    if query_lower in target_lower or target_lower in query_lower:
        return True, 0.9
    
    # Word-level fuzzy matching
    query_words = query_lower.split()
    target_words = target_lower.split()
    
    for qw in query_words:
        for tw in target_words:
            distance = levenshtein_distance(qw, tw)
            max_len = max(len(qw), len(tw))
            if max_len == 0:
                continue
            similarity = 1 - (distance / max_len)
            if distance <= max_distance and similarity >= 0.7:
                return True, similarity
    
    return False, 0.0


def fuzzy_score(query: str, text: str) -> float:
    """Calculate fuzzy match score between query and text."""
    query_words = query.lower().split()
    text_lower = text.lower()
    text_words = text_lower.split()
    
    total_score = 0.0
    matches = 0
    
    for qw in query_words:
        best_score = 0.0
        for tw in text_words:
            distance = levenshtein_distance(qw, tw)
            max_len = max(len(qw), len(tw))
            if max_len > 0:
                similarity = 1 - (distance / max_len)
                if similarity >= 0.6:
                    best_score = max(best_score, similarity)
        if best_score > 0:
            total_score += best_score
            matches += 1
    
    if matches == 0:
        return 0.0
    return total_score / len(query_words)


# =============================================================================
# BM25 IMPLEMENTATION
# =============================================================================

class BM25:
    """
    BM25 ranking function implementation.
    BM25 is a bag-of-words retrieval function that ranks documents based on
    the query terms appearing in each document.
    """
    
    def __init__(self, documents: List[str], k1: float = 1.5, b: float = 0.75):
        """
        Initialize BM25 with documents.
        
        Args:
            documents: List of text documents
            k1: Term frequency saturation parameter (default 1.5)
            b: Length normalization parameter (default 0.75)
        """
        self.k1 = k1
        self.b = b
        self.documents = documents
        self.doc_count = len(documents)
        
        # Tokenize documents
        self.tokenized_docs = [self._tokenize(doc) for doc in documents]
        
        # Calculate document frequencies
        self.df = defaultdict(int)
        for tokens in self.tokenized_docs:
            unique_tokens = set(tokens)
            for token in unique_tokens:
                self.df[token] += 1
        
        # Calculate IDF for each term
        self.idf = {}
        for term, freq in self.df.items():
            # BM25 IDF formula
            self.idf[term] = math.log(
                (self.doc_count - freq + 0.5) / (freq + 0.5) + 1
            )
        
        # Calculate average document length
        doc_lengths = [len(tokens) for tokens in self.tokenized_docs]
        self.avgdl = sum(doc_lengths) / self.doc_count if self.doc_count > 0 else 0
        self.doc_lengths = doc_lengths
    
    def _tokenize(self, text: str) -> List[str]:
        """Tokenize text into lowercase alphanumeric terms."""
        return re.findall(r'\b[a-zA-Z0-9]+\b', text.lower())
    
    def _score_document(self, query_tokens: List[str], doc_idx: int) -> float:
        """Calculate BM25 score for a single document."""
        tokens = self.tokenized_docs[doc_idx]
        doc_len = self.doc_lengths[doc_idx]
        
        score = 0.0
        for term in query_tokens:
            if term not in self.idf:
                continue
            
            # Term frequency in document
            tf = tokens.count(term)
            if tf == 0:
                continue
            
            # BM25 formula
            numerator = tf * (self.k1 + 1)
            denominator = tf + self.k1 * (1 - self.b + self.b * doc_len / self.avgdl)
            score += self.idf[term] * (numerator / denominator)
        
        return score
    
    def search(self, query: str, top_n: int = 10) -> List[Tuple[int, float]]:
        """
        Search documents and return ranked results.
        
        Returns:
            List of (document_index, score) tuples, sorted by score desc
        """
        query_tokens = self._tokenize(query)
        if not query_tokens:
            return []
        
        scores = []
        for idx in range(self.doc_count):
            score = self._score_document(query_tokens, idx)
            if score > 0:
                scores.append((idx, score))
        
        # Sort by score descending
        scores.sort(key=lambda x: x[1], reverse=True)
        return scores[:top_n]


# =============================================================================
# DATA CACHE
# =============================================================================

class DataCache:
    """In-memory cache for loaded JSON data."""
    
    _instance = None
    _cache: Dict[str, Any] = {}
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def get(self, key: str) -> Optional[Any]:
        return self._cache.get(key)
    
    def set(self, key: str, value: Any):
        self._cache[key] = value
    
    def clear(self):
        self._cache.clear()
    
    def keys(self) -> Set[str]:
        return set(self._cache.keys())


# =============================================================================
# SEARCH ENGINE
# =============================================================================

class CybrSearchEngine:
    """
    Advanced hybrid search engine for CybrDesign.
    Combines BM25, fuzzy matching, and weighted field scoring.
    """
    
    # Field weights for scoring
    FIELD_WEIGHTS = {
        'name': 3.0,           # Product/Style names get highest weight
        'title': 3.0,
        'keywords': 2.0,       # Keywords get medium weight
        'category': 2.0,
        'type': 1.5,
        'description': 1.0,    # Descriptions get base weight
        'notes': 1.0,
        'best_for': 1.0,
    }
    
    # Domain configurations with TF-IDF terms
    DOMAINS = {
        'products': {
            'file': 'products.json',
            'id_field': 'Product Type',
            'searchable_fields': [
                'Product Type', 'Keywords', 'Primary Style Recommendation',
                'Secondary Styles', 'Landing Page Pattern', 'Dashboard Style (if applicable)',
                'Color Palette Focus', 'Key Considerations'
            ],
            'name_field': 'Product Type',
            'keyword_field': 'Keywords',
        },
        'styles': {
            'file': 'styles.json',
            'id_field': 'Style Category',
            'searchable_fields': [
                'Style Category', 'Type', 'Keywords', 'Primary Colors', 'Secondary Colors',
                'Effects & Animation', 'Best For', 'Do Not Use For', 'AI Prompt Keywords',
                'CSS/Technical Keywords'
            ],
            'name_field': 'Style Category',
            'keyword_field': 'Keywords',
        },
        'colors': {
            'file': 'colors.json',
            'id_field': 'Product Type',
            'searchable_fields': [
                'Product Type', 'Notes', 'Primary', 'Secondary', 'Accent',
                'Background', 'Foreground'
            ],
            'name_field': 'Product Type',
            'keyword_field': 'Notes',
        },
        'typography': {
            'file': 'typography.json',
            'id_field': 'Font Pairing Name',
            'searchable_fields': [
                'Font Pairing Name', 'Category', 'Heading Font', 'Body Font',
                'Mood/Style Keywords', 'Best For', 'Notes'
            ],
            'name_field': 'Font Pairing Name',
            'keyword_field': 'Mood/Style Keywords',
        },
        'landing': {
            'file': 'landing.json',
            'id_field': 'Pattern Name',
            'searchable_fields': [
                'Pattern Name', 'Keywords', 'Section Order', 'Color Strategy',
                'Recommended Effects', 'Conversion Optimization'
            ],
            'name_field': 'Pattern Name',
            'keyword_field': 'Keywords',
        },
        'ui_reasoning': {
            'file': 'ui-reasoning.json',
            'id_field': 'UI_Category',
            'searchable_fields': [
                'UI_Category', 'Recommended_Pattern', 'Style_Priority',
                'Color_Mood', 'Typography_Mood', 'Key_Effects', 'Anti_Patterns'
            ],
            'name_field': 'UI_Category',
            'keyword_field': 'Style_Priority',
        },
        'ux_guidelines': {
            'file': 'ux-guidelines.json',
            'id_field': 'Issue',
            'searchable_fields': [
                'Category', 'Issue', 'Platform', 'Description', 'Do', "Don't"
            ],
            'name_field': 'Issue',
            'keyword_field': 'Description',
        },
        'charts': {
            'file': 'charts.json',
            'id_field': 'Data Type',
            'searchable_fields': [
                'Data Type', 'Keywords', 'Best Chart Type', 'Secondary Options',
                'When to Use', 'When NOT to Use', 'Library Recommendation'
            ],
            'name_field': 'Data Type',
            'keyword_field': 'Keywords',
        },
        'icons': {
            'file': 'icons.json',
            'id_field': 'Icon Name',
            'searchable_fields': [
                'Category', 'Icon Name', 'Keywords', 'Library', 'Best For'
            ],
            'name_field': 'Icon Name',
            'keyword_field': 'Keywords',
        },
        'google_fonts': {
            'file': 'google-fonts.json',
            'id_field': 'family',
            'searchable_fields': ['family', 'category', 'variants', 'subsets'],
            'name_field': 'family',
            'keyword_field': 'category',
        },
        'react_performance': {
            'file': 'react-performance.json',
            'id_field': 'Issue',
            'searchable_fields': [
                'Category', 'Issue', 'Keywords', 'Platform', 'Description', 'Do', "Don't"
            ],
            'name_field': 'Issue',
            'keyword_field': 'Keywords',
        },
        'app_interface': {
            'file': 'app-interface.json',
            'id_field': 'Issue',
            'searchable_fields': [
                'Category', 'Issue', 'Keywords', 'Platform', 'Description', 'Do', "Don't"
            ],
            'name_field': 'Issue',
            'keyword_field': 'Keywords',
        },
        'react_native': {
            'file': 'stacks/react-native.json',
            'id_field': 'Guideline',
            'searchable_fields': [
                'Category', 'Guideline', 'Description', 'Do', "Don't", 'Platform'
            ],
            'name_field': 'Guideline',
            'keyword_field': 'Description',
        },
    }
    
    # Domain detection terms (TF-IDF style)
    DOMAIN_TERMS = {
        'products': ['saas', 'ecommerce', 'dashboard', 'app', 'platform', 'b2b', 'product'],
        'styles': ['glassmorphism', 'neumorphism', 'brutalism', 'minimalism', 'style', 'design', 'aesthetic'],
        'colors': ['palette', 'color', 'hex', 'rgb', 'primary', 'secondary', 'accent', 'background'],
        'typography': ['font', 'typeface', 'serif', 'sans', 'pairing', 'heading', 'body text'],
        'landing': ['landing page', 'hero', 'cta', 'conversion', 'funnel', 'pattern'],
        'ui_reasoning': ['ui', 'reasoning', 'decision', 'pattern', 'anti-pattern'],
        'ux_guidelines': ['ux', 'user experience', 'guideline', 'best practice', 'navigation'],
        'charts': ['chart', 'graph', 'visualization', 'data', 'plot', 'diagram'],
        'icons': ['icon', 'symbol', 'glyph', 'phosphor', 'lucide', 'fontawesome'],
        'google_fonts': ['google font', 'font family', 'typeface', 'webfont'],
        'react_performance': ['react', 'performance', 'optimization', 'async', 'render'],
        'app_interface': ['mobile', 'ios', 'android', 'app', 'interface', 'native'],
        'react_native': ['react native', 'mobile', 'cross-platform', 'rn'],
    }
    
    def __init__(self, data_dir: Optional[str] = None):
        """
        Initialize the search engine.
        
        Args:
            data_dir: Path to data directory. If None, uses relative path from script.
        """
        if data_dir is None:
            # Get directory relative to this script
            script_dir = os.path.dirname(os.path.abspath(__file__))
            data_dir = os.path.join(script_dir, '..', 'data')
        
        self.data_dir = os.path.abspath(data_dir)
        self.cache = DataCache()
        self.bm25_indices: Dict[str, BM25] = {}
        self.domain_data: Dict[str, List[Dict]] = {}
        
        self._load_all_domains()
    
    def _get_data_path(self, filename: str) -> str:
        """Get full path to a data file."""
        return os.path.join(self.data_dir, filename)
    
    def _load_json(self, filename: str) -> List[Dict]:
        """Load JSON file with caching."""
        cache_key = f"json:{filename}"
        cached = self.cache.get(cache_key)
        if cached is not None:
            return cached
        
        filepath = self._get_data_path(filename)
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                data = json.load(f)
            self.cache.set(cache_key, data)
            return data
        except (FileNotFoundError, json.JSONDecodeError) as e:
            print(f"Warning: Could not load {filepath}: {e}")
            return []
    
    def _load_all_domains(self):
        """Load all domain data and build BM25 indices."""
        for domain, config in self.DOMAINS.items():
            data = self._load_json(config['file'])
            self.domain_data[domain] = data
            
            # Build searchable documents for BM25
            documents = []
            for item in data:
                doc_parts = []
                for field in config['searchable_fields']:
                    if field in item and item[field]:
                        doc_parts.append(str(item[field]))
                documents.append(' '.join(doc_parts))
            
            if documents:
                self.bm25_indices[domain] = BM25(documents)
    
    def _detect_domain(self, query: str) -> Optional[str]:
        """
        Auto-detect the most relevant domain using TF-IDF scoring.
        Returns the best matching domain or None if uncertain.
        """
        query_lower = query.lower()
        query_words = set(re.findall(r'\b[a-zA-Z0-9]+\b', query_lower))
        
        domain_scores = {}
        for domain, terms in self.DOMAIN_TERMS.items():
            score = 0
            for term in terms:
                term_words = term.lower().split()
                # Check for full term match
                if term in query_lower:
                    score += 2
                # Check for partial word matches
                for tw in term_words:
                    if tw in query_words:
                        score += 1
            domain_scores[domain] = score
        
        if not domain_scores:
            return None
        
        # Return domain with highest score
        best_domain = max(domain_scores, key=domain_scores.get)
        best_score = domain_scores[best_domain]
        
        # Only return if score is meaningful
        if best_score >= 1:
            return best_domain
        return None
    
    def _calculate_field_weighted_score(
        self, 
        query: str, 
        item: Dict, 
        config: Dict
    ) -> float:
        """
        Calculate weighted score based on field matches.
        Higher weights for name/title fields, lower for descriptions.
        """
        score = 0.0
        query_lower = query.lower()
        
        # Check name field (highest weight)
        name_field = config.get('name_field')
        if name_field and name_field in item:
            name = str(item[name_field]).lower()
            if query_lower == name:
                score += self.FIELD_WEIGHTS['name'] * 1.0
            elif query_lower in name:
                score += self.FIELD_WEIGHTS['name'] * 0.8
            # Fuzzy match on name
            _, fuzzy_sim = fuzzy_match(query, name, max_distance=1)
            if fuzzy_sim >= 0.8:
                score += self.FIELD_WEIGHTS['name'] * fuzzy_sim * 0.6
        
        # Check keyword field
        keyword_field = config.get('keyword_field')
        if keyword_field and keyword_field in item:
            keywords = str(item[keyword_field]).lower()
            if query_lower in keywords:
                score += self.FIELD_WEIGHTS['keywords'] * 0.9
            # Check individual keywords
            keyword_list = [k.strip() for k in keywords.replace(',', ' ').split()]
            for kw in keyword_list:
                if query_lower in kw or kw in query_lower:
                    score += self.FIELD_WEIGHTS['keywords'] * 0.5
        
        # Check all searchable fields with appropriate weights
        for field in config.get('searchable_fields', []):
            if field not in item or not item[field]:
                continue
            
            field_lower = field.lower()
            weight = self.FIELD_WEIGHTS.get('description', 1.0)
            
            # Determine field type for weighting
            if any(x in field_lower for x in ['name', 'title', 'category']):
                weight = self.FIELD_WEIGHTS.get('name', 3.0)
            elif any(x in field_lower for x in ['keyword', 'type']):
                weight = self.FIELD_WEIGHTS.get('keywords', 2.0)
            
            field_value = str(item[field]).lower()
            
            # Exact match within field
            if query_lower in field_value:
                score += weight * 0.7
            
            # Fuzzy match within field
            fuzzy_score_val = fuzzy_score(query, field_value)
            if fuzzy_score_val > 0:
                score += weight * fuzzy_score_val * 0.5
        
        return score
    
    def search(
        self, 
        query: str, 
        domain: Optional[str] = None,
        top_n: int = 10,
        min_confidence: float = 0.1,
        use_fuzzy: bool = True
    ) -> Dict[str, Any]:
        """
        Search within a specific domain.
        
        Args:
            query: Search query
            domain: Domain to search (e.g., 'products', 'styles'). Auto-detected if None.
            top_n: Maximum number of results
            min_confidence: Minimum confidence score (0-1)
            use_fuzzy: Whether to use fuzzy matching
        
        Returns:
            Dictionary with results, confidence scores, and metadata
        """
        if not query.strip():
            return {'results': [], 'domain': domain, 'query': query}
        
        # Auto-detect domain if not specified
        detected_domain = domain
        if domain is None:
            detected_domain = self._detect_domain(query)
        
        if detected_domain is None or detected_domain not in self.DOMAINS:
            return {
                'results': [],
                'domain': detected_domain,
                'query': query,
                'error': 'Could not determine domain. Please specify.'
            }
        
        config = self.DOMAINS[detected_domain]
        data = self.domain_data.get(detected_domain, [])
        
        if not data:
            return {
                'results': [],
                'domain': detected_domain,
                'query': query
            }
        
        # Expand query with synonyms
        expanded_queries = expand_synonyms(query)
        
        # Get BM25 scores
        bm25_scores = {}
        if detected_domain in self.bm25_indices:
            # Search with original query
            for idx, score in self.bm25_indices[detected_domain].search(query, top_n=len(data)):
                bm25_scores[idx] = score
            
            # Search with expanded synonyms (additively)
            for eq in expanded_queries:
                for idx, score in self.bm25_indices[detected_domain].search(eq, top_n=len(data)):
                    bm25_scores[idx] = bm25_scores.get(idx, 0) + score * 0.3
        
        # Calculate hybrid scores
        results = []
        for idx, item in enumerate(data):
            # BM25 component
            bm25_score = bm25_scores.get(idx, 0)
            
            # Field-weighted component
            field_score = self._calculate_field_weighted_score(query, item, config)
            
            # Add synonym expansion field scores
            for eq in expanded_queries[1:]:  # Skip original query
                field_score += self._calculate_field_weighted_score(eq, item, config) * 0.2
            
            # Fuzzy component
            fuzzy_score_val = 0.0
            if use_fuzzy:
                doc_text = ' '.join(str(item.get(f, '')) for f in config['searchable_fields'])
                fuzzy_score_val = fuzzy_score(query, doc_text)
            
            # Combine scores (weighted average)
            # Normalize BM25 score
            max_bm25 = max(bm25_scores.values()) if bm25_scores else 1
            normalized_bm25 = bm25_score / max_bm25 if max_bm25 > 0 else 0
            
            # Field score is already roughly 0-10 range, normalize
            normalized_field = min(field_score / 10, 1.0)
            
            # Combine: 40% BM25, 40% field-weighted, 20% fuzzy
            final_score = (
                normalized_bm25 * 0.4 +
                normalized_field * 0.4 +
                fuzzy_score_val * 0.2
            )
            
            if final_score >= min_confidence:
                results.append({
                    'item': item,
                    'score': final_score,
                    'bm25_score': normalized_bm25,
                    'field_score': normalized_field,
                    'fuzzy_score': fuzzy_score_val,
                    'index': idx
                })
        
        # Sort by final score
        results.sort(key=lambda x: x['score'], reverse=True)
        
        # Take top N and format
        top_results = results[:top_n]
        
        return {
            'results': [
                {
                    'data': r['item'],
                    'confidence': round(r['score'], 3),
                    'bm25': round(r['bm25_score'], 3),
                    'field_match': round(r['field_score'], 3),
                    'fuzzy': round(r['fuzzy_score'], 3),
                    'index': r['index']
                }
                for r in top_results
            ],
            'domain': detected_domain,
            'query': query,
            'expanded_queries': expanded_queries,
            'total_matches': len(results)
        }
    
    def fuzzy_search(
        self, 
        query: str, 
        domain: Optional[str] = None,
        top_n: int = 10,
        max_distance: int = 2,
        search_all: bool = False
    ) -> Dict[str, Any]:
        """
        Fuzzy search with typo tolerance.
        More forgiving than regular search.
        
        Args:
            query: Search query (can contain typos)
            domain: Domain to search. Auto-detected if None, or searches all if detection fails.
            top_n: Maximum results
            max_distance: Maximum Levenshtein distance for fuzzy matching
            search_all: If True, search all domains when domain detection fails
        
        Returns:
            Dictionary with fuzzy-matched results
        """
        if not query.strip():
            return {'results': [], 'domain': domain, 'query': query}
        
        # Auto-detect domain
        detected_domain = domain
        if domain is None:
            detected_domain = self._detect_domain(query)
            # If detection fails and search_all is enabled, search all domains
            if detected_domain is None:
                if search_all:
                    return self._fuzzy_search_all(query, top_n, max_distance)
                else:
                    # Default to searching popular domains
                    return self._fuzzy_search_popular(query, top_n, max_distance)
        
        config = self.DOMAINS[detected_domain]
        data = self.domain_data.get(detected_domain, [])
        
        results = []
        query_lower = query.lower()
        
        for idx, item in enumerate(data):
            best_fuzzy_score = 0.0
            matched_field = None
            
            # Check all searchable fields with fuzzy matching
            for field in config['searchable_fields']:
                if field not in item or not item[field]:
                    continue
                
                field_value = str(item[field])
                
                # Word-level fuzzy matching
                query_words = query_lower.split()
                field_words = field_value.lower().split()
                
                field_score = 0.0
                for qw in query_words:
                    word_best = 0.0
                    for fw in field_words:
                        distance = levenshtein_distance(qw, fw)
                        max_len = max(len(qw), len(fw))
                        if max_len > 0 and distance <= max_distance:
                            similarity = 1 - (distance / max_len)
                            word_best = max(word_best, similarity)
                    field_score += word_best
                
                avg_score = field_score / len(query_words) if query_words else 0
                
                if avg_score > best_fuzzy_score:
                    best_fuzzy_score = avg_score
                    matched_field = field
            
            if best_fuzzy_score >= 0.5:  # Minimum threshold
                results.append({
                    'item': item,
                    'score': best_fuzzy_score,
                    'matched_field': matched_field,
                    'index': idx
                })
        
        # Sort by score
        results.sort(key=lambda x: x['score'], reverse=True)
        
        return {
            'results': [
                {
                    'data': r['item'],
                    'confidence': round(r['score'], 3),
                    'matched_field': r['matched_field'],
                    'index': r['index']
                }
                for r in results[:top_n]
            ],
            'domain': detected_domain,
            'query': query,
            'total_matches': len(results)
        }
    
    def _fuzzy_search_popular(self, query: str, top_n: int, max_distance: int) -> Dict[str, Any]:
        """Fuzzy search across most popular domains when auto-detection fails."""
        popular_domains = ['styles', 'products', 'icons', 'ux_guidelines']
        all_results = []
        
        for domain in popular_domains:
            if domain not in self.DOMAINS:
                continue
            result = self._fuzzy_search_domain(query, domain, top_n, max_distance)
            for r in result.get('results', []):
                r['_domain'] = domain
                all_results.append(r)
        
        # Sort by confidence
        all_results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return {
            'results': all_results[:top_n],
            'domain': 'multiple (popular)',
            'query': query,
            'total_matches': len(all_results)
        }
    
    def _fuzzy_search_all(self, query: str, top_n: int, max_distance: int) -> Dict[str, Any]:
        """Fuzzy search across all domains."""
        all_results = []
        
        for domain in self.DOMAINS.keys():
            result = self._fuzzy_search_domain(query, domain, top_n, max_distance)
            for r in result.get('results', []):
                r['_domain'] = domain
                all_results.append(r)
        
        # Sort by confidence
        all_results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return {
            'results': all_results[:top_n],
            'domain': 'all',
            'query': query,
            'total_matches': len(all_results)
        }
    
    def _fuzzy_search_domain(
        self, query: str, domain: str, top_n: int, max_distance: int
    ) -> Dict[str, Any]:
        """Internal method to fuzzy search a single domain."""
        config = self.DOMAINS[domain]
        data = self.domain_data.get(domain, [])
        
        results = []
        query_lower = query.lower()
        
        for idx, item in enumerate(data):
            best_fuzzy_score = 0.0
            matched_field = None
            
            for field in config['searchable_fields']:
                if field not in item or not item[field]:
                    continue
                
                field_value = str(item[field])
                query_words = query_lower.split()
                field_words = field_value.lower().split()
                
                field_score = 0.0
                for qw in query_words:
                    word_best = 0.0
                    for fw in field_words:
                        distance = levenshtein_distance(qw, fw)
                        max_len = max(len(qw), len(fw))
                        if max_len > 0 and distance <= max_distance:
                            similarity = 1 - (distance / max_len)
                            word_best = max(word_best, similarity)
                    field_score += word_best
                
                avg_score = field_score / len(query_words) if query_words else 0
                if avg_score > best_fuzzy_score:
                    best_fuzzy_score = avg_score
                    matched_field = field
            
            if best_fuzzy_score >= 0.5:
                results.append({
                    'data': item,
                    'confidence': round(best_fuzzy_score, 3),
                    'matched_field': matched_field,
                    'index': idx
                })
        
        results.sort(key=lambda x: x['confidence'], reverse=True)
        
        return {
            'results': results[:top_n],
            'domain': domain,
            'query': query,
            'total_matches': len(results)
        }
    
    def search_multi(
        self, 
        query: str,
        domains: Optional[List[str]] = None,
        top_n: int = 10,
        min_confidence: float = 0.15,
        use_fuzzy: bool = True
    ) -> Dict[str, Any]:
        """
        Search across all domains or specified domains.
        
        Args:
            query: Search query
            domains: List of domains to search. If None, searches all.
            top_n: Maximum results per domain
            min_confidence: Minimum confidence score
            use_fuzzy: Whether to use fuzzy matching
        
        Returns:
            Dictionary with results grouped by domain
        """
        if not query.strip():
            return {'results_by_domain': {}, 'query': query}
        
        target_domains = domains or list(self.DOMAINS.keys())
        
        results_by_domain = {}
        for domain in target_domains:
            if domain not in self.DOMAINS:
                continue
            
            result = self.search(
                query=query,
                domain=domain,
                top_n=top_n,
                min_confidence=min_confidence,
                use_fuzzy=use_fuzzy
            )
            
            if result.get('results'):
                results_by_domain[domain] = result
        
        # Sort domains by best match score
        sorted_domains = sorted(
            results_by_domain.items(),
            key=lambda x: x[1]['results'][0]['confidence'] if x[1].get('results') else 0,
            reverse=True
        )
        
        return {
            'results_by_domain': dict(sorted_domains),
            'query': query,
            'domains_searched': list(target_domains),
            'domains_with_results': list(results_by_domain.keys())
        }
    
    def search_stack(
        self, 
        stack: str, 
        query: str,
        top_n: int = 10,
        min_confidence: float = 0.1
    ) -> Dict[str, Any]:
        """
        Search within a specific technology stack.
        
        Args:
            stack: Stack name (e.g., 'react-native')
            query: Search query
            top_n: Maximum results
            min_confidence: Minimum confidence score
        
        Returns:
            Dictionary with stack-specific results
        """
        stack_key = f"stacks/{stack}"
        
        # Map common stack names
        stack_map = {
            'react-native': 'react_native',
            'reactnative': 'react_native',
            'rn': 'react_native',
            'mobile': 'react_native',
        }
        
        domain = stack_map.get(stack.lower(), stack)
        
        if domain not in self.DOMAINS:
            return {
                'results': [],
                'stack': stack,
                'query': query,
                'error': f'Stack "{stack}" not found. Available: react-native'
            }
        
        return self.search(query, domain=domain, top_n=top_n, min_confidence=min_confidence)
    
    def get_domain_list(self) -> List[str]:
        """Get list of available domains."""
        return list(self.DOMAINS.keys())
    
    def get_domain_info(self, domain: str) -> Optional[Dict]:
        """Get information about a specific domain."""
        if domain not in self.DOMAINS:
            return None
        
        config = self.DOMAINS[domain]
        data = self.domain_data.get(domain, [])
        
        return {
            'name': domain,
            'file': config['file'],
            'record_count': len(data),
            'id_field': config['id_field'],
            'searchable_fields': config['searchable_fields']
        }


# =============================================================================
# CONVENIENCE FUNCTIONS (API Compatibility)
# =============================================================================

# Global search engine instance
_search_engine: Optional[CybrSearchEngine] = None


def _get_engine() -> CybrSearchEngine:
    """Get or create global search engine instance."""
    global _search_engine
    if _search_engine is None:
        _search_engine = CybrSearchEngine()
    return _search_engine


def search(
    query: str, 
    domain: Optional[str] = None,
    top_n: int = 10,
    min_confidence: float = 0.1
) -> Dict[str, Any]:
    """
    Search for items matching the query.
    
    Args:
        query: Search query string
        domain: Domain to search (products, styles, colors, etc.)
        top_n: Maximum number of results
        min_confidence: Minimum confidence threshold (0-1)
    
    Returns:
        Dictionary with results and metadata
    """
    engine = _get_engine()
    return engine.search(query, domain, top_n, min_confidence)


def search_stack(
    stack: str, 
    query: str,
    top_n: int = 10,
    min_confidence: float = 0.1
) -> Dict[str, Any]:
    """
    Search within a specific technology stack.
    
    Args:
        stack: Stack name (e.g., 'react-native')
        query: Search query string
        top_n: Maximum number of results
        min_confidence: Minimum confidence threshold
    
    Returns:
        Dictionary with stack-specific results
    """
    engine = _get_engine()
    return engine.search_stack(stack, query, top_n, min_confidence)


def fuzzy_search(
    query: str, 
    domain: Optional[str] = None,
    top_n: int = 10
) -> Dict[str, Any]:
    """
    Fuzzy search with typo tolerance.
    
    Args:
        query: Search query (can contain typos)
        domain: Domain to search
        top_n: Maximum number of results
    
    Returns:
        Dictionary with fuzzy-matched results
    """
    engine = _get_engine()
    return engine.fuzzy_search(query, domain, top_n)


def search_multi(
    query: str,
    domains: Optional[List[str]] = None,
    top_n: int = 10
) -> Dict[str, Any]:
    """
    Search across multiple or all domains.
    
    Args:
        query: Search query string
        domains: List of domains to search (None = all)
        top_n: Maximum results per domain
    
    Returns:
        Dictionary with results grouped by domain
    """
    engine = _get_engine()
    return engine.search_multi(query, domains, top_n)


def get_domains() -> List[str]:
    """Get list of available domains."""
    engine = _get_engine()
    return engine.get_domain_list()


# =============================================================================
# MAIN ENTRY POINT (for testing)
# =============================================================================

if __name__ == '__main__':
    import sys
    
    # Simple CLI test
    engine = CybrSearchEngine()
    
    if len(sys.argv) < 2:
        print("Usage: python core.py <query> [domain]")
        print(f"\nAvailable domains: {', '.join(engine.get_domain_list())}")
        sys.exit(1)
    
    query = sys.argv[1]
    domain = sys.argv[2] if len(sys.argv) > 2 else None
    
    print(f"\n🔍 Searching for: '{query}'")
    if domain:
        print(f"📁 Domain: {domain}")
    print("-" * 50)
    
    result = engine.search(query, domain, top_n=5)
    
    if result.get('error'):
        print(f"❌ Error: {result['error']}")
    elif not result.get('results'):
        print("❌ No results found")
    else:
        print(f"✅ Found {result.get('total_matches', 0)} matches")
        print(f"📊 Detected domain: {result.get('domain')}")
        print()
        
        for i, r in enumerate(result['results'], 1):
            item = r['data']
            conf = r['confidence']
            
            # Get display name
            name = item.get('Product Type') or item.get('Style Category') or \
                   item.get('Font Pairing Name') or item.get('Pattern Name') or \
                   item.get('Icon Name') or item.get('Data Type') or \
                   item.get('Issue') or item.get('UI_Category') or \
                   item.get('family') or item.get('Guideline') or 'Unknown'
            
            print(f"{i}. {name} (confidence: {conf:.3f})")
            
            # Show relevant field
            if 'Keywords' in item:
                print(f"   Keywords: {item['Keywords'][:60]}...")
            elif 'Description' in item:
                print(f"   {item['Description'][:60]}...")
    
    print()
