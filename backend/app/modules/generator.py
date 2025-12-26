"""
Multi-Platform Content Generator

This module takes processed intent and patterns to generate
platform-specific content with full specifications.

It produces:
- Visual layout descriptions
- Scene breakdowns (for video)
- Captions optimized per platform
- CTAs with psychological triggers
- Hashtag strategies
- Brand-validated output
"""
from typing import Optional
from pydantic import BaseModel
from .intent_layer import ExtractedIntent, Platform, ContentFormat, ContentGoal
from .brand_brain import BrandBrain, get_brand_brain
from .pattern_engine import PatternEngine, ContentPattern, get_pattern_engine


class SceneBreakdown(BaseModel):
    """A single scene in a video breakdown"""
    scene_number: int
    time_range: str
    visual_description: str
    text_overlay: Optional[str] = None
    audio_suggestion: Optional[str] = None
    purpose: str


class VisualLayout(BaseModel):
    """Visual layout specification"""
    aspect_ratio: str
    duration: Optional[str] = None
    scenes: Optional[list[SceneBreakdown]] = None
    layout_description: Optional[str] = None
    color_palette: list[str]
    typography: dict


class GeneratedContent(BaseModel):
    """Complete generated content package"""
    # Metadata
    platform: str
    format_type: str
    
    # Visual
    visual_layout: VisualLayout
    
    # Copy
    caption: str
    cta: str
    hashtags: list[str]
    
    # Psychology
    psychological_trigger: str
    patterns_used: list[str]
    
    # Validation
    brand_compliance: dict
    
    # Improvement hints
    improvement_suggestions: list[str]


class ContentGenerator:
    """
    The Multi-Platform Content Generator
    
    This is the core generation engine. It combines:
    - Intent understanding (what to create)
    - Brand rules (how it must look/sound)
    - Patterns (effective structures)
    
    To produce complete, platform-ready content packages.
    """
    
    def __init__(self, 
                 brand_brain: Optional[BrandBrain] = None,
                 pattern_engine: Optional[PatternEngine] = None,
                 llm_client=None):
        """
        Initialize the generator.
        
        Args:
            brand_brain: Brand validation module
            pattern_engine: Pattern matching module
            llm_client: Optional LLM for enhanced generation
        """
        self.brand = brand_brain or get_brand_brain()
        self.patterns = pattern_engine or get_pattern_engine()
        self.llm = llm_client
        
        # Platform specifications
        self._platform_specs = {
            Platform.INSTAGRAM: {
                'caption_max': 2200,
                'hashtag_max': 30,
                'reel_aspect': '9:16',
                'post_aspect': '1:1',
                'carousel_max': 10,
            },
            Platform.FACEBOOK: {
                'caption_max': 63206,
                'hashtag_max': 10,
                'video_aspect': '16:9',
                'post_aspect': '1:1',
            },
            Platform.TWITTER: {
                'caption_max': 280,
                'hashtag_max': 5,
                'image_aspect': '16:9',
            },
        }
    
    def generate(self, intent: ExtractedIntent) -> GeneratedContent:
        """
        Generate complete content from extracted intent.
        
        Args:
            intent: Structured intent from Intent Layer
        
        Returns:
            GeneratedContent with full specifications
        """
        # Find relevant patterns
        query = f"{intent.format_type.value} for {intent.service or 'service'} in {intent.industry or 'business'}"
        matched_patterns = self.patterns.find_patterns(query, k=3)
        
        # Get brand context
        brand_info = self.brand.get_brand_info()
        visual_rules = self.brand.get_visual_guidelines()
        tone_rules = self.brand.get_tone_guidance()
        
        # Get industry-specific context
        industry_context = None
        if intent.industry:
            industry_context = self.brand.get_industry_context(intent.industry)
        
        # Get service-specific context
        service_context = None
        if intent.service:
            service_context = self.brand.get_service_context(intent.service)
        
        # Generate content based on format
        if intent.format_type in [ContentFormat.REEL, ContentFormat.VIDEO]:
            visual_layout = self._generate_video_layout(intent, matched_patterns, visual_rules)
        elif intent.format_type == ContentFormat.CAROUSEL:
            visual_layout = self._generate_carousel_layout(intent, matched_patterns, visual_rules)
        else:
            visual_layout = self._generate_static_layout(intent, matched_patterns, visual_rules)
        
        # Generate caption
        caption = self._generate_caption(intent, matched_patterns, industry_context, service_context)
        
        # Generate CTA
        cta = self._generate_cta(intent, matched_patterns)
        
        # Generate hashtags
        hashtags = self._generate_hashtags(intent)
        
        # Determine psychological trigger
        trigger = self._determine_trigger(matched_patterns, intent.content_goal)
        
        # Compile content for validation
        content_package = {
            'caption': caption,
            'cta': cta,
            'visual_description': visual_layout.layout_description or '',
            'colors': visual_layout.color_palette,
        }
        
        # Validate against brand
        validation = self.brand.validate(content_package)
        
        # Generate improvement suggestions
        suggestions = self._generate_suggestions(intent, validation, matched_patterns)
        
        return GeneratedContent(
            platform=intent.platform.value,
            format_type=intent.format_type.value,
            visual_layout=visual_layout,
            caption=caption,
            cta=cta,
            hashtags=hashtags,
            psychological_trigger=trigger,
            patterns_used=[p.name for p in matched_patterns],
            brand_compliance={
                'is_valid': validation.is_valid,
                'score': validation.overall_score,
                'violations': validation.violations,
            },
            improvement_suggestions=suggestions
        )
    
    def _generate_video_layout(self, intent: ExtractedIntent, patterns: list, visual_rules: dict) -> VisualLayout:
        """Generate video/reel layout with scene breakdown"""
        
        # Determine hook type from patterns or intent
        hook_pattern = next((p for p in patterns if 'hook' in p.category), None)
        hook_type = hook_pattern.name if hook_pattern else "Question Hook"
        
        # Get duration
        duration = intent.recommended_duration or "20-30 seconds"
        
        # Build scenes based on Problem-Agitate-Solution structure
        scenes = [
            SceneBreakdown(
                scene_number=1,
                time_range="0-3s",
                visual_description=f"Dark screen with {visual_rules.get('primary_colors', {}).get('electric_cyan', '#00B4D8')} glowing text appearing letter by letter",
                text_overlay=self._generate_hook_text(intent, hook_type),
                audio_suggestion="Subtle tech ambient sound, soft bass",
                purpose="Hook - Grab Attention"
            ),
            SceneBreakdown(
                scene_number=2,
                time_range="3-8s",
                visual_description=f"Split screen or transition showing the problem in action. Use {visual_rules.get('primary_colors', {}).get('deep_black', '#0A0A0A')} background with subtle red tints to indicate frustration",
                text_overlay=self._generate_agitate_text(intent),
                audio_suggestion="Tension building, slight increase in tempo",
                purpose="Agitate - Highlight Pain Point"
            ),
            SceneBreakdown(
                scene_number=3,
                time_range="8-15s",
                visual_description=f"Transformation reveal - show the solution with {visual_rules.get('primary_colors', {}).get('electric_cyan', '#00B4D8')} glow effects. Modern UI mockup or abstract AI visualization",
                text_overlay=self._generate_solution_text(intent),
                audio_suggestion="Uplifting transition, resolution feel",
                purpose="Solution - Present the Answer"
            ),
            SceneBreakdown(
                scene_number=4,
                time_range="15-20s",
                visual_description=f"Nexovate branded end screen. Logo on gradient background ({visual_rules.get('gradients', {}).get('primary', 'dark gradient')}), contact info, clear CTA",
                text_overlay="Ready to transform your business?",
                audio_suggestion="Signature brand sound/outro",
                purpose="CTA - Drive Action"
            )
        ]
        
        return VisualLayout(
            aspect_ratio="9:16",
            duration=duration,
            scenes=scenes,
            layout_description="Fast-paced Problem-Agitate-Solution structure with tech aesthetics",
            color_palette=[
                visual_rules.get('primary_colors', {}).get('deep_black', '#0A0A0A'),
                visual_rules.get('primary_colors', {}).get('navy_blue', '#1E3A5F'),
                visual_rules.get('primary_colors', {}).get('electric_cyan', '#00B4D8'),
            ],
            typography={
                'heading': visual_rules.get('typography', {}).get('headings', ['Inter Bold'])[0],
                'body': visual_rules.get('typography', {}).get('body', ['Inter Regular'])[0]
            }
        )
    
    def _generate_carousel_layout(self, intent: ExtractedIntent, patterns: list, visual_rules: dict) -> VisualLayout:
        """Generate carousel layout"""
        
        # Find carousel pattern
        carousel_pattern = next((p for p in patterns if 'carousel' in p.category), None)
        structure = carousel_pattern.structure if carousel_pattern else "Hook → Value slides → CTA"
        
        return VisualLayout(
            aspect_ratio="1:1",
            layout_description=f"Carousel structure: {structure}. Each slide should have minimal text, bold headline, supporting visual. Maintain consistent brand colors and typography across all slides.",
            color_palette=[
                visual_rules.get('primary_colors', {}).get('deep_black', '#0A0A0A'),
                visual_rules.get('accent_colors', {}).get('light_cyan', '#90E0EF'),
                visual_rules.get('accent_colors', {}).get('pure_white', '#FFFFFF'),
            ],
            typography={
                'heading': visual_rules.get('typography', {}).get('headings', ['Inter Bold'])[0],
                'body': visual_rules.get('typography', {}).get('body', ['Inter Regular'])[0]
            }
        )
    
    def _generate_static_layout(self, intent: ExtractedIntent, patterns: list, visual_rules: dict) -> VisualLayout:
        """Generate static post layout"""
        
        return VisualLayout(
            aspect_ratio="1:1",
            layout_description=f"Clean minimal design. Bold headline centered or left-aligned. Subtle gradient background. Nexovate branding in corner. Visual element (abstract AI graphic or icon) to support message.",
            color_palette=[
                visual_rules.get('primary_colors', {}).get('navy_blue', '#1E3A5F'),
                visual_rules.get('primary_colors', {}).get('electric_cyan', '#00B4D8'),
                visual_rules.get('accent_colors', {}).get('pure_white', '#FFFFFF'),
            ],
            typography={
                'heading': visual_rules.get('typography', {}).get('headings', ['Inter Bold'])[0],
                'body': visual_rules.get('typography', {}).get('body', ['Inter Regular'])[0]
            }
        )
    
    def _generate_hook_text(self, intent: ExtractedIntent, hook_type: str) -> str:
        """Generate hook text based on intent and hook type"""
        industry = intent.industry or "your business"
        service = intent.service or "AI"
        
        hooks = {
            "Question Hook": f"Still handling {industry.lower()} leads manually?",
            "Countdown Urgency": "3 ways AI is transforming businesses:",
            "Shocking Statistic": "70% of leads go to the first responder.",
            "Problem-Agitate-Solution": f"Losing {industry.lower()} deals to slow responses?",
        }
        return hooks.get(hook_type, f"Ready to transform your {industry.lower()}?")
    
    def _generate_agitate_text(self, intent: ExtractedIntent) -> str:
        """Generate agitation text"""
        industry = intent.industry or "business"
        
        if industry == "Real Estate":
            return "Every minute of delay = another lost showing. Your competitors respond instantly."
        elif industry == "Healthcare":
            return "Patients wait. Staff burns out. Quality suffers."
        elif industry == "E-commerce":
            return "Cart abandoned. Customer gone. Revenue lost."
        else:
            return "Speed wins. Delays cost. Every second matters."
    
    def _generate_solution_text(self, intent: ExtractedIntent) -> str:
        """Generate solution text"""
        service = intent.service or "AI"
        
        if service == "AI Chatbot":
            return "Nexovate AI responds in 3 seconds. 24/7. Never misses a lead."
        elif service == "AI Automation":
            return "Nexovate automates your workflow. Zero errors. Maximum efficiency."
        elif service == "AI Analytics":
            return "Nexovate turns data into decisions. Insights in real-time."
        else:
            return "Nexovate AI: Intelligence that works as hard as you do."
    
    def _generate_caption(self, intent: ExtractedIntent, patterns: list, industry_ctx: dict, service_ctx: dict) -> str:
        """Generate platform-optimized caption"""
        
        industry = intent.industry or "your business"
        service = intent.service or "AI solutions"
        
        # Get pain points if available
        pain_points = industry_ctx.get('pain_points', ['efficiency', 'automation', 'growth']) if industry_ctx else []
        
        # Get service features if available
        features = service_ctx.get('key_features', ['24/7 availability', 'instant responses', 'automation']) if service_ctx else []
        
        # Build caption structure
        if intent.platform == Platform.TWITTER:
            # Short caption for Twitter
            caption = f"Transform your {industry.lower()} with {service}.\n\n"
            caption += "→ " + "\n→ ".join(features[:2])
            caption += f"\n\nThe future is here. Are you ready?"
        else:
            # Longer caption for Instagram/Facebook
            caption = f"Stop losing deals to slow responses. 🚀\n\n"
            caption += f"In {industry.lower()}, speed wins. While you're busy, your AI assistant:\n\n"
            caption += "".join([f"→ {feature.capitalize()}\n" for feature in features[:4]])
            caption += f"\nReady to 10x your efficiency?\n\n"
            caption += "Click the link in bio for a free demo 👆"
        
        return caption
    
    def _generate_cta(self, intent: ExtractedIntent, patterns: list) -> str:
        """Generate CTA based on intent and patterns"""
        
        # Find CTA pattern
        cta_pattern = next((p for p in patterns if 'cta' in p.category), None)
        
        intensity = intent.recommended_cta_intensity
        ctas = self.brand.get_cta_templates(intensity)
        
        if intent.content_goal == ContentGoal.LEAD_GENERATION:
            keyword = intent.industry[:4].upper() if intent.industry else "AI"
            return f"DM '{keyword}' for a free consultation"
        elif intent.content_goal == ContentGoal.CONVERSION:
            return ctas[2] if len(ctas) > 2 else "Start your AI journey today"
        else:
            return ctas[0] if ctas else "Learn more at the link in bio"
    
    def _generate_hashtags(self, intent: ExtractedIntent) -> list[str]:
        """Generate platform-optimized hashtags"""
        
        hashtag_rules = self.brand.get_hashtag_rules(intent.platform.value)
        max_tags = hashtag_rules.get('max_count', 10)
        
        hashtags = list(hashtag_rules.get('always_include', ['#Nexovate']))
        
        # Add category tags
        category_tags = hashtag_rules.get('category_tags', {})
        hashtags.extend(category_tags.get('ai', [])[:2])
        hashtags.extend(category_tags.get('business', [])[:2])
        
        # Add industry-specific tags
        if intent.industry:
            industry_tags = [f"#{intent.industry.replace(' ', '')}AI", f"#{intent.industry.replace(' ', '')}Tech"]
            hashtags.extend(industry_tags)
        
        # Limit to max
        return hashtags[:max_tags]
    
    def _determine_trigger(self, patterns: list, goal: ContentGoal) -> str:
        """Determine the psychological trigger being used"""
        
        trigger_parts = []
        
        for pattern in patterns:
            if pattern.psychological_trigger:
                trigger_parts.append(pattern.psychological_trigger)
        
        if trigger_parts:
            return " + ".join(trigger_parts[:2])
        
        # Default triggers based on goal
        default_triggers = {
            ContentGoal.LEAD_GENERATION: "Pain Point + Low Friction CTA",
            ContentGoal.CONVERSION: "FOMO + Social Proof",
            ContentGoal.AWARENESS: "Curiosity + Aspiration",
            ContentGoal.EDUCATION: "Value + Authority",
            ContentGoal.ENGAGEMENT: "Question + Relatability",
        }
        return default_triggers.get(goal, "Value Proposition")
    
    def _generate_suggestions(self, intent: ExtractedIntent, validation, patterns: list) -> list[str]:
        """Generate improvement suggestions"""
        
        suggestions = []
        
        # Add validation-based suggestions
        suggestions.extend(validation.suggestions)
        
        # Add pattern-based suggestions
        if not any('dm' in p.name.lower() for p in patterns):
            suggestions.append("Consider adding a DM CTA (e.g., 'DM KEYWORD') for higher engagement")
        
        # Add platform-specific suggestions
        if intent.platform == Platform.INSTAGRAM and intent.format_type == ContentFormat.REEL:
            suggestions.append("Add trending audio or original voice-over for better reach")
            suggestions.append("End with a loop-back to the first frame for rewatch value")
        
        # Add A/B testing suggestions
        suggestions.append(f"A/B test hook variations: try countdown vs question hook")
        
        return suggestions[:5]  # Limit suggestions


# Singleton instance
_generator_instance: Optional[ContentGenerator] = None


def get_content_generator() -> ContentGenerator:
    """Get or create the ContentGenerator singleton"""
    global _generator_instance
    if _generator_instance is None:
        _generator_instance = ContentGenerator()
    return _generator_instance
