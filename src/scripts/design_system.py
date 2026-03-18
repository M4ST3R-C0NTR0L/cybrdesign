#!/usr/bin/env python3
"""
CybrDesign - Design System Generator v2
========================================
An AI-powered design system generator with advanced features including:
- Dark mode auto-generation
- Tailwind config export
- CSS variables export
- Component recommendations
- Responsive breakpoints
- Accessibility scoring (WCAG)
- Multiple output formats

Usage:
    from design_system import generate_design_system
    result = generate_design_system("saas", "MyProject", "markdown", True, 1, "./output")
"""

import json
import os
import math
from typing import Dict, List, Tuple, Optional, Any
from datetime import datetime

# Import from core.py (created by another agent)
# This import will work once core.py is in place
try:
    from core import search, DATA_DIR
except ImportError:
    # Fallback for development - define minimal search function
    DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
    
    def search(query: str, domain: str = None, file: str = None, limit: int = 5) -> Dict[str, Any]:
        """Minimal search implementation for standalone use."""
        return {
            "domain": domain or "general",
            "query": query,
            "file": file or "all",
            "count": 0,
            "results": []
        }


# =============================================================================
# COLOR MANIPULATION UTILITIES
# =============================================================================

class ColorUtils:
    """Utility class for color manipulation and WCAG calculations."""
    
    @staticmethod
    def hex_to_rgb(hex_color: str) -> Tuple[int, int, int]:
        """Convert hex color to RGB tuple."""
        hex_color = hex_color.lstrip('#')
        if len(hex_color) == 3:
            hex_color = ''.join([c * 2 for c in hex_color])
        return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
    
    @staticmethod
    def rgb_to_hex(r: int, g: int, b: int) -> str:
        """Convert RGB tuple to hex color."""
        return f"#{r:02x}{g:02x}{b:02x}"
    
    @staticmethod
    def hex_to_hsl(hex_color: str) -> Tuple[float, float, float]:
        """Convert hex color to HSL tuple."""
        r, g, b = ColorUtils.hex_to_rgb(hex_color)
        r, g, b = r / 255.0, g / 255.0, b / 255.0
        
        max_c = max(r, g, b)
        min_c = min(r, g, b)
        diff = max_c - min_c
        
        # Lightness
        l = (max_c + min_c) / 2
        
        # Saturation
        if diff == 0:
            s = 0
        else:
            s = diff / (2 - max_c - min_c) if l > 0.5 else diff / (max_c + min_c)
        
        # Hue
        if diff == 0:
            h = 0
        elif max_c == r:
            h = (60 * ((g - b) / diff) + 360) % 360
        elif max_c == g:
            h = (60 * ((b - r) / diff) + 120) % 360
        else:
            h = (60 * ((r - g) / diff) + 240) % 360
        
        return (h, s * 100, l * 100)
    
    @staticmethod
    def hsl_to_hex(h: float, s: float, l: float) -> str:
        """Convert HSL to hex color."""
        s, l = s / 100, l / 100
        
        c = (1 - abs(2 * l - 1)) * s
        x = c * (1 - abs((h / 60) % 2 - 1))
        m = l - c / 2
        
        if 0 <= h < 60:
            r, g, b = c, x, 0
        elif 60 <= h < 120:
            r, g, b = x, c, 0
        elif 120 <= h < 180:
            r, g, b = 0, c, x
        elif 180 <= h < 240:
            r, g, b = 0, x, c
        elif 240 <= h < 300:
            r, g, b = x, 0, c
        else:
            r, g, b = c, 0, x
        
        r, g, b = int((r + m) * 255), int((g + m) * 255), int((b + m) * 255)
        return ColorUtils.rgb_to_hex(r, g, b)
    
    @staticmethod
    def lighten(hex_color: str, amount: float = 0.2) -> str:
        """Lighten a color by amount (0-1)."""
        h, s, l = ColorUtils.hex_to_hsl(hex_color)
        l = min(100, l + amount * 100)
        return ColorUtils.hsl_to_hex(h, s, l)
    
    @staticmethod
    def darken(hex_color: str, amount: float = 0.2) -> str:
        """Darken a color by amount (0-1)."""
        h, s, l = ColorUtils.hex_to_hsl(hex_color)
        l = max(0, l - amount * 100)
        return ColorUtils.hsl_to_hex(h, s, l)
    
    @staticmethod
    def saturate(hex_color: str, amount: float = 0.2) -> str:
        """Increase saturation by amount (0-1)."""
        h, s, l = ColorUtils.hex_to_hsl(hex_color)
        s = min(100, s + amount * 100)
        return ColorUtils.hsl_to_hex(h, s, l)
    
    @staticmethod
    def desaturate(hex_color: str, amount: float = 0.2) -> str:
        """Decrease saturation by amount (0-1)."""
        h, s, l = ColorUtils.hex_to_hsl(hex_color)
        s = max(0, s - amount * 100)
        return ColorUtils.hsl_to_hex(h, s, l)
    
    @staticmethod
    def get_luminance(hex_color: str) -> float:
        """Calculate relative luminance of a color (WCAG formula)."""
        r, g, b = ColorUtils.hex_to_rgb(hex_color)
        
        def channel_luminance(c: int) -> float:
            c = c / 255
            return c / 12.92 if c <= 0.03928 else math.pow((c + 0.055) / 1.055, 2.4)
        
        return 0.2126 * channel_luminance(r) + 0.7152 * channel_luminance(g) + 0.0722 * channel_luminance(b)
    
    @staticmethod
    def contrast_ratio(color1: str, color2: str) -> float:
        """Calculate WCAG contrast ratio between two colors."""
        l1 = ColorUtils.get_luminance(color1)
        l2 = ColorUtils.get_luminance(color2)
        
        lighter = max(l1, l2)
        darker = min(l1, l2)
        
        return (lighter + 0.05) / (darker + 0.05)
    
    @staticmethod
    def is_dark_mode_friendly(color: str) -> bool:
        """Check if a color works well in dark mode (luminance < 0.5)."""
        return ColorUtils.get_luminance(color) < 0.5
    
    @staticmethod
    def invert_color(hex_color: str, preserve_hue: bool = False) -> str:
        """Invert a color. If preserve_hue, keep hue but invert lightness."""
        if preserve_hue:
            h, s, l = ColorUtils.hex_to_hsl(hex_color)
            l = 100 - l
            return ColorUtils.hsl_to_hex(h, s, l)
        else:
            r, g, b = ColorUtils.hex_to_rgb(hex_color)
            return ColorUtils.rgb_to_hex(255 - r, 255 - g, 255 - b)
    
    @staticmethod
    def get_wcag_level(ratio: float) -> str:
        """Get WCAG compliance level from contrast ratio."""
        if ratio >= 7:
            return "AAA"
        elif ratio >= 4.5:
            return "AA"
        elif ratio >= 3:
            return "AA Large"
        else:
            return "Fail"
    
    @staticmethod
    def generate_dark_variant(light_color: str, is_background: bool = False) -> str:
        """
        Generate a dark mode variant of a color.
        For backgrounds: invert and darken
        For text: ensure high contrast on dark backgrounds
        For accents: maintain hue but adjust brightness
        """
        h, s, l = ColorUtils.hex_to_hsl(light_color)
        
        if is_background:
            # Backgrounds become darker versions
            if l > 50:
                # Light backgrounds become dark
                new_l = max(5, 15 + (100 - l) * 0.3)
                new_s = min(100, s * 0.7)  # Desaturate slightly
            else:
                # Dark backgrounds stay dark
                new_l = l
                new_s = s
        else:
            # For text and UI elements
            if l > 60:
                # Light colors become darker for contrast
                new_l = max(10, l * 0.3)
                new_s = min(100, s * 1.1)
            elif l < 30:
                # Dark colors become lighter for visibility on dark bg
                new_l = min(95, 70 + l)
                new_s = max(0, s * 0.9)
            else:
                # Mid tones adjusted for dark mode
                new_l = 85 if l > 45 else 25
                new_s = s
        
        return ColorUtils.hsl_to_hex(h, new_s, new_l)


# =============================================================================
# DARK MODE GENERATOR
# =============================================================================

class DarkModeGenerator:
    """Generate dark mode color palettes from light mode palettes."""
    
    BACKGROUND_KEYS = ['Background', 'background', 'bg', 'surface', 'Surface']
    TEXT_KEYS = ['Foreground', 'foreground', 'text', 'Text', 'onBackground']
    ACCENT_KEYS = ['Accent', 'accent', 'Primary', 'primary', 'secondary', 'Secondary']
    
    @staticmethod
    def generate_dark_palette(light_palette: Dict[str, str]) -> Dict[str, str]:
        """Generate a complete dark mode palette from a light mode palette."""
        dark_palette = {}
        
        for key, value in light_palette.items():
            if not isinstance(value, str) or not value.startswith('#'):
                dark_palette[key] = value
                continue
            
            # Determine the type of color and generate appropriate dark variant
            key_lower = key.lower()
            
            if any(bk.lower() in key_lower for bk in DarkModeGenerator.BACKGROUND_KEYS):
                # Background colors - invert to dark
                dark_palette[key] = ColorUtils.generate_dark_variant(value, is_background=True)
            elif any(tk.lower() in key_lower for tk in DarkModeGenerator.TEXT_KEYS):
                # Text colors - ensure readability on dark backgrounds
                dark_palette[key] = ColorUtils.generate_dark_variant(value, is_background=False)
            elif any(ak.lower() in key_lower for ak in DarkModeGenerator.ACCENT_KEYS):
                # Accent colors - maintain hue but adjust for dark mode
                h, s, l = ColorUtils.hex_to_hsl(value)
                # Keep accents vibrant but not blinding
                if l > 70:
                    l = max(40, l * 0.6)  # Bright colors become less bright
                elif l < 30:
                    l = min(70, l + 20)  # Dark colors become more visible
                dark_palette[key] = ColorUtils.hsl_to_hex(h, min(100, s * 1.1), l)
            else:
                # Default: smart inversion
                dark_palette[key] = ColorUtils.generate_dark_variant(value, is_background=False)
        
        return dark_palette
    
    @staticmethod
    def generate_css_dark_variables(light_palette: Dict[str, str], prefix: str = "color") -> str:
        """Generate CSS variables for dark mode."""
        dark_palette = DarkModeGenerator.generate_dark_palette(light_palette)
        lines = ["@media (prefers-color-scheme: dark) {"]
        lines.append("  :root {")
        
        for key, value in dark_palette.items():
            css_key = DarkModeGenerator._to_css_key(key, prefix)
            lines.append(f"    {css_key}: {value};")
        
        lines.append("  }")
        lines.append("}")
        
        return "\n".join(lines)
    
    @staticmethod
    def _to_css_key(key: str, prefix: str) -> str:
        """Convert palette key to CSS variable name."""
        # Convert camelCase or PascalCase to kebab-case
        import re
        # Insert hyphen before capital letters and convert to lowercase
        css_key = re.sub(r'(?<!^)(?=[A-Z])', '-', key).lower()
        return f"--{prefix}-{css_key}"


# =============================================================================
# ACCESSIBILITY CHECKER
# =============================================================================

class AccessibilityChecker:
    """Check WCAG compliance and generate accessibility reports."""
    
    # WCAG thresholds
    NORMAL_TEXT_MIN = 4.5
    LARGE_TEXT_MIN = 3.0
    AAA_NORMAL_MIN = 7.0
    AAA_LARGE_MIN = 4.5
    
    def __init__(self, palette: Dict[str, str]):
        self.palette = palette
        self.issues = []
        self.passed = []
    
    def check_all_combinations(self) -> Dict[str, Any]:
        """Check contrast for all text/background combinations."""
        results = {
            "summary": {"pass": 0, "fail": 0, "warnings": 0},
            "checks": [],
            "recommendations": []
        }
        
        # Define background and text keys to check
        bg_keys = ['Background', 'background', 'bg', 'Card', 'card', 'surface']
        text_keys = ['Foreground', 'foreground', 'text', 'onBackground', 'onPrimary', 
                     'onSecondary', 'onAccent', 'onDestructive', 'Muted Foreground']
        
        backgrounds = {k: v for k, v in self.palette.items() 
                      if any(bk in k for bk in bg_keys) and isinstance(v, str) and v.startswith('#')}
        texts = {k: v for k, v in self.palette.items() 
                if any(tk in k for tk in text_keys) and isinstance(v, str) and v.startswith('#')}
        
        for bg_name, bg_color in backgrounds.items():
            for text_name, text_color in texts.items():
                ratio = ColorUtils.contrast_ratio(bg_color, text_color)
                level = ColorUtils.get_wcag_level(ratio)
                
                check = {
                    "background": {"key": bg_name, "color": bg_color},
                    "text": {"key": text_name, "color": text_color},
                    "ratio": round(ratio, 2),
                    "level": level,
                    "passes_aa": ratio >= self.NORMAL_TEXT_MIN,
                    "passes_aa_large": ratio >= self.LARGE_TEXT_MIN,
                    "passes_aaa": ratio >= self.AAA_NORMAL_MIN
                }
                
                if ratio < self.LARGE_TEXT_MIN:
                    results["summary"]["fail"] += 1
                    check["severity"] = "error"
                    results["recommendations"].append(
                        self._generate_fix(bg_name, bg_color, text_name, text_color, ratio)
                    )
                elif ratio < self.NORMAL_TEXT_MIN:
                    results["summary"]["warnings"] += 1
                    check["severity"] = "warning"
                else:
                    results["summary"]["pass"] += 1
                    check["severity"] = "pass"
                
                results["checks"].append(check)
        
        return results
    
    def _generate_fix(self, bg_name: str, bg_color: str, text_name: str, text_color: str, 
                     current_ratio: float) -> Dict[str, str]:
        """Generate a fix suggestion for failing contrast."""
        # Determine which color to adjust
        bg_lum = ColorUtils.get_luminance(bg_color)
        text_lum = ColorUtils.get_luminance(text_color)
        
        if bg_lum > text_lum:
            # Background is lighter, darken text
            target_lum = (bg_lum + 0.05) / self.NORMAL_TEXT_MIN - 0.05
            suggested_text = self._adjust_to_luminance(text_color, target_lum)
            return {
                "issue": f"Low contrast between {bg_name} and {text_name}",
                "current_ratio": round(current_ratio, 2),
                "suggestion": f"Adjust {text_name} to {suggested_text}",
                "action": "darken_text",
                "original": text_color,
                "suggested": suggested_text
            }
        else:
            # Text is lighter, adjust background
            target_lum = (text_lum + 0.05) / self.NORMAL_TEXT_MIN - 0.05
            suggested_bg = self._adjust_to_luminance(bg_color, target_lum)
            return {
                "issue": f"Low contrast between {bg_name} and {text_name}",
                "current_ratio": round(current_ratio, 2),
                "suggestion": f"Adjust {bg_name} to {suggested_bg}",
                "action": "adjust_background",
                "original": bg_color,
                "suggested": suggested_bg
            }
    
    def _adjust_to_luminance(self, color: str, target_lum: float) -> str:
        """Adjust color to approximate target luminance."""
        h, s, l = ColorUtils.hex_to_hsl(color)
        # Simple approximation: adjust lightness
        current_lum = ColorUtils.get_luminance(color)
        if current_lum < target_lum:
            l = min(95, l + 30)
        else:
            l = max(5, l - 30)
        return ColorUtils.hsl_to_hex(h, s, l)
    
    def get_score(self) -> int:
        """Calculate overall accessibility score (0-100)."""
        results = self.check_all_combinations()
        total = sum(results["summary"].values())
        if total == 0:
            return 100
        pass_rate = results["summary"]["pass"] / total
        return int(pass_rate * 100)


# =============================================================================
# TAILWIND CONFIG GENERATOR
# =============================================================================

class TailwindConfigGenerator:
    """Generate Tailwind CSS configuration."""
    
    @staticmethod
    def generate_config(design_system: Dict[str, Any]) -> str:
        """Generate a complete tailwind.config.ts file content."""
        colors = TailwindConfigGenerator._generate_colors(design_system.get('colors', {}))
        fonts = TailwindConfigGenerator._generate_fonts(design_system.get('typography', {}))
        spacing = TailwindConfigGenerator._generate_spacing()
        border_radius = TailwindConfigGenerator._generate_border_radius()
        box_shadow = TailwindConfigGenerator._generate_box_shadow()
        
        config = f'''import type {{ Config }} from "tailwindcss";

const config: Config = {{
  darkMode: ["class"],
  content: [
    "./src/pages/**/*/{{js,ts,jsx,tsx,mdx}}",
    "./src/components/**/*/{{js,ts,jsx,tsx,mdx}}",
    "./src/app/**/*/{{js,ts,jsx,tsx,mdx}}",
  ],
  theme: {{
    extend: {{
      colors: {{
{colors}
      }},
      fontFamily: {{
{fonts}
      }},
      spacing: {{
{spacing}
      }},
      borderRadius: {{
{border_radius}
      }},
      boxShadow: {{
{box_shadow}
      }},
      keyframes: {{
        "accordion-down": {{
          from: {{ height: "0" }},
          to: {{ height: "var(--radix-accordion-content-height)" }},
        }},
        "accordion-up": {{
          from: {{ height: "var(--radix-accordion-content-height)" }},
          to: {{ height: "0" }},
        }},
      }},
      animation: {{
        "accordion-down": "accordion-down 0.2s ease-out",
        "accordion-up": "accordion-up 0.2s ease-out",
      }},
    }},
  }},
  plugins: [require("tailwindcss-animate")],
}};

export default config;
'''
        return config
    
    @staticmethod
    def _generate_colors(colors: Dict[str, str], indent: int = 8) -> str:
        """Generate color configuration."""
        lines = []
        indent_str = " " * indent
        
        # Standard color mappings
        color_mapping = {
            'background': 'background',
            'foreground': 'foreground',
            'card': 'card',
            'cardForeground': 'card-foreground',
            'popover': 'popover',
            'popoverForeground': 'popover-foreground',
            'primary': 'primary',
            'primaryForeground': 'primary-foreground',
            'secondary': 'secondary',
            'secondaryForeground': 'secondary-foreground',
            'muted': 'muted',
            'mutedForeground': 'muted-foreground',
            'accent': 'accent',
            'accentForeground': 'accent-foreground',
            'destructive': 'destructive',
            'destructiveForeground': 'destructive-foreground',
            'border': 'border',
            'input': 'input',
            'ring': 'ring',
        }
        
        for js_key, css_key in color_mapping.items():
            # Try various key formats
            for palette_key in colors:
                if palette_key.lower().replace(' ', '') == js_key.lower():
                    value = colors[palette_key]
                    if isinstance(value, str) and value.startswith('#'):
                        lines.append(f'{indent_str}{css_key}: "{value}",')
                    break
        
        return "\n".join(lines) if lines else f'{indent_str}background: "hsl(var(--background))",'
    
    @staticmethod
    def _generate_fonts(typography: Dict[str, Any], indent: int = 8) -> str:
        """Generate font family configuration."""
        lines = []
        indent_str = " " * indent
        
        heading_font = typography.get('headingFont', 'Inter')
        body_font = typography.get('bodyFont', 'Inter')
        
        lines.append(f'{indent_str}sans: ["{body_font}", "system-ui", "sans-serif"],')
        if heading_font != body_font:
            lines.append(f'{indent_str}heading: ["{heading_font}", "system-ui", "sans-serif"],')
        
        return "\n".join(lines)
    
    @staticmethod
    def _generate_spacing(indent: int = 8) -> str:
        """Generate spacing scale."""
        indent_str = " " * indent
        lines = [
            f'{indent_str}xs: "0.125rem",',
            f'{indent_str}sm: "0.25rem",',
            f'{indent_str}md: "0.5rem",',
            f'{indent_str}lg: "1rem",',
            f'{indent_str}xl: "1.5rem",',
            f'{indent_str}"2xl": "2rem",',
            f'{indent_str}"3xl": "3rem",',
            f'{indent_str}"4xl": "4rem",',
        ]
        return "\n".join(lines)
    
    @staticmethod
    def _generate_border_radius(indent: int = 8) -> str:
        """Generate border radius configuration."""
        indent_str = " " * indent
        lines = [
            f'{indent_str}none: "0",',
            f'{indent_str}sm: "0.125rem",',
            f'{indent_str}md: "0.375rem",',
            f'{indent_str}lg: "0.5rem",',
            f'{indent_str}xl: "0.75rem",',
            f'{indent_str}"2xl": "1rem",',
            f'{indent_str}full: "9999px",',
        ]
        return "\n".join(lines)
    
    @staticmethod
    def _generate_box_shadow(indent: int = 8) -> str:
        """Generate box shadow configuration."""
        indent_str = " " * indent
        lines = [
            f'{indent_str}sm: "0 1px 2px 0 rgb(0 0 0 / 0.05)",',
            f'{indent_str}DEFAULT: "0 1px 3px 0 rgb(0 0 0 / 0.1), 0 1px 2px -1px rgb(0 0 0 / 0.1)",',
            f'{indent_str}md: "0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1)",',
            f'{indent_str}lg: "0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1)",',
            f'{indent_str}xl: "0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1)",',
        ]
        return "\n".join(lines)


# =============================================================================
# CSS VARIABLES GENERATOR
# =============================================================================

class CSSVariablesGenerator:
    """Generate CSS custom properties (variables)."""
    
    @staticmethod
    def generate_variables(design_system: Dict[str, Any], include_dark: bool = True) -> str:
        """Generate complete CSS with variables for light and dark mode."""
        lines = []
        
        # Light mode :root
        lines.append(":root {")
        lines.extend(CSSVariablesGenerator._generate_color_variables(design_system.get('colors', {})))
        lines.extend(CSSVariablesGenerator._generate_spacing_variables())
        lines.extend(CSSVariablesGenerator._generate_typography_variables(design_system.get('typography', {})))
        lines.extend(CSSVariablesGenerator._generate_shadow_variables())
        lines.append("}")
        lines.append("")
        
        # Dark mode
        if include_dark and 'darkColors' in design_system:
            lines.append("@media (prefers-color-scheme: dark) {")
            lines.append("  :root {")
            lines.extend(CSSVariablesGenerator._generate_color_variables(
                design_system.get('darkColors', {}), 
                indent=4
            ))
            lines.append("  }")
            lines.append("}")
            lines.append("")
            
            # Dark mode class variant (for manual toggle)
            lines.append(".dark {")
            lines.extend(CSSVariablesGenerator._generate_color_variables(
                design_system.get('darkColors', {}),
                indent=2
            ))
            lines.append("}")
        
        return "\n".join(lines)
    
    @staticmethod
    def _generate_color_variables(colors: Dict[str, str], indent: int = 2) -> List[str]:
        """Generate color CSS variables."""
        lines = []
        indent_str = " " * indent
        
        for key, value in colors.items():
            if isinstance(value, str) and value.startswith('#'):
                css_var = CSSVariablesGenerator._to_css_variable_name(key)
                lines.append(f"{indent_str}{css_var}: {value};")
        
        return lines
    
    @staticmethod
    def _generate_spacing_variables(indent: int = 2) -> List[str]:
        """Generate spacing CSS variables."""
        indent_str = " " * indent
        return [
            f"",
            f"{indent_str}/* Spacing Scale */",
            f"{indent_str}--spacing-xs: 0.125rem;",
            f"{indent_str}--spacing-sm: 0.25rem;",
            f"{indent_str}--spacing-md: 0.5rem;",
            f"{indent_str}--spacing-lg: 1rem;",
            f"{indent_str}--spacing-xl: 1.5rem;",
            f"{indent_str}--spacing-2xl: 2rem;",
            f"{indent_str}--spacing-3xl: 3rem;",
            f"{indent_str}--spacing-4xl: 4rem;",
        ]
    
    @staticmethod
    def _generate_typography_variables(typography: Dict[str, Any], indent: int = 2) -> List[str]:
        """Generate typography CSS variables."""
        indent_str = " " * indent
        lines = [
            f"",
            f"{indent_str}/* Typography */",
            f"{indent_str}--font-heading: '{typography.get('headingFont', 'Inter')}', system-ui, sans-serif;",
            f"{indent_str}--font-body: '{typography.get('bodyFont', 'Inter')}', system-ui, sans-serif;",
            f"",
            f"{indent_str}/* Font Sizes */",
            f"{indent_str}--text-xs: 0.75rem;",
            f"{indent_str}--text-sm: 0.875rem;",
            f"{indent_str}--text-base: 1rem;",
            f"{indent_str}--text-lg: 1.125rem;",
            f"{indent_str}--text-xl: 1.25rem;",
            f"{indent_str}--text-2xl: 1.5rem;",
            f"{indent_str}--text-3xl: 1.875rem;",
            f"{indent_str}--text-4xl: 2.25rem;",
            f"{indent_str}--text-5xl: 3rem;",
        ]
        return lines
    
    @staticmethod
    def _generate_shadow_variables(indent: int = 2) -> List[str]:
        """Generate shadow CSS variables."""
        indent_str = " " * indent
        return [
            f"",
            f"{indent_str}/* Shadows */",
            f"{indent_str}--shadow-sm: 0 1px 2px 0 rgb(0 0 0 / 0.05);",
            f"{indent_str}--shadow-md: 0 4px 6px -1px rgb(0 0 0 / 0.1), 0 2px 4px -2px rgb(0 0 0 / 0.1);",
            f"{indent_str}--shadow-lg: 0 10px 15px -3px rgb(0 0 0 / 0.1), 0 4px 6px -4px rgb(0 0 0 / 0.1);",
            f"{indent_str}--shadow-xl: 0 20px 25px -5px rgb(0 0 0 / 0.1), 0 8px 10px -6px rgb(0 0 0 / 0.1);",
            f"",
            f"{indent_str}/* Border Radius */",
            f"{indent_str}--radius-none: 0;",
            f"{indent_str}--radius-sm: 0.125rem;",
            f"{indent_str}--radius-md: 0.375rem;",
            f"{indent_str}--radius-lg: 0.5rem;",
            f"{indent_str}--radius-xl: 0.75rem;",
            f"{indent_str}--radius-full: 9999px;",
        ]
    
    @staticmethod
    def _to_css_variable_name(key: str) -> str:
        """Convert palette key to CSS variable name."""
        import re
        css_key = re.sub(r'(?<!^)(?=[A-Z])', '-', key).lower()
        return f"--color-{css_key}"


# =============================================================================
# COMPONENT RECOMMENDATIONS
# =============================================================================

class ComponentRecommender:
    """Recommend component libraries based on design style."""
    
    LIBRARIES = {
        "shadcn/ui": {
            "description": "Beautifully designed components built on Radix UI primitives",
            "best_for": ["modern", "clean", "minimal", "professional"],
            "style_keywords": ["minimal", "swiss", "corporate", "saas"],
            "install": "npx shadcn@latest init",
            "components": "npx shadcn add button card dialog",
            "rating": 10
        },
        "Radix UI": {
            "description": "Unstyled, accessible components for building design systems",
            "best_for": ["custom", "bespoke", "unique"],
            "style_keywords": ["brutalist", "custom", "unique", "artistic"],
            "install": "npm install @radix-ui/react-dialog @radix-ui/react-dropdown-menu",
            "components": "Build your own with Radix primitives",
            "rating": 9
        },
        "Headless UI": {
            "description": "Completely unstyled, fully accessible UI components",
            "best_for": ["tailwind", "custom-styled"],
            "style_keywords": ["tailwind", "custom", "modern"],
            "install": "npm install @headlessui/react",
            "components": "import {{ Dialog, Menu }} from '@headlessui/react'",
            "rating": 9
        },
        "MUI (Material UI)": {
            "description": "Comprehensive React component library with Material Design",
            "best_for": ["enterprise", "material", "google"],
            "style_keywords": ["material", "google", "enterprise", "dashboard"],
            "install": "npm install @mui/material @emotion/react @emotion/styled",
            "components": "import {{ Button, Card }} from '@mui/material'",
            "rating": 8
        },
        "Chakra UI": {
            "description": "Modular, accessible component library with great DX",
            "best_for": ["rapid", "accessible", "modern"],
            "style_keywords": ["modern", "accessible", "rapid"],
            "install": "npm install @chakra-ui/react @emotion/react",
            "components": "import {{ Button, Box }} from '@chakra-ui/react'",
            "rating": 8
        },
        "NextUI": {
            "description": "Modern React UI library with beautiful defaults",
            "best_for": ["modern", "animated", "polished"],
            "style_keywords": ["modern", "animated", "sleek", "futuristic"],
            "install": "npm install @nextui-org/react",
            "components": "import {{ Button }} from '@nextui-org/react'",
            "rating": 9
        }
    }
    
    ICON_LIBRARIES = {
        "Lucide": {
            "description": "Beautiful, consistent icons. Best overall choice",
            "install": "npm install lucide-react",
            "import": "import {{ Icons }} from 'lucide-react'",
            "best_for": ["modern", "minimal", "professional", "saas"],
            "rating": 10
        },
        "Heroicons": {
            "description": "Beautiful hand-crafted SVG icons by Tailwind",
            "install": "npm install @heroicons/react",
            "import": "import {{ BeakerIcon }} from '@heroicons/react/24/solid'",
            "best_for": ["tailwind", "minimal", "clean"],
            "rating": 9
        },
        "Phosphor Icons": {
            "description": "Flexible icon family with multiple weights",
            "install": "npm install @phosphor-icons/react",
            "import": "import {{ Horse }} from '@phosphor-icons/react'",
            "best_for": ["versatile", "modern", "flexible"],
            "rating": 9
        },
        "Radix Icons": {
            "description": "Crisp 15×15 icons. Perfect for small UI elements",
            "install": "npm install @radix-ui/react-icons",
            "import": "import {{ FaceIcon }} from '@radix-ui/react-icons'",
            "best_for": ["small", "crisp", "minimal"],
            "rating": 8
        }
    }
    
    ANIMATION_LIBRARIES = {
        "Framer Motion": {
            "description": "Production-ready motion library for React",
            "install": "npm install framer-motion",
            "import": "import {{ motion }} from 'framer-motion'",
            "best_for": ["react", "declarative", "modern", "interactive"],
            "complexity": "Medium",
            "rating": 10
        },
        "GSAP": {
            "description": "Professional-grade animation library",
            "install": "npm install gsap",
            "import": "import gsap from 'gsap'",
            "best_for": ["complex", "timeline", "professional", "scroll"],
            "complexity": "High",
            "rating": 10
        },
        "React Spring": {
            "description": "Spring-physics based animation library",
            "install": "npm install @react-spring/web",
            "import": "import {{ useSpring }} from '@react-spring/web'",
            "best_for": ["physics", "natural", "gestures"],
            "complexity": "Medium",
            "rating": 8
        },
        "Tailwind Animate": {
            "description": "Simple animations via Tailwind classes",
            "install": "npm install tailwindcss-animate",
            "import": "Add to tailwind.config.js plugins",
            "best_for": ["simple", "tailwind", "basic"],
            "complexity": "Low",
            "rating": 7
        }
    }
    
    @classmethod
    def get_recommendations(cls, style_keywords: List[str]) -> Dict[str, List[Dict]]:
        """Get component recommendations based on style keywords."""
        style_lower = [s.lower() for s in style_keywords]
        
        recommendations = {
            "component_libraries": [],
            "icon_libraries": [],
            "animation_libraries": []
        }
        
        # Score component libraries
        for name, lib in cls.LIBRARIES.items():
            score = cls._score_match(style_lower, lib.get("style_keywords", []))
            if score > 0:
                recommendations["component_libraries"].append({
                    "name": name,
                    "score": score,
                    **lib
                })
        
        # Score icon libraries
        for name, lib in cls.ICON_LIBRARIES.items():
            score = cls._score_match(style_lower, lib.get("best_for", []))
            if score > 0:
                recommendations["icon_libraries"].append({
                    "name": name,
                    "score": score,
                    **lib
                })
        
        # Score animation libraries
        for name, lib in cls.ANIMATION_LIBRARIES.items():
            score = cls._score_match(style_lower, lib.get("best_for", []))
            if score > 0:
                recommendations["animation_libraries"].append({
                    "name": name,
                    "score": score,
                    **lib
                })
        
        # Sort by score
        for key in recommendations:
            recommendations[key].sort(key=lambda x: x["score"], reverse=True)
        
        return recommendations
    
    @staticmethod
    def _score_match(query_keywords: List[str], lib_keywords: List[str]) -> int:
        """Calculate match score between query and library keywords."""
        lib_lower = [k.lower() for k in lib_keywords]
        score = 0
        for kw in query_keywords:
            if kw in lib_lower:
                score += 10
            # Partial match
            for lk in lib_lower:
                if kw in lk or lk in kw:
                    score += 3
        return score


# =============================================================================
# OUTPUT FORMATTERS
# =============================================================================

class OutputFormatter:
    """Format design system output in various formats."""
    
    @staticmethod
    def format_ascii(design_system: Dict[str, Any]) -> str:
        """Format design system as ASCII art for terminal display."""
        lines = []
        
        # Header
        lines.append("╔" + "═" * 58 + "╗")
        lines.append("║" + " " * 15 + "CYBRDESIGN SYSTEM v2" + " " * 22 + "║")
        lines.append("╠" + "═" * 58 + "╣")
        
        # Project info
        name = design_system.get('projectName', 'Unnamed Project')
        lines.append(f"║  📁 Project: {name[:43]:<43} ║")
        lines.append(f"║  🎨 Style: {design_system.get('style', 'Custom')[:45]:<45} ║")
        lines.append("╠" + "═" * 58 + "╣")
        
        # Colors
        lines.append("║  🎨 COLOR PALETTE                                      ║")
        lines.append("╟" + "─" * 58 + "╢")
        
        colors = design_system.get('colors', {})
        for key, value in list(colors.items())[:8]:
            if isinstance(value, str) and value.startswith('#'):
                # Show color swatch as block
                lines.append(f"║    {key[:20]:<20} {value:<7} ████████        ║")
        
        lines.append("╠" + "═" * 58 + "╣")
        
        # Typography
        lines.append("║  ✏️  TYPOGRAPHY                                        ║")
        lines.append("╟" + "─" * 58 + "╢")
        
        typography = design_system.get('typography', {})
        if typography:
            lines.append(f"║    Heading: {typography.get('headingFont', 'N/A'):<44} ║")
            lines.append(f"║    Body:    {typography.get('bodyFont', 'N/A'):<44} ║")
        
        lines.append("╠" + "═" * 58 + "╣")
        
        # Accessibility Score
        score = design_system.get('accessibilityScore', 0)
        score_bar = "█" * (score // 10) + "░" * ((100 - score) // 10)
        lines.append(f"║  ♿ Accessibility: {score}%  {score_bar:<26} ║")
        
        # Dark Mode
        if design_system.get('darkColors'):
            lines.append("║  🌙 Dark Mode: ✅ Generated                            ║")
        
        lines.append("╠" + "═" * 58 + "╣")
        lines.append("║  ✅ Ready for: Tailwind • CSS • React • Next.js       ║")
        lines.append("╚" + "═" * 58 + "╝")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_markdown(design_system: Dict[str, Any]) -> str:
        """Format design system as comprehensive Markdown documentation."""
        lines = []
        
        # Header
        lines.append(f"# {design_system.get('projectName', 'Design System')}")
        lines.append(f"\nGenerated by CybrDesign System Generator v2")
        lines.append(f"\n**Style:** {design_system.get('style', 'Custom')}")
        lines.append(f"**Generated:** {design_system.get('generatedAt', datetime.now().isoformat())}")
        
        # Accessibility Summary
        lines.append("\n---\n")
        lines.append("## ♿ Accessibility Report")
        
        a11y = design_system.get('accessibility', {})
        summary = a11y.get('summary', {})
        score = design_system.get('accessibilityScore', 0)
        
        lines.append(f"\n**Overall Score:** {score}/100")
        lines.append(f"\n- ✅ Pass: {summary.get('pass', 0)}")
        lines.append(f"- ⚠️ Warnings: {summary.get('warnings', 0)}")
        lines.append(f"- ❌ Failures: {summary.get('fail', 0)}")
        
        # Color Palette
        lines.append("\n---\n")
        lines.append("## 🎨 Color Palette")
        
        colors = design_system.get('colors', {})
        lines.append("\n### Light Mode")
        lines.append("\n| Token | Value | Preview |")
        lines.append("|-------|-------|---------|")
        for key, value in colors.items():
            if isinstance(value, str) and value.startswith('#'):
                lines.append(f"| {key} | `{value}` | ![{value}]({value}) |")
        
        # Dark Mode Colors
        dark_colors = design_system.get('darkColors', {})
        if dark_colors:
            lines.append("\n### Dark Mode (Auto-Generated)")
            lines.append("\n| Token | Value | Preview |")
            lines.append("|-------|-------|---------|")
            for key, value in dark_colors.items():
                if isinstance(value, str) and value.startswith('#'):
                    lines.append(f"| {key} | `{value}` | ![{value}]({value}) |")
        
        # Typography
        lines.append("\n---\n")
        lines.append("## ✏️ Typography")
        
        typography = design_system.get('typography', {})
        if typography:
            lines.append(f"\n**Heading Font:** {typography.get('headingFont', 'N/A')}")
            lines.append(f"**Body Font:** {typography.get('bodyFont', 'N/A')}")
            if 'Google Fonts URL' in typography:
                lines.append(f"\n**Google Fonts:** [{typography.get('headingFont')}]({typography.get('Google Fonts URL')})")
        
        # CSS Variables
        lines.append("\n---\n")
        lines.append("## 🎨 CSS Variables")
        lines.append("\n```css")
        lines.append(design_system.get('cssVariables', '/* No CSS generated */'))
        lines.append("```")
        
        # Tailwind Config
        lines.append("\n---\n")
        lines.append("## 🌊 Tailwind Config")
        lines.append("\n```typescript")
        lines.append(design_system.get('tailwindConfig', '// No config generated'))
        lines.append("```")
        
        # Component Recommendations
        lines.append("\n---\n")
        lines.append("## 📦 Recommended Components")
        
        recommendations = design_system.get('recommendations', {})
        
        if recommendations.get('component_libraries'):
            lines.append("\n### Component Libraries")
            for lib in recommendations['component_libraries'][:3]:
                lines.append(f"\n**{lib['name']}** (Score: {lib['score']})")
                lines.append(f"- {lib['description']}")
                lines.append(f"- Install: `{lib['install']}`")
        
        if recommendations.get('icon_libraries'):
            lines.append("\n### Icon Libraries")
            for lib in recommendations['icon_libraries'][:2]:
                lines.append(f"\n**{lib['name']}**")
                lines.append(f"- {lib['description']}")
                lines.append(f"- Install: `{lib['install']}`")
        
        if recommendations.get('animation_libraries'):
            lines.append("\n### Animation Libraries")
            for lib in recommendations['animation_libraries'][:2]:
                lines.append(f"\n**{lib['name']}** ({lib['complexity']})")
                lines.append(f"- {lib['description']}")
                lines.append(f"- Install: `{lib['install']}`")
        
        # Responsive Breakpoints
        lines.append("\n---\n")
        lines.append("## 📱 Responsive Breakpoints")
        lines.append("\n```css")
        lines.append("/* Mobile First Breakpoints */")
        lines.append("sm: 640px   /* Small devices */")
        lines.append("md: 768px   /* Tablets */")
        lines.append("lg: 1024px  /* Laptops */")
        lines.append("xl: 1280px  /* Desktops */")
        lines.append("2xl: 1536px /* Large screens */")
        lines.append("```")
        
        return "\n".join(lines)
    
    @staticmethod
    def format_json(design_system: Dict[str, Any]) -> str:
        """Format design system as JSON."""
        return json.dumps(design_system, indent=2)


# =============================================================================
# MASTER FILE GENERATOR
# =============================================================================

class MasterFileGenerator:
    """Generate comprehensive MASTER.md documentation."""
    
    @staticmethod
    def generate(design_system: Dict[str, Any]) -> str:
        """Generate complete MASTER.md content."""
        lines = []
        
        # Header
        lines.append(f"# {design_system.get('projectName', 'Design System')} - MASTER DOCUMENT")
        lines.append(f"\n> Generated by CybrDesign System Generator v2")
        lines.append(f"> Date: {design_system.get('generatedAt', datetime.now().isoformat())}")
        
        # Table of Contents
        lines.append("\n---\n")
        lines.append("## 📑 Table of Contents")
        lines.append("\n1. [Overview](#overview)")
        lines.append("2. [Color System](#color-system)")
        lines.append("3. [Typography](#typography)")
        lines.append("4. [Accessibility Report](#accessibility-report)")
        lines.append("5. [CSS Variables](#css-variables)")
        lines.append("6. [Tailwind Configuration](#tailwind-configuration)")
        lines.append("7. [Component Recommendations](#component-recommendations)")
        lines.append("8. [Responsive Design](#responsive-design)")
        lines.append("9. [Implementation Guide](#implementation-guide)")
        
        # Overview
        lines.append("\n---\n")
        lines.append("## 🎯 Overview")
        lines.append(f"\n**Project Name:** {design_system.get('projectName', 'N/A')}")
        lines.append(f"**Style Profile:** {design_system.get('style', 'N/A')}")
        lines.append(f"**Search Query:** {design_system.get('query', 'N/A')}")
        
        # Color System
        lines.append("\n---\n")
        lines.append("## 🎨 Color System")
        
        # Light mode colors
        lines.append("\n### Light Mode Palette")
        lines.append("\n| Token | Hex Value | Usage |")
        lines.append("|-------|-----------|-------|")
        
        colors = design_system.get('colors', {})
        for key, value in colors.items():
            if isinstance(value, str) and value.startswith('#'):
                lines.append(f"| `{key}` | `{value}` | {MasterFileGenerator._get_color_usage(key)} |")
        
        # Dark mode colors
        dark_colors = design_system.get('darkColors', {})
        if dark_colors:
            lines.append("\n### Dark Mode Palette (Auto-Generated)")
            lines.append("\n| Token | Light Value | Dark Value |")
            lines.append("|-------|-------------|------------|")
            for key in colors.keys():
                light_val = colors.get(key, '-')
                dark_val = dark_colors.get(key, '-')
                if isinstance(light_val, str) and light_val.startswith('#'):
                    lines.append(f"| `{key}` | `{light_val}` | `{dark_val}` |")
        
        # Typography
        lines.append("\n---\n")
        lines.append("## ✏️ Typography")
        
        typography = design_system.get('typography', {})
        if typography:
            lines.append(f"\n### Font Families")
            lines.append(f"\n- **Heading:** `{typography.get('headingFont', 'Inter')}`")
            lines.append(f"- **Body:** `{typography.get('bodyFont', 'Inter')}`")
            
            if 'Category' in typography:
                lines.append(f"\n### Pairing Category")
                lines.append(f"{typography.get('Category', 'N/A')}")
            
            if 'Mood/Style Keywords' in typography:
                lines.append(f"\n### Mood & Style")
                lines.append(f"{typography.get('Mood/Style Keywords', 'N/A')}")
            
            if 'CSS Import' in typography:
                lines.append("\n### CSS Import")
                lines.append(f"\n```css\n{typography.get('CSS Import')}\n```")
        
        # Typography Scale
        lines.append("\n### Type Scale")
        lines.append("\n| Level | Size | Usage |")
        lines.append("|-------|------|-------|")
        lines.append("| H1 | 3rem (48px) | Page titles |")
        lines.append("| H2 | 2.25rem (36px) | Section headers |")
        lines.append("| H3 | 1.875rem (30px) | Subsection headers |")
        lines.append("| H4 | 1.5rem (24px) | Card titles |")
        lines.append("| H5 | 1.25rem (20px) | Small headers |")
        lines.append("| Body | 1rem (16px) | Paragraph text |")
        lines.append("| Small | 0.875rem (14px) | Captions, meta |")
        lines.append("| XSmall | 0.75rem (12px) | Labels |")
        
        # Accessibility Report
        lines.append("\n---\n")
        lines.append("## ♿ Accessibility Report")
        
        score = design_system.get('accessibilityScore', 0)
        lines.append(f"\n### Overall Score: {score}/100")
        
        # Score visualization
        filled = score // 10
        empty = 10 - filled
        bar = "█" * filled + "░" * empty
        lines.append(f"\n```")
        lines.append(f"{bar} {score}%")
        lines.append("```")
        
        a11y = design_system.get('accessibility', {})
        summary = a11y.get('summary', {})
        
        lines.append(f"\n- ✅ **Passing:** {summary.get('pass', 0)} combinations")
        lines.append(f"- ⚠️ **Warnings:** {summary.get('warnings', 0)} combinations")
        lines.append(f"- ❌ **Failures:** {summary.get('fail', 0)} combinations")
        
        # WCAG Results
        checks = a11y.get('checks', [])
        failures = [c for c in checks if c.get('severity') == 'error']
        
        if failures:
            lines.append("\n### Contrast Failures")
            lines.append("\n| Background | Text | Ratio | Required |")
            lines.append("|------------|------|-------|----------|")
            for fail in failures[:10]:  # Show first 10
                bg = fail.get('background', {})
                text = fail.get('text', {})
                ratio = fail.get('ratio', 0)
                lines.append(f"| `{bg.get('key', '-')}` | `{text.get('key', '-')}` | {ratio}:1 | 4.5:1 |")
        
        # CSS Variables
        lines.append("\n---\n")
        lines.append("## 🎨 CSS Variables")
        lines.append("\n```css")
        lines.append(design_system.get('cssVariables', '/* No CSS generated */'))
        lines.append("```")
        
        # Tailwind Config
        lines.append("\n---\n")
        lines.append("## 🌊 Tailwind Configuration")
        lines.append("\nSave this as `tailwind.config.ts`:")
        lines.append("\n```typescript")
        lines.append(design_system.get('tailwindConfig', '// No config generated'))
        lines.append("```")
        
        # Component Recommendations
        lines.append("\n---\n")
        lines.append("## 📦 Component Recommendations")
        
        recommendations = design_system.get('recommendations', {})
        
        if recommendations.get('component_libraries'):
            lines.append("\n### Recommended Component Libraries")
            for i, lib in enumerate(recommendations['component_libraries'][:3], 1):
                lines.append(f"\n#### {i}. {lib['name']}")
                lines.append(f"**Match Score:** {lib['score']}/100  ")
                lines.append(f"**Description:** {lib['description']}")
                lines.append(f"\n**Installation:**")
                lines.append(f"```bash\n{lib['install']}\n```")
                lines.append(f"\n**Usage:**")
                lines.append(f"```tsx\n{lib['components']}\n```")
        
        if recommendations.get('icon_libraries'):
            lines.append("\n### Recommended Icon Libraries")
            for i, lib in enumerate(recommendations['icon_libraries'][:2], 1):
                lines.append(f"\n#### {i}. {lib['name']}")
                lines.append(f"{lib['description']}")
                lines.append(f"\n```bash\n{lib['install']}\n```")
        
        if recommendations.get('animation_libraries'):
            lines.append("\n### Recommended Animation Libraries")
            for i, lib in enumerate(recommendations['animation_libraries'][:2], 1):
                lines.append(f"\n#### {i}. {lib['name']} ({lib['complexity']})")
                lines.append(f"{lib['description']}")
                lines.append(f"\n```bash\n{lib['install']}\n```")
        
        # Responsive Design
        lines.append("\n---\n")
        lines.append("## 📱 Responsive Design")
        lines.append("\n### Breakpoints")
        lines.append("\n| Breakpoint | Width | Target |")
        lines.append("|------------|-------|--------|")
        lines.append("| `sm` | 640px | Large phones |")
        lines.append("| `md` | 768px | Tablets |")
        lines.append("| `lg` | 1024px | Laptops |")
        lines.append("| `xl` | 1280px | Desktops |")
        lines.append("| `2xl` | 1536px | Large screens |")
        
        lines.append("\n### Container Sizes")
        lines.append("\n| Class | Max Width |")
        lines.append("|-------|-----------|")
        lines.append("| `.container-sm` | 640px |")
        lines.append("| `.container-md` | 768px |")
        lines.append("| `.container-lg` | 1024px |")
        lines.append("| `.container-xl` | 1280px |")
        lines.append("| `.container-full` | 100% |")
        
        # Implementation Guide
        lines.append("\n---\n")
        lines.append("## 🚀 Implementation Guide")
        lines.append("\n### Quick Start")
        lines.append("\n1. **Install Tailwind CSS**")
        lines.append("   ```bash")
        lines.append("   npm install -D tailwindcss postcss autoprefixer")
        lines.append("   npx tailwindcss init -p")
        lines.append("   ```")
        
        lines.append("\n2. **Copy the Tailwind Config** from above into `tailwind.config.ts`")
        
        lines.append("\n3. **Add CSS Variables** to your global CSS")
        lines.append("   ```css")
        lines.append("   @import 'tailwindcss/base';")
        lines.append("   @import 'tailwindcss/components';")
        lines.append("   @import 'tailwindcss/utilities';")
        lines.append("   ")
        lines.append("   /* Paste CSS Variables here */")
        lines.append("   ```")
        
        lines.append("\n4. **Install Component Library** (optional)")
        top_lib = recommendations.get('component_libraries', [{}])[0]
        if top_lib:
            lines.append(f"   ```bash")
            lines.append(f"   {top_lib.get('install', '# No library selected')}")
            lines.append(f"   ```")
        
        lines.append("\n### Dark Mode Support")
        lines.append("\nThis design system includes auto-generated dark mode.")
        lines.append("Add `dark` class to `<html>` or use system preference.")
        
        lines.append("\n### Accessibility Notes")
        lines.append(f"\n- Overall accessibility score: **{score}%**")
        if score >= 90:
            lines.append("- ✅ Excellent accessibility compliance")
        elif score >= 70:
            lines.append("- ⚠️ Good accessibility with minor issues")
        else:
            lines.append("- ❌ Accessibility issues need attention")
        
        lines.append("\n---\n")
        lines.append("*Generated by CybrDesign System Generator v2*")
        
        return "\n".join(lines)
    
    @staticmethod
    def _get_color_usage(key: str) -> str:
        """Get usage description for a color token."""
        usage_map = {
            'background': 'Page background',
            'foreground': 'Primary text',
            'primary': 'Primary buttons, links',
            'secondary': 'Secondary actions',
            'accent': 'Highlights, CTAs',
            'muted': 'Subtle backgrounds',
            'border': 'Dividers, borders',
            'card': 'Card backgrounds',
            'destructive': 'Errors, delete actions',
        }
        key_lower = key.lower().replace(' ', '')
        for k, v in usage_map.items():
            if k in key_lower:
                return v
        return 'General UI'


# =============================================================================
# MAIN DESIGN SYSTEM GENERATOR
# =============================================================================

def generate_design_system(
    query: str,
    project_name: str,
    output_format: str = "markdown",
    persist: bool = True,
    page: int = 1,
    output_dir: str = None,
    include_dark_mode: bool = True,
    include_tailwind: bool = True,
    include_css: bool = True
) -> Dict[str, Any]:
    """
    Generate a comprehensive design system based on search query.
    
    Args:
        query: Search query for design inspiration (e.g., "saas", "ecommerce")
        project_name: Name of the project
        output_format: Output format ("ascii", "markdown", "json", "tailwind", "css")
        persist: Whether to save files to disk
        page: Page number for pagination
        output_dir: Directory to save output files
        include_dark_mode: Generate dark mode palette
        include_tailwind: Generate Tailwind config
        include_css: Generate CSS variables
    
    Returns:
        Dictionary containing the complete design system
    """
    
    # Initialize output directory
    if output_dir is None:
        output_dir = os.path.join(os.path.dirname(__file__), "..", "..", "output")
    output_dir = os.path.abspath(output_dir)
    os.makedirs(output_dir, exist_ok=True)
    
    # Search for relevant data
    search_results = search(query=query, domain="design", limit=20)
    
    # Load data from JSON files
    colors_data = _load_json_data("colors.json")
    typography_data = _load_json_data("typography.json")
    styles_data = _load_json_data("styles.json")
    icons_data = _load_json_data("icons.json")
    
    # Select best matching data based on query
    selected_colors = _select_best_match(colors_data, query, 'Product Type')
    selected_typography = _select_best_match(typography_data, query, 'Best For')
    selected_style = _select_best_match(styles_data, query, 'Style Category')
    
    # Build color palette
    color_palette = _extract_colors(selected_colors) if selected_colors else _get_default_colors()
    
    # Generate dark mode palette
    dark_palette = {}
    if include_dark_mode:
        dark_palette = DarkModeGenerator.generate_dark_palette(color_palette)
    
    # Build typography config
    typography_config = _extract_typography(selected_typography) if selected_typography else _get_default_typography()
    
    # Build style metadata
    style_info = selected_style.get('Style Category', 'Modern') if selected_style else 'Modern'
    style_keywords = selected_style.get('Keywords', '').split(', ') if selected_style else ['modern', 'clean']
    
    # Run accessibility checks
    accessibility_checker = AccessibilityChecker(color_palette)
    accessibility_report = accessibility_checker.check_all_combinations()
    accessibility_score = accessibility_checker.get_score()
    
    # Generate component recommendations
    recommendations = ComponentRecommender.get_recommendations(style_keywords)
    
    # Generate CSS variables
    css_vars = ""
    if include_css:
        temp_ds = {
            'colors': color_palette,
            'darkColors': dark_palette,
            'typography': typography_config
        }
        css_vars = CSSVariablesGenerator.generate_variables(temp_ds, include_dark=include_dark_mode)
    
    # Generate Tailwind config
    tailwind_config = ""
    if include_tailwind:
        temp_ds = {
            'colors': color_palette,
            'typography': typography_config
        }
        tailwind_config = TailwindConfigGenerator.generate_config(temp_ds)
    
    # Build complete design system object
    design_system = {
        "projectName": project_name,
        "query": query,
        "style": style_info,
        "generatedAt": datetime.now().isoformat(),
        "colors": color_palette,
        "darkColors": dark_palette if include_dark_mode else {},
        "typography": typography_config,
        "accessibility": accessibility_report,
        "accessibilityScore": accessibility_score,
        "recommendations": recommendations,
        "cssVariables": css_vars,
        "tailwindConfig": tailwind_config,
        "responsiveBreakpoints": {
            "sm": "640px",
            "md": "768px",
            "lg": "1024px",
            "xl": "1280px",
            "2xl": "1536px"
        },
        "searchResults": {
            "count": search_results.get('count', 0),
            "files": ['colors.json', 'typography.json', 'styles.json', 'icons.json']
        }
    }
    
    # Generate output
    output_content = _generate_output(design_system, output_format)
    
    # Persist files if requested
    if persist:
        _persist_files(design_system, output_dir, output_format, output_content)
    
    return {
        "designSystem": design_system,
        "output": output_content,
        "outputPath": output_dir if persist else None,
        "filesGenerated": _get_generated_files(output_dir) if persist else []
    }


def _load_json_data(filename: str) -> List[Dict]:
    """Load data from JSON file."""
    filepath = os.path.join(DATA_DIR, filename)
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError) as e:
        print(f"Warning: Could not load {filename}: {e}")
        return []


def _select_best_match(data: List[Dict], query: str, match_key: str) -> Optional[Dict]:
    """Select the best matching item from data based on query."""
    if not data:
        return None
    
    query_lower = query.lower()
    query_terms = query_lower.split()
    
    best_match = None
    best_score = 0
    
    for item in data:
        score = 0
        
        # Check primary match key
        if match_key in item:
            match_value = str(item[match_key]).lower()
            if query_lower in match_value:
                score += 50
            for term in query_terms:
                if term in match_value:
                    score += 20
        
        # Check keywords if available
        if 'Keywords' in item:
            keywords = str(item['Keywords']).lower()
            for term in query_terms:
                if term in keywords:
                    score += 15
        
        # Check other text fields
        for key, value in item.items():
            if isinstance(value, str):
                value_lower = value.lower()
                if query_lower in value_lower:
                    score += 10
        
        if score > best_score:
            best_score = score
            best_match = item
    
    # Return first item if no good match found
    return best_match if best_match else (data[0] if data else None)


def _extract_colors(color_data: Dict) -> Dict[str, str]:
    """Extract color palette from data."""
    color_keys = [
        'Primary', 'On Primary', 'Secondary', 'On Secondary',
        'Accent', 'On Accent', 'Background', 'Foreground',
        'Card', 'Card Foreground', 'Muted', 'Muted Foreground',
        'Border', 'Destructive', 'On Destructive', 'Ring'
    ]
    
    palette = {}
    for key in color_keys:
        if key in color_data:
            value = color_data[key]
            if isinstance(value, str) and value.startswith('#'):
                palette[key.replace(' ', '')] = value
    
    return palette


def _extract_typography(typo_data: Dict) -> Dict[str, str]:
    """Extract typography config from data."""
    return {
        'headingFont': typo_data.get('Heading Font', 'Inter'),
        'bodyFont': typo_data.get('Body Font', 'Inter'),
        'category': typo_data.get('Category', 'Sans + Sans'),
        'mood': typo_data.get('Mood/Style Keywords', ''),
        'googleFontsURL': typo_data.get('Google Fonts URL', ''),
        'cssImport': typo_data.get('CSS Import', ''),
        'tailwindConfig': typo_data.get('Tailwind Config', '')
    }


def _get_default_colors() -> Dict[str, str]:
    """Get default color palette."""
    return {
        'Background': '#F8FAFC',
        'Foreground': '#1E293B',
        'Primary': '#2563EB',
        'OnPrimary': '#FFFFFF',
        'Secondary': '#3B82F6',
        'OnSecondary': '#FFFFFF',
        'Accent': '#EA580C',
        'OnAccent': '#FFFFFF',
        'Card': '#FFFFFF',
        'CardForeground': '#1E293B',
        'Muted': '#E9EFF8',
        'MutedForeground': '#64748B',
        'Border': '#E2E8F0',
        'Destructive': '#DC2626',
        'OnDestructive': '#FFFFFF',
        'Ring': '#2563EB'
    }


def _get_default_typography() -> Dict[str, str]:
    """Get default typography config."""
    return {
        'headingFont': 'Inter',
        'bodyFont': 'Inter',
        'category': 'Sans + Sans',
        'mood': 'minimal, clean, swiss, functional',
        'googleFontsURL': 'https://fonts.google.com/share?selection.family=Inter:wght@300;400;500;600;700',
        'cssImport': "@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');",
        'tailwindConfig': "fontFamily: { sans: ['Inter', 'sans-serif'] }"
    }


def _generate_output(design_system: Dict[str, Any], output_format: str) -> str:
    """Generate output in specified format."""
    formatters = {
        'ascii': OutputFormatter.format_ascii,
        'markdown': OutputFormatter.format_markdown,
        'json': OutputFormatter.format_json
    }
    
    formatter = formatters.get(output_format, OutputFormatter.format_markdown)
    return formatter(design_system)


def _persist_files(design_system: Dict[str, Any], output_dir: str, 
                   primary_format: str, primary_content: str) -> None:
    """Persist design system files to disk."""
    project_name = design_system.get('projectName', 'design-system')
    safe_name = "".join(c if c.isalnum() or c in '-_' else '-' for c in project_name).lower()
    
    # Create project subdirectory
    project_dir = os.path.join(output_dir, safe_name)
    os.makedirs(project_dir, exist_ok=True)
    
    # Save MASTER.md
    master_content = MasterFileGenerator.generate(design_system)
    master_path = os.path.join(project_dir, "MASTER.md")
    with open(master_path, 'w', encoding='utf-8') as f:
        f.write(master_content)
    
    # Save primary output
    format_ext = {
        'ascii': '.txt',
        'markdown': '.md',
        'json': '.json'
    }
    ext = format_ext.get(primary_format, '.md')
    output_path = os.path.join(project_dir, f"design-system{ext}")
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(primary_content)
    
    # Save Tailwind config
    if design_system.get('tailwindConfig'):
        tailwind_path = os.path.join(project_dir, "tailwind.config.ts")
        with open(tailwind_path, 'w', encoding='utf-8') as f:
            f.write(design_system['tailwindConfig'])
    
    # Save CSS variables
    if design_system.get('cssVariables'):
        css_path = os.path.join(project_dir, "variables.css")
        with open(css_path, 'w', encoding='utf-8') as f:
            f.write(design_system['cssVariables'])
    
    # Save JSON export
    json_path = os.path.join(project_dir, "tokens.json")
    with open(json_path, 'w', encoding='utf-8') as f:
        json.dump(design_system, indent=2, fp=f)


def _get_generated_files(output_dir: str) -> List[str]:
    """Get list of generated files."""
    files = []
    for root, _, filenames in os.walk(output_dir):
        for filename in filenames:
            files.append(os.path.join(root, filename))
    return files


# =============================================================================
# CLI ENTRY POINT
# =============================================================================

if __name__ == "__main__":
    import sys
    
    # Simple CLI interface
    if len(sys.argv) < 3:
        print("Usage: python design_system.py <query> <project_name> [format] [output_dir]")
        print("\nExample:")
        print("  python design_system.py saas 'MySaaSApp' markdown ./output")
        sys.exit(1)
    
    query = sys.argv[1]
    project_name = sys.argv[2]
    output_format = sys.argv[3] if len(sys.argv) > 3 else "markdown"
    output_dir = sys.argv[4] if len(sys.argv) > 4 else None
    
    result = generate_design_system(
        query=query,
        project_name=project_name,
        output_format=output_format,
        persist=True,
        output_dir=output_dir
    )
    
    print(result['output'])
    print(f"\n✅ Design system generated!")
    if result['outputPath']:
        print(f"📁 Files saved to: {result['outputPath']}")
    print(f"📄 Generated files: {', '.join([os.path.basename(f) for f in result['filesGenerated']])}")