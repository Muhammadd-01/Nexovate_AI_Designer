"""
Creative Pattern Intelligence Engine

This module learns and stores patterns for effective social media content.
It uses FAISS for semantic similarity search to find relevant patterns.

Key Principle: We learn PATTERNS (layout logic, pacing, hooks), not copy designs.
"""
import json
from pathlib import Path
from typing import Optional
import numpy as np
from pydantic import BaseModel
import faiss

# Note: sentence-transformers will be imported conditionally to avoid startup delay
_sentence_transformer = None


def get_embedding_model():
    """Lazy load the embedding model"""
    global _sentence_transformer
    if _sentence_transformer is None:
        from sentence_transformers import SentenceTransformer
        _sentence_transformer = SentenceTransformer('all-MiniLM-L6-v2')
    return _sentence_transformer


class ContentPattern(BaseModel):
    """A content pattern definition"""
    pattern_id: str
    category: str  # reel_hooks, carousel_structures, cta_psychology, etc.
    name: str
    description: str
    effectiveness_score: float  # 0.0 to 1.0
    best_for: list[str]  # What content types this works best for
    structure: str  # How to implement this pattern
    example: Optional[str] = None
    psychological_trigger: Optional[str] = None


class PatternEngine:
    """
    The Creative Pattern Intelligence Engine
    
    This module stores patterns as vector embeddings and uses semantic search
    to find the most relevant patterns for any given content request.
    
    Patterns are abstract templates, not specific designs:
    - "Start with a question hook" (pattern)
    - NOT "Copy Nike's exact video" (copying)
    """
    
    def __init__(self, 
                 index_path: str = "./data/faiss_index",
                 embedding_dim: int = 384):
        """
        Initialize the Pattern Engine.
        
        Args:
            index_path: Directory to store/load FAISS index
            embedding_dim: Dimension of embeddings (384 for MiniLM)
        """
        self.index_path = Path(index_path)
        self.embedding_dim = embedding_dim
        self.patterns: list[ContentPattern] = []
        self.index: Optional[faiss.IndexFlatL2] = None
        
        # Ensure directory exists
        self.index_path.mkdir(parents=True, exist_ok=True)
        
        # Load existing index or create new
        self._load_or_initialize()
    
    def _load_or_initialize(self):
        """Load existing FAISS index or initialize a new one"""
        index_file = self.index_path / "patterns.index"
        patterns_file = self.index_path / "patterns.json"
        
        if index_file.exists() and patterns_file.exists():
            # Load existing
            self.index = faiss.read_index(str(index_file))
            with open(patterns_file, 'r', encoding='utf-8') as f:
                patterns_data = json.load(f)
                self.patterns = [ContentPattern(**p) for p in patterns_data]
        else:
            # Initialize new
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            self.patterns = []
            # Add default patterns
            self._add_default_patterns()
    
    def _add_default_patterns(self):
        """Add default content patterns to the engine"""
        default_patterns = [
            # Reel Hooks
            ContentPattern(
                pattern_id="hook_question",
                category="reel_hooks",
                name="Question Hook",
                description="Start with a compelling question that addresses a pain point",
                effectiveness_score=0.85,
                best_for=["awareness", "engagement", "education"],
                structure="Question (0-2s) → Agitation (2-5s) → Solution tease → Value → CTA",
                example="Still answering leads manually?",
                psychological_trigger="Curiosity + Pain Recognition"
            ),
            ContentPattern(
                pattern_id="hook_countdown",
                category="reel_hooks",
                name="Countdown Urgency",
                description="Start with a visual countdown to create immediate attention",
                effectiveness_score=0.80,
                best_for=["announcements", "launches", "tips"],
                structure="Countdown (3,2,1) → Reveal → Explain → CTA",
                example="3 ways AI is changing real estate: 3... 2... 1...",
                psychological_trigger="Anticipation + FOMO"
            ),
            ContentPattern(
                pattern_id="hook_shock_stat",
                category="reel_hooks",
                name="Shocking Statistic",
                description="Lead with a surprising statistic to stop the scroll",
                effectiveness_score=0.82,
                best_for=["education", "awareness", "credibility"],
                structure="Statistic (0-3s) → Context → Implication → Solution → CTA",
                example="70% of leads go to the first responder",
                psychological_trigger="Surprise + Fear of Missing Out"
            ),
            ContentPattern(
                pattern_id="hook_problem_agitate",
                category="reel_hooks",
                name="Problem-Agitate-Solution",
                description="Present a problem, make it hurt, then offer relief",
                effectiveness_score=0.88,
                best_for=["service promotion", "conversion", "pain point messaging"],
                structure="Problem (0-3s) → Agitate pain (3-8s) → Solution (8-15s) → CTA (15-20s)",
                example="[Problem] Slow responses → [Agitate] Losing deals → [Solution] AI chatbot",
                psychological_trigger="Pain Amplification + Relief"
            ),
            
            # Carousel Structures
            ContentPattern(
                pattern_id="carousel_listicle",
                category="carousel_structures",
                name="Value Listicle",
                description="Number-based carousel that delivers clear, scannable value",
                effectiveness_score=0.84,
                best_for=["education", "tips", "guides"],
                structure="Hook slide (What you'll learn) → 5-7 value slides → Summary → CTA",
                psychological_trigger="Completion Desire + Organized Learning"
            ),
            ContentPattern(
                pattern_id="carousel_before_after",
                category="carousel_structures",
                name="Before-After Transformation",
                description="Show the transformation from current state to desired state",
                effectiveness_score=0.86,
                best_for=["case studies", "testimonials", "product demos"],
                structure="Before state → Pain points → Transformation → After state → How → CTA",
                psychological_trigger="Aspiration + Proof"
            ),
            ContentPattern(
                pattern_id="carousel_story",
                category="carousel_structures",
                name="Story Arc Carousel",
                description="Tell a mini-story that builds to a conclusion",
                effectiveness_score=0.81,
                best_for=["brand stories", "case studies", "journey content"],
                structure="Setup → Challenge → Turning point → Resolution → Lesson → CTA",
                psychological_trigger="Narrative Engagement + Emotional Connection"
            ),
            
            # CTA Patterns
            ContentPattern(
                pattern_id="cta_dm_trigger",
                category="cta_psychology",
                name="DM Keyword Trigger",
                description="Ask users to DM a specific word for immediate engagement",
                effectiveness_score=0.89,
                best_for=["lead generation", "engagement", "qualification"],
                structure="Value statement → Simple action: 'DM [KEYWORD] for [BENEFIT]'",
                example="DM 'CHATBOT' for a free demo",
                psychological_trigger="Low Friction + Exclusivity"
            ),
            ContentPattern(
                pattern_id="cta_scarcity",
                category="cta_psychology",
                name="Scarcity CTA",
                description="Create urgency through limited availability",
                effectiveness_score=0.78,
                best_for=["launches", "offers", "events"],
                structure="Value + 'Limited [spots/time/offer]' + Clear next step",
                example="Only 10 onboarding spots left this month",
                psychological_trigger="FOMO + Urgency"
            ),
            ContentPattern(
                pattern_id="cta_social_proof",
                category="cta_psychology",
                name="Social Proof CTA",
                description="Leverage what others have done to encourage action",
                effectiveness_score=0.83,
                best_for=["trust building", "conversion", "testimonials"],
                structure="'Join [X others/companies] who...' + Action",
                example="Join 500+ real estate agents already using Nexovate",
                psychological_trigger="Social Validation + Safety"
            ),
            
            # Static Post Patterns
            ContentPattern(
                pattern_id="static_quote_card",
                category="static_posts",
                name="Quote Card Design",
                description="Clean, shareable quote with branded design",
                effectiveness_score=0.75,
                best_for=["thought leadership", "engagement", "shares"],
                structure="Bold quote → Attribution → Minimal branding → Caption with context",
                psychological_trigger="Wisdom Association + Shareability"
            ),
            ContentPattern(
                pattern_id="static_stat_highlight",
                category="static_posts",
                name="Statistic Highlight",
                description="Single impactful number with context",
                effectiveness_score=0.79,
                best_for=["awareness", "credibility", "education"],
                structure="Large number → Short context → Brand connection → CTA in caption",
                example="3 seconds - Average AI chatbot response time",
                psychological_trigger="Concreteness + Credibility"
            ),
            
            # Video Pacing Patterns
            ContentPattern(
                pattern_id="pacing_fast_cuts",
                category="video_pacing",
                name="Fast Cut Energy",
                description="Quick scene changes (1-2s each) for high energy content",
                effectiveness_score=0.82,
                best_for=["entertainment", "trends", "young audience"],
                structure="Scene every 1-2s, dynamic transitions, beat-synced if music",
                psychological_trigger="Dopamine Hits + Sustained Attention"
            ),
            ContentPattern(
                pattern_id="pacing_build",
                category="video_pacing",
                name="Slow Build Reveal",
                description="Gradually building tension to a satisfying reveal",
                effectiveness_score=0.77,
                best_for=["announcements", "storytelling", "demos"],
                structure="Tease (0-5s) → Build anticipation (5-15s) → Reveal (15-20s) → CTA",
                psychological_trigger="Anticipation + Payoff Satisfaction"
            ),
        ]
        
        for pattern in default_patterns:
            self.add_pattern(pattern)
        
        # Save after adding defaults
        self.save()
    
    def add_pattern(self, pattern: ContentPattern):
        """
        Add a new pattern to the engine.
        
        Args:
            pattern: ContentPattern to add
        """
        # Generate embedding from pattern description and context
        text_to_embed = f"{pattern.name} {pattern.description} {pattern.category} {' '.join(pattern.best_for)}"
        
        model = get_embedding_model()
        embedding = model.encode(text_to_embed)
        embedding = np.array([embedding]).astype('float32')
        
        # Add to FAISS index
        self.index.add(embedding)
        
        # Store pattern
        self.patterns.append(pattern)
    
    def find_patterns(self, query: str, k: int = 5) -> list[ContentPattern]:
        """
        Find the most relevant patterns for a given query.
        
        Args:
            query: Natural language description of what you're creating
            k: Number of patterns to return
        
        Returns:
            List of most relevant ContentPatterns
        """
        if not self.patterns:
            return []
        
        # Encode the query
        model = get_embedding_model()
        query_embedding = model.encode(query)
        query_embedding = np.array([query_embedding]).astype('float32')
        
        # Search FAISS index
        k = min(k, len(self.patterns))  # Don't request more than we have
        distances, indices = self.index.search(query_embedding, k)
        
        # Return matching patterns
        results = []
        for idx in indices[0]:
            if idx < len(self.patterns):
                results.append(self.patterns[idx])
        
        return results
    
    def get_patterns_by_category(self, category: str) -> list[ContentPattern]:
        """Get all patterns in a specific category"""
        return [p for p in self.patterns if p.category == category]
    
    def get_pattern_by_id(self, pattern_id: str) -> Optional[ContentPattern]:
        """Get a specific pattern by ID"""
        for pattern in self.patterns:
            if pattern.pattern_id == pattern_id:
                return pattern
        return None
    
    def save(self):
        """Save the FAISS index and patterns to disk"""
        index_file = self.index_path / "patterns.index"
        patterns_file = self.index_path / "patterns.json"
        
        # Save FAISS index
        faiss.write_index(self.index, str(index_file))
        
        # Save patterns as JSON
        patterns_data = [p.model_dump() for p in self.patterns]
        with open(patterns_file, 'w', encoding='utf-8') as f:
            json.dump(patterns_data, f, indent=2)
    
    def get_all_categories(self) -> list[str]:
        """Get list of all pattern categories"""
        return list(set(p.category for p in self.patterns))


# Singleton instance
_pattern_engine_instance: Optional[PatternEngine] = None


def get_pattern_engine(index_path: str = "./data/faiss_index") -> PatternEngine:
    """Get or create the PatternEngine singleton"""
    global _pattern_engine_instance
    if _pattern_engine_instance is None:
        _pattern_engine_instance = PatternEngine(index_path)
    return _pattern_engine_instance
