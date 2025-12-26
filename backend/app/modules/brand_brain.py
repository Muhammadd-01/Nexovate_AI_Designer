"""
Nexovate Brand Brain Module

The guardian of brand consistency. Every piece of content must pass through
this module for validation before being output to the user.

This module:
- Loads and caches brand rules
- Validates content against tone, visual, and content rules
- Returns detailed compliance reports
- Suggests corrections for non-compliant content
"""
import json
from pathlib import Path
from typing import Optional
from pydantic import BaseModel
import re


class BrandValidationResult(BaseModel):
    """Result of brand validation check"""
    is_valid: bool
    overall_score: float  # 0.0 to 1.0
    tone_valid: bool
    tone_score: float
    visual_valid: bool
    visual_score: float
    content_valid: bool
    content_score: float
    violations: list[str]
    suggestions: list[str]


class BrandBrain:
    """
    The Nexovate Brand Guardian
    
    This module ensures all generated content aligns with Nexovate's brand identity.
    Think of it as a quality control gate that catches off-brand content before
    it reaches the user.
    """
    
    def __init__(self, rules_path: str = "./data/brand_rules.json"):
        """
        Initialize the Brand Brain with rules from JSON file.
        
        Args:
            rules_path: Path to the brand_rules.json file
        """
        self.rules_path = Path(rules_path)
        self.rules = self._load_rules()
        
        # Pre-compile patterns for efficiency
        self._compile_patterns()
    
    def _load_rules(self) -> dict:
        """Load brand rules from JSON file"""
        if not self.rules_path.exists():
            # Return default rules if file doesn't exist
            return self._get_default_rules()
        
        with open(self.rules_path, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def _get_default_rules(self) -> dict:
        """Return minimal default rules"""
        return {
            "brand_identity": {"name": "Nexovate"},
            "tone_rules": {"avoid_tones": []},
            "visual_rules": {"forbidden_colors": []},
            "forbidden_content": []
        }
    
    def _compile_patterns(self):
        """Pre-compile regex patterns for faster validation"""
        # Patterns for detecting unprofessional language
        self.casual_patterns = [
            r'\b(hey|yo|sup|gonna|wanna|gotta|kinda|sorta)\b',
            r'!!+',  # Multiple exclamation marks
            r'\?\?+',  # Multiple question marks
            r'(?:lol|lmao|rofl|omg)\b',
        ]
        self.casual_regex = re.compile('|'.join(self.casual_patterns), re.IGNORECASE)
        
        # Patterns for overly salesy language
        self.salesy_patterns = [
            r'\b(crazy|insane|unbelievable|mind-?blowing)\b',
            r'(?:buy now|limited time|act fast|don\'t miss)',
            r'(?:\$+|free\s*\$)',
        ]
        self.salesy_regex = re.compile('|'.join(self.salesy_patterns), re.IGNORECASE)
    
    def validate(self, content: dict) -> BrandValidationResult:
        """
        Validate content against all brand rules.
        
        Args:
            content: Dictionary containing the generated content
                    Expected keys: caption, visual_description, colors, cta, hashtags
        
        Returns:
            BrandValidationResult with detailed compliance information
        """
        violations = []
        suggestions = []
        
        # Validate tone
        tone_result = self._validate_tone(content.get('caption', ''))
        if not tone_result['valid']:
            violations.extend(tone_result['violations'])
            suggestions.extend(tone_result['suggestions'])
        
        # Validate visual elements
        visual_result = self._validate_visuals(content)
        if not visual_result['valid']:
            violations.extend(visual_result['violations'])
            suggestions.extend(visual_result['suggestions'])
        
        # Validate content restrictions
        content_result = self._validate_content_restrictions(content)
        if not content_result['valid']:
            violations.extend(content_result['violations'])
            suggestions.extend(content_result['suggestions'])
        
        # Calculate overall score
        scores = [tone_result['score'], visual_result['score'], content_result['score']]
        overall_score = sum(scores) / len(scores)
        
        return BrandValidationResult(
            is_valid=len(violations) == 0,
            overall_score=overall_score,
            tone_valid=tone_result['valid'],
            tone_score=tone_result['score'],
            visual_valid=visual_result['valid'],
            visual_score=visual_result['score'],
            content_valid=content_result['valid'],
            content_score=content_result['score'],
            violations=violations,
            suggestions=suggestions
        )
    
    def _validate_tone(self, text: str) -> dict:
        """Validate text against tone rules"""
        violations = []
        suggestions = []
        score = 1.0
        
        if not text:
            return {'valid': True, 'score': 1.0, 'violations': [], 'suggestions': []}
        
        # Check for casual language
        casual_matches = self.casual_regex.findall(text)
        if casual_matches:
            violations.append(f"Casual language detected: {', '.join(set(casual_matches))}")
            suggestions.append("Use professional, tech-forward language instead")
            score -= 0.2
        
        # Check for overly salesy language
        salesy_matches = self.salesy_regex.findall(text)
        if salesy_matches:
            violations.append(f"Overly salesy language detected")
            suggestions.append("Focus on value and benefits, not hype")
            score -= 0.2
        
        # Check for ALL CAPS (except hashtags and acronyms)
        words = text.split()
        caps_words = [w for w in words if w.isupper() and len(w) > 3 and not w.startswith('#')]
        if len(caps_words) > 2:
            violations.append("Excessive use of ALL CAPS")
            suggestions.append("Use title case or sentence case for emphasis")
            score -= 0.15
        
        # Check minimum professionalism indicators
        professional_indicators = ['transform', 'elevate', 'intelligent', 'innovative', 
                                   'efficient', 'seamless', 'powerful', 'precision']
        has_professional_tone = any(ind in text.lower() for ind in professional_indicators)
        if has_professional_tone:
            score = min(1.0, score + 0.1)
        
        return {
            'valid': len(violations) == 0,
            'score': max(0.0, score),
            'violations': violations,
            'suggestions': suggestions
        }
    
    def _validate_visuals(self, content: dict) -> dict:
        """Validate visual elements against brand guidelines"""
        violations = []
        suggestions = []
        score = 1.0
        
        # Check colors if provided
        colors = content.get('colors', [])
        forbidden = self.rules.get('visual_rules', {}).get('forbidden_colors', [])
        
        for color in colors:
            color_lower = color.lower()
            if any(fc.lower() in color_lower for fc in forbidden):
                violations.append(f"Forbidden color detected: {color}")
                suggestions.append(f"Use brand colors: #0A0A0A, #1E3A5F, #00B4D8, #90E0EF, #FFFFFF")
                score -= 0.25
        
        # Check visual description for forbidden imagery
        visual_desc = content.get('visual_description', '').lower()
        forbidden_imagery = self.rules.get('visual_rules', {}).get('forbidden_imagery', [])
        
        for forbidden_img in forbidden_imagery:
            if forbidden_img.lower() in visual_desc:
                violations.append(f"Forbidden imagery style: {forbidden_img}")
                suggestions.append("Use clean, minimal tech aesthetics instead")
                score -= 0.2
        
        return {
            'valid': len(violations) == 0,
            'score': max(0.0, score),
            'violations': violations,
            'suggestions': suggestions
        }
    
    def _validate_content_restrictions(self, content: dict) -> dict:
        """Check content against forbidden topics and restrictions"""
        violations = []
        suggestions = []
        score = 1.0
        
        # Combine all text content for checking
        all_text = ' '.join([
            content.get('caption', ''),
            content.get('cta', ''),
            content.get('visual_description', '')
        ]).lower()
        
        # Check forbidden content
        forbidden = self.rules.get('forbidden_content', [])
        for forbidden_item in forbidden:
            # Simple keyword check (can be enhanced with NLP)
            keywords = forbidden_item.lower().split()
            if all(kw in all_text for kw in keywords[:2]):  # Check first 2 keywords
                violations.append(f"Potentially forbidden content: {forbidden_item}")
                suggestions.append("Remove or rephrase this content")
                score -= 0.3
        
        return {
            'valid': len(violations) == 0,
            'score': max(0.0, score),
            'violations': violations,
            'suggestions': suggestions
        }
    
    def get_brand_info(self) -> dict:
        """Return brand identity information for display or generation context"""
        return self.rules.get('brand_identity', {})
    
    def get_tone_guidance(self) -> dict:
        """Return tone guidelines for content generation"""
        return self.rules.get('tone_rules', {})
    
    def get_visual_guidelines(self) -> dict:
        """Return visual guidelines for asset creation"""
        return self.rules.get('visual_rules', {})
    
    def get_industry_context(self, industry: str) -> Optional[dict]:
        """Get industry-specific messaging context"""
        industries = self.rules.get('target_industries', [])
        for ind in industries:
            if ind.get('name', '').lower() == industry.lower():
                return ind
        return None
    
    def get_service_context(self, service: str) -> Optional[dict]:
        """Get service-specific context for messaging"""
        services = self.rules.get('services', [])
        for svc in services:
            if service.lower() in svc.get('name', '').lower():
                return svc
        return None
    
    def get_hashtag_rules(self, platform: str) -> dict:
        """Get hashtag rules for a specific platform"""
        rules = self.rules.get('hashtag_rules', {})
        return {
            'always_include': rules.get('always_include', []),
            'category_tags': rules.get('category_tags', {}),
            'max_count': rules.get('max_hashtags', {}).get(platform.lower(), 10)
        }
    
    def get_cta_templates(self, intensity: str = 'medium') -> list[str]:
        """Get CTA templates by intensity level"""
        templates = self.rules.get('cta_templates', {})
        return templates.get(intensity, templates.get('medium', []))


# Singleton instance for easy access
_brand_brain_instance: Optional[BrandBrain] = None


def get_brand_brain(rules_path: str = "./data/brand_rules.json") -> BrandBrain:
    """Get or create the BrandBrain singleton"""
    global _brand_brain_instance
    if _brand_brain_instance is None:
        _brand_brain_instance = BrandBrain(rules_path)
    return _brand_brain_instance
