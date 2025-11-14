#!/usr/bin/env python3
"""Generate synthetic sample images for testing."""
import cv2
import numpy as np
from pathlib import Path
import random


def create_tyre_background(width=1536, height=768):
    """Create a tyre sidewall background."""
    bg = np.ones((height, width, 3), dtype=np.uint8) * 40
    # Add some texture
    noise = np.random.normal(0, 15, (height, width, 3))
    bg = np.clip(bg + noise, 0, 255).astype(np.uint8)
    # Add some horizontal lines (tread pattern)
    for y in range(0, height, 50):
        cv2.line(bg, (0, y), (width, y), (50, 50, 50), 2)
    return bg


def draw_yellow_dot(image, center, radius=40, quality='good'):
    """Draw a yellow paint dot."""
    x, y = center
    color = (0, 200, 220)  # BGR: yellow

    if quality == 'good':
        cv2.circle(image, (x, y), radius, color, -1)
    elif quality == 'partial':
        # Draw with a gap
        for angle in range(0, 270, 5):
            rad = np.radians(angle)
            px = int(x + radius * np.cos(rad))
            py = int(y + radius * np.sin(rad))
            cv2.circle(image, (px, py), 3, color, -1)
    elif quality == 'smeared':
        # Elongated
        cv2.ellipse(image, (x, y), (radius, int(radius * 1.5)), 0, 0, 360, color, -1)
        # Add overspray
        cv2.circle(image, (x + radius + 10, y), 10, color, -1)
    elif quality == 'faded':
        # Lower saturation
        faded_color = (0, 120, 150)
        cv2.circle(image, (x, y), radius, faded_color, -1)

    return image


def draw_red_dot(image, center, radius=40, quality='good'):
    """Draw a red paint dot."""
    x, y = center
    color = (0, 0, 220)  # BGR: red

    if quality == 'good':
        cv2.circle(image, (x, y), radius, color, -1)
    elif quality == 'partial':
        for angle in range(0, 300, 5):
            rad = np.radians(angle)
            px = int(x + radius * np.cos(rad))
            py = int(y + radius * np.sin(rad))
            cv2.circle(image, (px, py), 3, color, -1)

    return image


def draw_red_donut(image, center, outer_radius=50, inner_radius=35, quality='good'):
    """Draw a red paint donut."""
    x, y = center
    color = (0, 0, 220)  # BGR: red

    if quality == 'good':
        cv2.circle(image, (x, y), outer_radius, color, -1)
        cv2.circle(image, (x, y), inner_radius, (40, 40, 40), -1)
    elif quality == 'gap':
        # Draw with a gap
        for angle in range(0, 300, 2):
            rad = np.radians(angle)
            for r in range(inner_radius, outer_radius, 2):
                px = int(x + r * np.cos(rad))
                py = int(y + r * np.sin(rad))
                cv2.circle(image, (px, py), 2, color, -1)

    return image


def generate_samples(output_dir: Path):
    """Generate all sample images."""
    output_dir.mkdir(parents=True, exist_ok=True)

    # 1. Good yellow dot (215/60R16)
    img = create_tyre_background()
    img = draw_yellow_dot(img, (768, 384), 45, 'good')
    cv2.imwrite(str(output_dir / "01_yellow_dot_good.png"), img)

    # 2. Partial yellow dot (missing wedge)
    img = create_tyre_background()
    img = draw_yellow_dot(img, (768, 384), 45, 'partial')
    cv2.imwrite(str(output_dir / "02_yellow_dot_partial.png"), img)

    # 3. Smeared yellow dot
    img = create_tyre_background()
    img = draw_yellow_dot(img, (768, 384), 45, 'smeared')
    cv2.imwrite(str(output_dir / "03_yellow_dot_smeared.png"), img)

    # 4. Faded yellow dot
    img = create_tyre_background()
    img = draw_yellow_dot(img, (768, 384), 45, 'faded')
    cv2.imwrite(str(output_dir / "04_yellow_dot_faded.png"), img)

    # 5. Good red dot
    img = create_tyre_background()
    img = draw_red_dot(img, (768, 384), 45, 'good')
    cv2.imwrite(str(output_dir / "05_red_dot_good.png"), img)

    # 6. Partial red dot
    img = create_tyre_background()
    img = draw_red_dot(img, (768, 384), 45, 'partial')
    cv2.imwrite(str(output_dir / "06_red_dot_partial.png"), img)

    # 7. Good red donut
    img = create_tyre_background()
    img = draw_red_donut(img, (768, 384), 50, 35, 'good')
    cv2.imwrite(str(output_dir / "07_red_donut_good.png"), img)

    # 8. Donut with gap
    img = create_tyre_background()
    img = draw_red_donut(img, (768, 384), 50, 35, 'gap')
    cv2.imwrite(str(output_dir / "08_red_donut_gap.png"), img)

    # 9. Multiple yellow dots (good)
    img = create_tyre_background()
    img = draw_yellow_dot(img, (500, 384), 40, 'good')
    img = draw_yellow_dot(img, (768, 384), 40, 'good')
    img = draw_yellow_dot(img, (1000, 384), 40, 'good')
    cv2.imwrite(str(output_dir / "09_yellow_multi_good.png"), img)

    # 10. Multiple yellow dots (mixed quality)
    img = create_tyre_background()
    img = draw_yellow_dot(img, (500, 384), 40, 'good')
    img = draw_yellow_dot(img, (768, 384), 40, 'partial')
    img = draw_yellow_dot(img, (1000, 384), 40, 'good')
    cv2.imwrite(str(output_dir / "10_yellow_multi_mixed.png"), img)

    # 11. Clean sidewall (no marks)
    img = create_tyre_background()
    cv2.imwrite(str(output_dir / "11_clean_no_marks.png"), img)

    # 12. Wrong color (green - should fail)
    img = create_tyre_background()
    cv2.circle(img, (768, 384), 45, (0, 220, 0), -1)  # Green
    cv2.imwrite(str(output_dir / "12_wrong_color_green.png"), img)

    # 13-20: Variations with different backgrounds
    for i in range(13, 21):
        img = create_tyre_background()
        # Randomly place yellow or red dot
        color_type = random.choice(['yellow', 'red'])
        quality = random.choice(['good', 'partial', 'good', 'good'])  # Bias towards good

        if color_type == 'yellow':
            img = draw_yellow_dot(img, (768, 384), random.randint(35, 50), quality)
        else:
            img = draw_red_dot(img, (768, 384), random.randint(35, 50), quality)

        cv2.imwrite(str(output_dir / f"{i:02d}_random_{color_type}_{quality}.png"), img)

    print(f"Generated 20 sample images in {output_dir}")


if __name__ == "__main__":
    generate_samples(Path("data/samples"))
