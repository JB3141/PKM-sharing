#!/bin/bash
# Create a simple app icon for PKM Sync
# Uses SF Symbols' arrow.triangle.2.circlepath (sync symbol) as inspiration

# CONFIGURATION: Update this path to your PKM directory
PKM_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"
RESOURCES_DIR="$PKM_ROOT/PKM Sync.app/Contents/Resources"
TEMP_DIR="/tmp/pkmsync_icon"

# Clean up and create temp directory
rm -rf "$TEMP_DIR"
mkdir -p "$TEMP_DIR"

# Create a simple icon using Python with PIL
python3 - <<'EOF'
from PIL import Image, ImageDraw, ImageFont
import os

temp_dir = "/tmp/pkmsync_icon"

# Create base image (1024x1024)
size = 1024
img = Image.new('RGB', (size, size), color='#2E7D32')  # Green background

# Create a rounded rectangle mask
mask = Image.new('L', (size, size), 0)
draw = ImageDraw.Draw(mask)
corner_radius = 180
draw.rounded_rectangle([0, 0, size, size], corner_radius, fill=255)

# Apply mask
output = Image.new('RGB', (size, size), color='#2E7D32')
output.paste(img, (0, 0), mask)

# Draw sync arrows (simplified circular arrows)
draw = ImageDraw.Draw(output)

# Draw white "PKM" text
try:
    font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 240)
except:
    font = ImageFont.load_default()

text = "PKM"
bbox = draw.textbbox((0, 0), text, font=font)
text_width = bbox[2] - bbox[0]
text_height = bbox[3] - bbox[1]
text_x = (size - text_width) // 2
text_y = (size - text_height) // 2 - 50

draw.text((text_x, text_y), text, fill='white', font=font)

# Draw sync symbol (circular arrows) below
center_x, center_y = size // 2, size // 2 + 150
radius = 80
arrow_width = 20

# Upper arc
draw.arc([center_x - radius, center_y - radius, center_x + radius, center_y + radius],
         start=30, end=180, fill='white', width=arrow_width)
# Lower arc
draw.arc([center_x - radius, center_y - radius, center_x + radius, center_y + radius],
         start=210, end=360, fill='white', width=arrow_width)

# Save the 1024x1024 icon
img_path = os.path.join(temp_dir, "icon_1024x1024.png")
output.save(img_path)
print(f"Created: {img_path}")
EOF

# Generate iconset with required sizes
mkdir -p "$TEMP_DIR/AppIcon.iconset"

# Required sizes for macOS icons
sizes=(16 32 64 128 256 512 1024)

for size in "${sizes[@]}"; do
    sips -z $size $size "$TEMP_DIR/icon_1024x1024.png" --out "$TEMP_DIR/AppIcon.iconset/icon_${size}x${size}.png" 2>/dev/null
    if [ $size -lt 1024 ]; then
        sips -z $((size*2)) $((size*2)) "$TEMP_DIR/icon_1024x1024.png" --out "$TEMP_DIR/AppIcon.iconset/icon_${size}x${size}@2x.png" 2>/dev/null
    fi
done

# Convert iconset to icns
iconutil -c icns "$TEMP_DIR/AppIcon.iconset" -o "$RESOURCES_DIR/AppIcon.icns"

echo "Icon created at: $RESOURCES_DIR/AppIcon.icns"

# Clean up
rm -rf "$TEMP_DIR"
