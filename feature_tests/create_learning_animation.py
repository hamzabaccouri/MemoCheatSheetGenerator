"""
Learning Progress Animation Generator - Palais Mental Style
Creates a GIF with proper 3D glass bubbles matching the original design.
"""

import os
import math
from PIL import Image, ImageDraw, ImageFont

# Configuration
OUTPUT_DIR = "feature_tests"
FRAME_WIDTH = 800
FRAME_HEIGHT = 500
BACKGROUND_COLOR = (242, 244, 248)

# Math operations bricks (from original image)
INITIAL_BRICKS = [
    # (x, y, radius, label, initial_state)
    # Green completed (top left)
    (100, 90, 32, "Priorités\nopératoires", "green"),
    (180, 120, 30, "Multiplication\ndivision", "green"),
    
    # Gray pending bricks
    (70, 180, 28, "Addition\nsoustraction", "gray"),
    (70, 270, 26, "Fractions", "gray"),
    
    # Main active brick (yellow/gold)
    (180, 300, 50, "Pourcentages", "yellow"),
    
    # More gray bricks
    (300, 130, 26, "Proportionnalité", "gray"),
    (360, 180, 24, "Ratios", "gray"),
    (340, 240, 22, "Écart", "gray"),
    (320, 310, 26, "Moyenne", "gray"),
    (360, 380, 24, "KPI : taux\nde service", "gray"),
    
    # Right side gray bricks
    (460, 100, 24, "Arrondis", "gray"),
    (540, 120, 22, "Règle de\ntrois", "gray"),
    (500, 190, 24, "Taux\nd'évolution", "gray"),
    (540, 270, 26, "Pareto\n80/20", "gray"),
]

# NEW concept bricks with ORGANIC positions (not circular)
# Format: (x_offset, y_offset, radius, label) - positions relative to center
NEW_BRICKS = [
    (-120, -100, 30, "Statistiques\ndescriptives"),
    (80, -120, 28, "Probabilités"),
    (180, -40, 26, "Analyse\nde données"),
    (160, 80, 28, "Modélisation"),
    (60, 150, 26, "Prévision\ntendances"),
    (-80, 120, 24, "Optimisation"),
    (-160, 40, 28, "Simulations"),
    (-140, -30, 24, "Machine\nLearning"),
]


def get_font(size=10):
    """Get a font."""
    try:
        return ImageFont.truetype("arial.ttf", size)
    except:
        return ImageFont.load_default()


def draw_3d_bubble(draw, x, y, radius, color_type="gray", label=""):
    """
    Draw a 3D glass bubble matching the Palais Mental style.
    Has proper gradient shading for 3D effect.
    """
    
    # Color definitions for 3D effect
    if color_type == "green":
        # Green completed bubble
        outer_color = (60, 160, 80)
        mid_color = (90, 190, 110)
        inner_color = (130, 210, 150)
        highlight_color = (200, 240, 210)
        text_color = (255, 255, 255)
        edge_color = (50, 140, 70)
    elif color_type == "yellow":
        # Yellow/gold active bubble (glowing)
        outer_color = (220, 160, 40)
        mid_color = (240, 190, 70)
        inner_color = (255, 220, 120)
        highlight_color = (255, 245, 200)
        text_color = (80, 60, 20)
        edge_color = (200, 140, 30)
    else:
        # Gray pending bubble - 3D glass look
        outer_color = (160, 165, 175)
        mid_color = (190, 195, 205)
        inner_color = (215, 220, 230)
        highlight_color = (245, 248, 255)
        text_color = (80, 85, 95)
        edge_color = (140, 145, 155)
    
    # Draw 3D gradient sphere (outer to inner)
    # Layer 1: Outer edge (darkest)
    draw.ellipse(
        (x - radius, y - radius, x + radius, y + radius),
        fill=outer_color,
        outline=edge_color,
        width=1
    )
    
    # Layer 2: Middle gradient
    r2 = radius * 0.85
    offset_y = radius * 0.05  # Slightly offset for 3D
    draw.ellipse(
        (x - r2, y - r2 + offset_y, x + r2, y + r2 + offset_y),
        fill=mid_color
    )
    
    # Layer 3: Inner lighter area
    r3 = radius * 0.65
    draw.ellipse(
        (x - r3, y - r3 + offset_y * 2, x + r3, y + r3 + offset_y * 2),
        fill=inner_color
    )
    
    # Layer 4: Top highlight (specular)
    h_radius_x = radius * 0.35
    h_radius_y = radius * 0.2
    hx = x - radius * 0.2
    hy = y - radius * 0.35
    draw.ellipse(
        (hx - h_radius_x, hy - h_radius_y, hx + h_radius_x, hy + h_radius_y),
        fill=highlight_color
    )
    
    # Small secondary highlight
    h2_radius = radius * 0.1
    h2x = x + radius * 0.1
    h2y = y - radius * 0.5
    draw.ellipse(
        (h2x - h2_radius, h2y - h2_radius, h2x + h2_radius, h2y + h2_radius),
        fill=(255, 255, 255)
    )
    
    # Draw checkmark for green bubbles
    if color_type == "green":
        check_size = radius * 0.35
        cx, cy = x, y - radius * 0.15
        points = [
            (cx - check_size * 0.4, cy + check_size * 0.1),
            (cx - check_size * 0.05, cy + check_size * 0.4),
            (cx + check_size * 0.45, cy - check_size * 0.25)
        ]
        draw.line(points, fill=(255, 255, 255), width=max(2, int(radius * 0.1)))
    
    # Draw label text
    if label:
        font = get_font(9 if radius < 30 else 10)
        lines = label.split("\n")
        
        # Position text below sphere for small ones, inside for larger
        if radius >= 40:
            # Inside sphere
            total_height = len(lines) * 12
            text_y = y - total_height // 2 + radius * 0.1
        else:
            # Below sphere
            text_y = y + radius + 4
        
        for line in lines:
            bbox = draw.textbbox((0, 0), line, font=font)
            text_width = bbox[2] - bbox[0]
            text_x = x - text_width // 2
            
            if radius >= 40:
                # White text inside
                draw.text((text_x, text_y), line, fill=text_color, font=font)
            else:
                # Dark text below
                draw.text((text_x, text_y), line, fill=(70, 75, 85), font=font)
            text_y += 12


def draw_connections(draw, bricks, center_idx=4):
    """Draw thin connecting lines between bubbles."""
    center = bricks[center_idx]
    line_color = (195, 200, 210)
    
    for i, brick in enumerate(bricks):
        if i != center_idx:
            draw.line(
                [(brick[0], brick[1]), (center[0], center[1])],
                fill=line_color,
                width=1
            )


def create_frame(bricks, frame_type="normal", progress=0, completed_pos=None):
    """Create a single animation frame."""
    img = Image.new("RGB", (FRAME_WIDTH, FRAME_HEIGHT), BACKGROUND_COLOR)
    draw = ImageDraw.Draw(img)
    
    # Gradient background
    for y_pos in range(FRAME_HEIGHT):
        blend = y_pos / FRAME_HEIGHT
        r = int(242 - blend * 5)
        g = int(244 - blend * 3)
        b = int(248 - blend * 2)
        draw.line([(0, y_pos), (FRAME_WIDTH, y_pos)], fill=(r, g, b))
    
    # Header
    font_title = get_font(14)
    font_sub = get_font(10)
    draw.text((20, 12), "PALAIS MENTAL", fill=(70, 75, 85), font=font_title)
    draw.text((130, 14), "— COGNITION ACTIVE", fill=(140, 145, 155), font=font_sub)
    
    if frame_type == "showing_new":
        # Show completed sphere (small, in corner) + new bricks in organic layout
        
        # Draw completed sphere in top-left corner (small)
        completed_x, completed_y = 60, 80
        draw_3d_bubble(draw, completed_x, completed_y, 35, "green", "Opérations\n(complet)")
        
        # Draw new concept bricks using ORGANIC positions (not circular)
        cx, cy = 420, 260  # Center of new bricks area
        
        # Draw connections first (behind bubbles)
        if progress > 0.3:
            for (ox, oy, r, label) in NEW_BRICKS:
                new_x = int(cx + ox * progress)
                new_y = int(cy + oy * progress)
                draw.line([(new_x, new_y), (cx, cy)], fill=(195, 200, 210), width=1)
        
        # Draw new bricks with organic positions
        for (ox, oy, r, label) in NEW_BRICKS:
            new_x = int(cx + ox * progress)
            new_y = int(cy + oy * progress)
            new_radius = int(r * progress)
            
            if new_radius > 8:
                show_label = label if progress > 0.5 else ""
                draw_3d_bubble(draw, new_x, new_y, new_radius, "gray", show_label)
        
        # Connection from completed to new area
        draw.line([(completed_x + 35, completed_y + 20), (cx - 100, cy - 80)], 
                  fill=(150, 200, 160), width=2)
    
    elif frame_type == "merging":
        # Bricks moving towards center
        cx, cy = 300, 250
        
        for brick in bricks:
            bx, by, br, bl, bc = brick
            # Move towards center
            new_x = int(bx + (cx - bx) * progress)
            new_y = int(by + (cy - by) * progress)
            new_r = int(br * (1 - progress * 0.5))
            
            if new_r > 5:
                show_label = bl if progress < 0.4 else ""
                draw_3d_bubble(draw, new_x, new_y, new_r, bc, show_label)
    
    elif frame_type == "merged":
        # Single large green sphere
        draw_3d_bubble(draw, 300, 250, 70, "green", "Opérations\nmathématiques")
    
    else:  # normal
        # Draw connections first
        draw_connections(draw, bricks)
        
        # Draw all bricks
        for brick in bricks:
            bx, by, br, bl, bc = brick
            draw_3d_bubble(draw, bx, by, br, bc, bl)
    
    return img


def generate_animation():
    """Generate the complete animation."""
    frames = []
    fps = 12
    
    # Initialize bricks
    current_bricks = [list(b) for b in INITIAL_BRICKS]
    
    # Phase 1: Initial state (1.5 sec)
    print("Phase 1: Initial state...")
    for _ in range(int(fps * 1.5)):
        frames.append(create_frame(current_bricks))
    
    # Phase 2: Turn bricks green one by one
    print("Phase 2: Completing bricks...")
    gray_indices = [i for i, b in enumerate(current_bricks) if b[4] == "gray"]
    yellow_idx = [i for i, b in enumerate(current_bricks) if b[4] == "yellow"][0]
    
    for idx in gray_indices + [yellow_idx]:
        current_bricks[idx][4] = "green"
        for _ in range(int(fps * 0.25)):
            frames.append(create_frame(current_bricks))
    
    # Phase 3: All green pause (1 sec)
    print("Phase 3: All complete...")
    for _ in range(fps):
        frames.append(create_frame(current_bricks))
    
    # Phase 4: Merge animation (1.5 sec)
    print("Phase 4: Merging...")
    merge_frames = int(fps * 1.5)
    for step in range(merge_frames):
        progress = step / merge_frames
        progress = 0.5 * (1 - math.cos(progress * math.pi))
        frames.append(create_frame(current_bricks, "merging", progress))
    
    # Phase 5: Merged state (1 sec)
    print("Phase 5: Merged...")
    for _ in range(fps):
        frames.append(create_frame(current_bricks, "merged"))
    
    # Phase 6: New bricks appear (2 sec)
    print("Phase 6: New concepts appearing...")
    expand_frames = int(fps * 2)
    for step in range(expand_frames):
        progress = step / expand_frames
        progress = 1 - (1 - progress) ** 2
        frames.append(create_frame(current_bricks, "showing_new", progress))
    
    # Phase 7: Final hold (2 sec)
    print("Phase 7: Final...")
    for _ in range(fps * 2):
        frames.append(create_frame(current_bricks, "showing_new", 1.0))
    
    return frames


def save_gif(frames, output_path, duration=83):
    """Save as GIF."""
    print(f"Saving GIF ({len(frames)} frames)...")
    frames[0].save(
        output_path,
        save_all=True,
        append_images=frames[1:],
        duration=duration,
        loop=0,
        optimize=True
    )
    print(f"Saved: {output_path}")


if __name__ == "__main__":
    print("Generating Palais Mental Animation...")
    
    frames = generate_animation()
    output_path = os.path.join(OUTPUT_DIR, "learning_progress.gif")
    save_gif(frames, output_path)
    
    print(f"\nDone! {len(frames)} frames, ~{len(frames) * 0.083:.1f}s")
