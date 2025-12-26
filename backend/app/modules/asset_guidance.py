"""
Asset Creation Guidance Module

This module provides specifications and prompts for creating
the actual visual assets using free tools:
- Stable Diffusion prompts for image generation
- Figma-ready layout specifications
- Video creation guidelines for DaVinci Resolve
"""
from typing import Optional
from pydantic import BaseModel
from .generator import VisualLayout, SceneBreakdown


class StableDiffusionPrompt(BaseModel):
    """Stable Diffusion prompt specification"""
    positive: str
    negative: str
    recommended_model: str
    steps: int
    cfg_scale: float
    sampler: str
    size: str


class FigmaSpec(BaseModel):
    """Figma layout specification"""
    canvas_size: str
    layers: list[dict]


class VideoGuidelines(BaseModel):
    """Video creation guidelines"""
    tool: str
    export_settings: dict
    scene_tips: list[str]


class AssetGuidance(BaseModel):
    """Complete asset creation guidance"""
    image_prompts: list[StableDiffusionPrompt]
    figma_spec: Optional[FigmaSpec] = None
    video_guidelines: Optional[VideoGuidelines] = None


class AssetGuidanceEngine:
    """
    Asset Creation Guidance Engine
    
    This module translates visual layout descriptions into actionable
    specifications for free creative tools:
    
    1. Stable Diffusion - For generating images locally
    2. Figma - For precise layout design
    3. DaVinci Resolve - For video editing
    
    All tools are 100% free for commercial use.
    """
    
    def __init__(self):
        """Initialize the Asset Guidance Engine"""
        
        # Nexovate brand visual elements for prompts
        self.brand_visual_elements = {
            'colors': {
                'deep_black': '#0A0A0A',
                'navy_blue': '#1E3A5F',
                'electric_cyan': '#00B4D8',
                'light_cyan': '#90E0EF',
            },
            'style_keywords': [
                'premium tech aesthetic',
                'clean minimal design',
                'professional corporate',
                'dark mode interface',
                'futuristic holographic',
                'neural network patterns',
            ],
            'forbidden_styles': [
                'cartoon', 'anime', 'clip art',
                'colorful rainbow', 'neon pink',
                'vintage', 'grunge', 'hand-drawn sketch'
            ]
        }
        
        # Default SD settings
        self.default_sd_settings = {
            'model': 'SDXL or Juggernaut XL',
            'steps': 30,
            'cfg_scale': 7.0,
            'sampler': 'DPM++ 2M Karras',
        }
    
    def generate_guidance(self, visual_layout: VisualLayout, for_video: bool = False) -> AssetGuidance:
        """
        Generate complete asset creation guidance from a visual layout.
        
        Args:
            visual_layout: The visual layout from the generator
            for_video: Whether this is for video content
        
        Returns:
            AssetGuidance with prompts and specs
        """
        
        image_prompts = []
        
        if visual_layout.scenes:
            # Generate prompts for each scene
            for scene in visual_layout.scenes:
                prompt = self._generate_sd_prompt_for_scene(scene, visual_layout.aspect_ratio)
                image_prompts.append(prompt)
        else:
            # Generate single prompt for static layout
            prompt = self._generate_sd_prompt_for_static(visual_layout)
            image_prompts.append(prompt)
        
        # Generate Figma spec
        figma_spec = self._generate_figma_spec(visual_layout)
        
        # Generate video guidelines if applicable
        video_guidelines = None
        if for_video or visual_layout.scenes:
            video_guidelines = self._generate_video_guidelines(visual_layout)
        
        return AssetGuidance(
            image_prompts=image_prompts,
            figma_spec=figma_spec,
            video_guidelines=video_guidelines
        )
    
    def _generate_sd_prompt_for_scene(self, scene: SceneBreakdown, aspect_ratio: str) -> StableDiffusionPrompt:
        """Generate Stable Diffusion prompt for a video scene"""
        
        # Base positive prompt elements
        positive_elements = [
            scene.visual_description,
            'premium tech interface',
            'professional design',
            f"brand colors ({', '.join(self.brand_visual_elements['colors'].values())})",
            '8k, highly detailed, photorealistic',
            'clean composition',
        ]
        
        # Add scene-specific elements
        if 'hook' in scene.purpose.lower():
            positive_elements.append('dramatic lighting, attention-grabbing')
        elif 'solution' in scene.purpose.lower():
            positive_elements.append('glowing effects, optimistic, modern')
        elif 'cta' in scene.purpose.lower():
            positive_elements.append('branded, professional, call to action')
        
        positive = ', '.join(positive_elements)
        
        # Negative prompt
        negative_elements = self.brand_visual_elements['forbidden_styles'] + [
            'text', 'watermark', 'blurry', 'low quality',
            'amateur', 'cluttered', 'messy'
        ]
        negative = ', '.join(negative_elements)
        
        # Determine size based on aspect ratio
        size = self._aspect_to_size(aspect_ratio)
        
        return StableDiffusionPrompt(
            positive=positive,
            negative=negative,
            recommended_model=self.default_sd_settings['model'],
            steps=self.default_sd_settings['steps'],
            cfg_scale=self.default_sd_settings['cfg_scale'],
            sampler=self.default_sd_settings['sampler'],
            size=size
        )
    
    def _generate_sd_prompt_for_static(self, layout: VisualLayout) -> StableDiffusionPrompt:
        """Generate Stable Diffusion prompt for static content"""
        
        positive_elements = [
            layout.layout_description or 'professional tech graphic',
            'premium design',
            'clean minimal aesthetic',
            f"color scheme: {', '.join(layout.color_palette)}",
            '8k, highly detailed',
            'modern corporate design',
            'suitable for social media',
        ]
        positive = ', '.join(positive_elements)
        
        negative_elements = self.brand_visual_elements['forbidden_styles'] + [
            'text', 'watermark', 'blurry', 'low quality'
        ]
        negative = ', '.join(negative_elements)
        
        size = self._aspect_to_size(layout.aspect_ratio)
        
        return StableDiffusionPrompt(
            positive=positive,
            negative=negative,
            recommended_model=self.default_sd_settings['model'],
            steps=self.default_sd_settings['steps'],
            cfg_scale=self.default_sd_settings['cfg_scale'],
            sampler=self.default_sd_settings['sampler'],
            size=size
        )
    
    def _aspect_to_size(self, aspect_ratio: str) -> str:
        """Convert aspect ratio to pixel dimensions"""
        sizes = {
            '9:16': '1080x1920',  # Vertical video (Stories, Reels)
            '1:1': '1080x1080',   # Square (Feed posts)
            '16:9': '1920x1080',  # Horizontal video
            '4:5': '1080x1350',   # Instagram portrait
        }
        return sizes.get(aspect_ratio, '1080x1080')
    
    def _generate_figma_spec(self, layout: VisualLayout) -> FigmaSpec:
        """Generate Figma-ready layout specification"""
        
        # Get dimensions
        size = self._aspect_to_size(layout.aspect_ratio)
        width, height = size.split('x')
        
        # Build layer structure
        layers = [
            {
                'name': 'background',
                'type': 'rectangle',
                'fill': {
                    'type': 'gradient',
                    'angle': 135,
                    'colors': layout.color_palette[:2] if len(layout.color_palette) >= 2 else ['#0A0A0A', '#1E3A5F']
                },
                'size': f'{width}x{height}'
            },
            {
                'name': 'glow_effect',
                'type': 'ellipse',
                'fill': layout.color_palette[2] if len(layout.color_palette) > 2 else '#00B4D8',
                'opacity': 0.2,
                'blur': 100,
                'position': 'center-top'
            },
            {
                'name': 'headline',
                'type': 'text',
                'font': layout.typography.get('heading', 'Inter Bold'),
                'size': '48-64px',
                'color': '#FFFFFF',
                'position': 'center',
                'content': '[Your headline here]'
            },
            {
                'name': 'subheadline',
                'type': 'text',
                'font': layout.typography.get('body', 'Inter Regular'),
                'size': '20-24px',
                'color': '#90E0EF',
                'position': 'below headline, 24px gap',
                'content': '[Supporting text]'
            },
            {
                'name': 'logo',
                'type': 'image',
                'asset': 'nexovate_logo_white.svg',
                'size': '100-120px width',
                'position': 'bottom-center, 60px from bottom'
            }
        ]
        
        return FigmaSpec(
            canvas_size=size,
            layers=layers
        )
    
    def _generate_video_guidelines(self, layout: VisualLayout) -> VideoGuidelines:
        """Generate video creation guidelines"""
        
        scene_tips = []
        
        if layout.scenes:
            for scene in layout.scenes:
                tip = f"Scene {scene.scene_number} ({scene.time_range}): {scene.purpose}\n"
                tip += f"  - Visual: {scene.visual_description[:100]}...\n"
                if scene.text_overlay:
                    tip += f"  - Text: Use bold {layout.typography.get('heading', 'Inter Bold')} for '{scene.text_overlay}'\n"
                if scene.audio_suggestion:
                    tip += f"  - Audio: {scene.audio_suggestion}\n"
                scene_tips.append(tip)
        
        # Add general tips
        scene_tips.extend([
            "Use smooth transitions between scenes (Cross Dissolve or Zoom)",
            "Keep text on screen for minimum 2 seconds for readability",
            "Add subtle motion (Ken Burns effect) to static images",
            "Use audio ducking for voice-over sections",
            "Export at 1080p minimum, 4K preferred for quality"
        ])
        
        return VideoGuidelines(
            tool="DaVinci Resolve (Free version)",
            export_settings={
                'resolution': '1080x1920' if layout.aspect_ratio == '9:16' else '1920x1080',
                'frame_rate': 30,
                'codec': 'H.264',
                'bitrate': '10-20 Mbps',
                'audio': 'AAC 320kbps'
            },
            scene_tips=scene_tips
        )
    
    def get_tool_setup_guide(self, tool: str) -> str:
        """Get setup instructions for a specific tool"""
        
        guides = {
            'stable_diffusion': """
# Stable Diffusion Setup (100% Free, Local)

## Option 1: AUTOMATIC1111 Web UI
1. Install Python 3.10.6
2. Install Git
3. Clone: git clone https://github.com/AUTOMATIC1111/stable-diffusion-webui
4. Run: webui-user.bat (Windows) or ./webui.sh (Linux/Mac)
5. Download SDXL model from HuggingFace (free account required)
6. Place model in models/Stable-diffusion folder

## Option 2: ComfyUI (More advanced, node-based)
1. Clone: git clone https://github.com/comfyanonymous/ComfyUI
2. Install requirements: pip install -r requirements.txt
3. Run: python main.py
4. Access at http://127.0.0.1:8188

## Recommended Models (All Free):
- SDXL 1.0 Base
- Juggernaut XL
- RealVisXL

## Tips:
- Use GPU with 8GB+ VRAM for best results
- Enable xformers for memory efficiency
- Use LoRAs for style consistency
""",
            'davinci_resolve': """
# DaVinci Resolve Setup (100% Free)

## Download
1. Go to blackmagicdesign.com/products/davinciresolve
2. Click "Free Download" (not Studio)
3. Create free account
4. Download for your OS

## First Time Setup
1. Project Settings: Set resolution to 1080x1920 for vertical
2. Enable "Use optimized media" for smoother editing
3. Set delivery format to H.264 MP4

## Essential Features for Social Media:
- Fusion page for motion graphics
- Color page for grading
- Fairlight page for audio
- Quick Export for fast rendering

## Tips:
- Use adjustment clips for consistent color grading
- Create a Nexovate LUT for brand consistency
- Save power bins for reusable assets
""",
            'figma': """
# Figma Setup (Free for personal use)

## Getting Started
1. Go to figma.com
2. Create free account
3. Download desktop app (optional but recommended)

## Create Nexovate Brand Kit
1. Create new file: "Nexovate Brand Kit"
2. Set up color styles:
   - Deep Black: #0A0A0A
   - Navy Blue: #1E3A5F
   - Electric Cyan: #00B4D8
   - Light Cyan: #90E0EF
   - Pure White: #FFFFFF
3. Set up text styles:
   - Heading: Inter Bold
   - Subheading: Inter SemiBold
   - Body: Inter Regular
4. Create components for reusable elements

## Social Media Templates
- Instagram Post: 1080x1080
- Instagram Story/Reel Cover: 1080x1920
- Facebook Post: 1200x630
- Twitter Header: 1500x500

## Tips:
- Use Auto Layout for responsive designs
- Export at 2x for retina quality
- Use Figma Community for free templates
"""
        }
        
        return guides.get(tool.lower(), "Guide not available for this tool.")


# Singleton instance
_asset_guidance_instance: Optional[AssetGuidanceEngine] = None


def get_asset_guidance() -> AssetGuidanceEngine:
    """Get or create the AssetGuidanceEngine singleton"""
    global _asset_guidance_instance
    if _asset_guidance_instance is None:
        _asset_guidance_instance = AssetGuidanceEngine()
    return _asset_guidance_instance
