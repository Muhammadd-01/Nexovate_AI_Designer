"""
Intent Understanding Layer

This module parses natural language input from users and extracts
structured intent that other modules can work with.

It understands:
- Which platform the user wants (Instagram, Facebook, Twitter)
- What format they need (Reel, Post, Carousel, Story, Tweet)
- What service/product to promote
- What industry to target
- What the content goal is
"""
import re
from typing import Optional
from pydantic import BaseModel
from enum import Enum


class Platform(str, Enum):
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    TWITTER = "twitter"
    LINKEDIN = "linkedin"


class ContentFormat(str, Enum):
    REEL = "reel"
    POST = "post"
    CAROUSEL = "carousel"
    STORY = "story"
    TWEET = "tweet"
    THREAD = "thread"
    VIDEO = "video"


class ContentGoal(str, Enum):
    AWARENESS = "awareness"
    ENGAGEMENT = "engagement"
    LEAD_GENERATION = "lead_generation"
    CONVERSION = "conversion"
    EDUCATION = "education"
    BRAND_BUILDING = "brand_building"


class ExtractedIntent(BaseModel):
    """Structured intent extracted from user input"""
    # Core intent
    platform: Platform
    format_type: ContentFormat
    content_goal: ContentGoal
    
    # Context
    service: Optional[str] = None
    industry: Optional[str] = None
    audience: Optional[str] = None
    
    # Auto-decisions (system recommendations)
    recommended_duration: Optional[str] = None
    recommended_hook_type: Optional[str] = None
    recommended_cta_intensity: str = "medium"
    
    # Original input
    original_query: str
    
    # Confidence
    extraction_confidence: float = 0.0


class IntentLayer:
    """
    The Intent Understanding Layer
    
    This module is the first to process user input. It extracts structured
    information that tells the rest of the system exactly what to create.
    
    Example Input: "Create an Instagram reel for AI chatbot for real estate"
    
    Extracted:
    - Platform: Instagram
    - Format: Reel
    - Service: AI Chatbot
    - Industry: Real Estate
    - Goal: Service Promotion (inferred)
    """
    
    def __init__(self, llm_client=None):
        """
        Initialize the Intent Layer.
        
        Args:
            llm_client: Optional LLM client for advanced extraction
                       If None, uses rule-based extraction
        """
        self.llm = llm_client
        
        # Rule-based extraction patterns
        self._platform_patterns = {
            Platform.INSTAGRAM: [r'\binstagram\b', r'\binsta\b', r'\big\b', r'\breel\b', r'\bcarousel\b', r'\bstory\b'],
            Platform.FACEBOOK: [r'\bfacebook\b', r'\bfb\b'],
            Platform.TWITTER: [r'\btwitter\b', r'\btweet\b', r'\bx\b', r'\bthread\b'],
            Platform.LINKEDIN: [r'\blinkedin\b'],
        }
        
        self._format_patterns = {
            ContentFormat.REEL: [r'\breel\b', r'\breels\b', r'\bshort video\b'],
            ContentFormat.POST: [r'\bpost\b', r'\bimage\b', r'\bphoto\b', r'\bstatic\b'],
            ContentFormat.CAROUSEL: [r'\bcarousel\b', r'\bslides?\b', r'\bswipe\b'],
            ContentFormat.STORY: [r'\bstory\b', r'\bstories\b'],
            ContentFormat.TWEET: [r'\btweet\b'],
            ContentFormat.THREAD: [r'\bthread\b'],
            ContentFormat.VIDEO: [r'\bvideo\b', r'\bclip\b'],
        }
        
        self._goal_patterns = {
            ContentGoal.AWARENESS: [r'\bawareness\b', r'\bintroduce\b', r'\bannounce\b'],
            ContentGoal.ENGAGEMENT: [r'\bengagement\b', r'\bengage\b', r'\binteract\b'],
            ContentGoal.LEAD_GENERATION: [r'\blead\b', r'\bleads\b', r'\bgenerat\b', r'\bcapture\b'],
            ContentGoal.CONVERSION: [r'\bconver\b', r'\bsale\b', r'\bbuy\b', r'\bpurchase\b'],
            ContentGoal.EDUCATION: [r'\beducat\b', r'\bteach\b', r'\bexplain\b', r'\bhow to\b', r'\btips?\b'],
            ContentGoal.BRAND_BUILDING: [r'\bbrand\b', r'\bposition\b', r'\bauthority\b'],
        }
        
        # Industry keywords
        self._industry_keywords = {
            'Real Estate': ['real estate', 'property', 'realtor', 'agent', 'house', 'home', 'listing'],
            'Healthcare': ['healthcare', 'medical', 'health', 'doctor', 'patient', 'clinic', 'hospital'],
            'E-commerce': ['ecommerce', 'e-commerce', 'online store', 'shop', 'retail', 'product'],
            'Finance': ['finance', 'financial', 'bank', 'insurance', 'investment', 'wealth'],
            'Education': ['education', 'school', 'university', 'learning', 'course', 'training'],
        }
        
        # Service keywords
        self._service_keywords = {
            'AI Chatbot': ['chatbot', 'chat bot', 'ai chat', 'virtual assistant', 'conversation ai'],
            'AI Automation': ['automation', 'automate', 'workflow', 'process automation'],
            'AI Analytics': ['analytics', 'analysis', 'insights', 'data', 'reporting'],
        }
    
    def extract(self, user_input: str) -> ExtractedIntent:
        """
        Extract structured intent from natural language input.
        
        Args:
            user_input: Natural language request from user
        
        Returns:
            ExtractedIntent with all extracted information
        """
        input_lower = user_input.lower()
        confidence_factors = []
        
        # Extract platform
        platform, platform_conf = self._extract_with_confidence(
            input_lower, 
            self._platform_patterns, 
            Platform.INSTAGRAM  # Default
        )
        confidence_factors.append(platform_conf)
        
        # Extract format
        format_type, format_conf = self._extract_format(input_lower, platform)
        confidence_factors.append(format_conf)
        
        # Extract goal
        goal, goal_conf = self._extract_with_confidence(
            input_lower,
            self._goal_patterns,
            self._infer_goal(format_type)  # Infer from format if not explicit
        )
        confidence_factors.append(goal_conf)
        
        # Extract industry
        industry = self._extract_keyword(input_lower, self._industry_keywords)
        if industry:
            confidence_factors.append(0.9)
        
        # Extract service
        service = self._extract_keyword(input_lower, self._service_keywords)
        if service:
            confidence_factors.append(0.9)
        
        # Auto-decisions based on extracted info
        duration = self._recommend_duration(format_type, goal)
        hook_type = self._recommend_hook(goal, industry)
        cta_intensity = self._recommend_cta_intensity(goal)
        
        # Calculate overall confidence
        overall_confidence = sum(confidence_factors) / len(confidence_factors) if confidence_factors else 0.5
        
        return ExtractedIntent(
            platform=platform,
            format_type=format_type,
            content_goal=goal,
            service=service,
            industry=industry,
            audience=self._infer_audience(industry),
            recommended_duration=duration,
            recommended_hook_type=hook_type,
            recommended_cta_intensity=cta_intensity,
            original_query=user_input,
            extraction_confidence=overall_confidence
        )
    
    def _extract_with_confidence(self, text: str, patterns: dict, default) -> tuple:
        """Extract a value using pattern matching with confidence score"""
        for value, pattern_list in patterns.items():
            for pattern in pattern_list:
                if re.search(pattern, text, re.IGNORECASE):
                    return value, 0.95
        return default, 0.5  # Default with lower confidence
    
    def _extract_format(self, text: str, platform: Platform) -> tuple:
        """Extract format with platform-aware defaults"""
        for format_type, patterns in self._format_patterns.items():
            for pattern in patterns:
                if re.search(pattern, text, re.IGNORECASE):
                    return format_type, 0.95
        
        # Platform-based defaults
        if platform == Platform.TWITTER:
            return ContentFormat.TWEET, 0.6
        elif platform == Platform.INSTAGRAM:
            # Try to infer from other context
            if 'video' in text:
                return ContentFormat.REEL, 0.7
            return ContentFormat.POST, 0.6
        else:
            return ContentFormat.POST, 0.5
    
    def _extract_keyword(self, text: str, keyword_dict: dict) -> Optional[str]:
        """Extract a category based on keyword matching"""
        for category, keywords in keyword_dict.items():
            for keyword in keywords:
                if keyword in text:
                    return category
        return None
    
    def _infer_goal(self, format_type: ContentFormat) -> ContentGoal:
        """Infer content goal from format type"""
        format_goal_map = {
            ContentFormat.REEL: ContentGoal.AWARENESS,
            ContentFormat.POST: ContentGoal.ENGAGEMENT,
            ContentFormat.CAROUSEL: ContentGoal.EDUCATION,
            ContentFormat.STORY: ContentGoal.ENGAGEMENT,
            ContentFormat.TWEET: ContentGoal.AWARENESS,
            ContentFormat.THREAD: ContentGoal.EDUCATION,
            ContentFormat.VIDEO: ContentGoal.AWARENESS,
        }
        return format_goal_map.get(format_type, ContentGoal.AWARENESS)
    
    def _infer_audience(self, industry: Optional[str]) -> Optional[str]:
        """Infer target audience from industry"""
        if not industry:
            return None
        
        audience_map = {
            'Real Estate': 'Real estate agents and property managers',
            'Healthcare': 'Healthcare providers and administrators',
            'E-commerce': 'Online business owners and retailers',
            'Finance': 'Financial advisors and institutions',
            'Education': 'Educators and institution administrators',
        }
        return audience_map.get(industry)
    
    def _recommend_duration(self, format_type: ContentFormat, goal: ContentGoal) -> Optional[str]:
        """Recommend content duration based on format and goal"""
        if format_type == ContentFormat.REEL:
            if goal == ContentGoal.EDUCATION:
                return "30-60 seconds"
            elif goal == ContentGoal.AWARENESS:
                return "15-30 seconds"
            else:
                return "20-30 seconds"
        elif format_type == ContentFormat.STORY:
            return "15 seconds"
        elif format_type == ContentFormat.VIDEO:
            return "60-90 seconds"
        return None
    
    def _recommend_hook(self, goal: ContentGoal, industry: Optional[str]) -> str:
        """Recommend hook type based on goal and industry"""
        if goal == ContentGoal.CONVERSION or goal == ContentGoal.LEAD_GENERATION:
            return "problem_agitate"
        elif goal == ContentGoal.EDUCATION:
            return "curiosity_gap"
        elif goal == ContentGoal.AWARENESS:
            return "shock_stat" if industry else "question"
        else:
            return "question"
    
    def _recommend_cta_intensity(self, goal: ContentGoal) -> str:
        """Recommend CTA intensity based on content goal"""
        if goal in [ContentGoal.CONVERSION, ContentGoal.LEAD_GENERATION]:
            return "strong"
        elif goal in [ContentGoal.AWARENESS, ContentGoal.BRAND_BUILDING]:
            return "soft"
        else:
            return "medium"


# Singleton instance
_intent_layer_instance: Optional[IntentLayer] = None


def get_intent_layer(llm_client=None) -> IntentLayer:
    """Get or create the IntentLayer singleton"""
    global _intent_layer_instance
    if _intent_layer_instance is None:
        _intent_layer_instance = IntentLayer(llm_client)
    return _intent_layer_instance
