#!/usr/bin/env python3
"""
CybrDesign Design System Generator
Generates design tokens, color palettes, and component configurations.
"""

import json
import argparse
import sys
from pathlib import Path
from typing import Dict, List, Any, Optional
import colorsys


def generate_color_scale(base_hue: float, saturation: float, name: str) -> Dict[str, str]:
    """Generate an 11-step color scale from a base hue."""
    shades = {}
    lightness_values = [0.97, 0.94, 0.87, 0.77, 0.66, 0.55, 0.46, 0.38, 0.31, 0.24, 0.15]
    
    for i, light in enumerate(lightness_values):
        shade = 50 if i == 0 else i * 100
        if shade == 1000:
            shade = 950
        
        # Convert HSL to hex
        rgb = colorsys.hls_to_rgb(base_hue / 360, light, saturation)
        hex_color = '#{:02x}{:02x}{:02x}'.format(
            int(rgb[0] * 255),
            int(rgb[1] * 255),
            int(rgb[2] * 255)
        )
        shades[str(shade)] = hex_color
    
    return shades


def generate_palette_from_seed(seed_color: str) -> Dict[str, Any]:
    """Generate a complete color palette from a seed color."""
    # Parse seed color
    seed_color = seed_color.lstrip('#')
    r = int(seed_color[0:2], 16) / 255
    g = int(seed_color[2:4], 16) / 255
    b = int(seed_color[4:6], 16) / 255
    
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    hue = h * 360
    saturation = s
    
    return {
        "primary": generate_color_scale(hue, saturation, "primary"),
        "secondary": generate_color_scale((hue + 30) % 360, max(0.3, saturation - 0.1), "secondary"),
        "accent": generate_color_scale((hue + 180) % 360, saturation, "accent")
    }


def export_tailwind_config(data: Dict[str, Any], output_path: str) -> None:
    """Export design tokens as Tailwind config."""
    config = {
        "theme": {
            "extend": {
                "colors": data.get("colors", {}),
                "fontFamily": data.get("typography", {}).get("families", {}),
                "fontSize": data.get("typography", {}).get("sizes", {}),
                "spacing": data.get("spacing", {}),
                "borderRadius": data.get("borderRadius", {}),
                "boxShadow": data.get("shadows", {})
            }
        }
    }
    
    with open(output_path, 'w') as f:
        json.dump(config, f, indent=2)
    
    print(f"Tailwind config exported to {output_path}")


def export_css_variables(data: Dict[str, Any], output_path: str) -> None:
    """Export design tokens as CSS variables."""
    lines = [":root {"]
    
    # Colors
    for color_name, shades in data.get("colors", {}).items():
        if isinstance(shades, dict):
            for shade, value in shades.items():
                if isinstance(value, dict):
                    continue
                lines.append(f"  --color-{color_name}-{shade}: {value};")
    
    # Typography
    for family_name, fonts in data.get("typography", {}).get("families", {}).items():
        lines.append(f"  --font-{family_name}: {', '.join(fonts)};")
    
    # Spacing
    for space_name, value in data.get("spacing", {}).items():
        lines.append(f"  --space-{space_name}: {value};")
    
    lines.append("}")
    
    with open(output_path, 'w') as f:
        f.write('\n'.join(lines))
    
    print(f"CSS variables exported to {output_path}")


def main():
    parser = argparse.ArgumentParser(
        description="CybrDesign - Design System Generator"
    )
    parser.add_argument(
        "action",
        choices=["generate", "export"],
        help="Action to perform"
    )
    parser.add_argument(
        "--seed",
        type=str,
        help="Seed color for palette generation (hex)"
    )
    parser.add_argument(
        "--format",
        choices=["tailwind", "css", "json"],
        help="Export format"
    )
    parser.add_argument(
        "--output",
        type=str,
        help="Output file path"
    )
    parser.add_argument(
        "--input",
        type=str,
        help="Input design tokens file"
    )
    
    args = parser.parse_args()
    
    if args.action == "generate":
        seed = args.seed or "#0ea5e9"
        palette = generate_palette_from_seed(seed)
        print(json.dumps(palette, indent=2))
    
    elif args.action == "export":
        if not args.input:
            print("Error: --input is required for export", file=sys.stderr)
            sys.exit(1)
        
        with open(args.input, 'r') as f:
            data = json.load(f)
        
        if args.format == "tailwind":
            export_tailwind_config(data, args.output or "tailwind.config.json")
        elif args.format == "css":
            export_css_variables(data, args.output or "design-tokens.css")
        elif args.format == "json":
            with open(args.output or "design-system.json", 'w') as f:
                json.dump(data, f, indent=2)
            print(f"JSON exported to {args.output or 'design-system.json'}")


if __name__ == "__main__":
    main()
