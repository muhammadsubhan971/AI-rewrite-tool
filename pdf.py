from fpdf import FPDF
import re
import os

LEFT_MARGIN = 15
RIGHT_MARGIN = 15

def pdf1(content_list):
    pdf = FPDF('P', 'mm', 'A4')
    pdf.set_auto_page_break(auto=True, margin=12)
    pdf.set_left_margin(LEFT_MARGIN)
    pdf.set_right_margin(RIGHT_MARGIN)
    pdf.add_page()
    pdf.set_font('Arial', '', 9)  # Smaller default text

    inserted_images = set()  # Track inserted images to avoid duplicates

    for item_type, data in content_list:
        if item_type == "text":
            add_formatted_text(pdf, data)
        elif item_type == "image":
            if data not in inserted_images:
                inserted_images.add(data)

                img_width = 60  # Smaller image width
                img_height = img_width * 0.75  # Keep proportion

                # Ensure diagram block fits on page
                if pdf.get_y() + img_height + 12 > 297 - pdf.b_margin:
                    pdf.add_page()

                pdf.ln(2)
                pdf.set_font('Arial', 'B', 10)
                pdf.cell(0, 6, "Diagram:", ln=True, align='C')
                pdf.ln(2)

                # Center image
                pdf.image(data, x=(210 - img_width) / 2, w=img_width)
                pdf.ln(6)

    pdf.output("notes.pdf")

    # Remove temp images
    for item_type, data in content_list:
        if item_type == "image" and os.path.exists(data):
            os.remove(data)


def add_formatted_text(pdf, text):
    # Regex patterns
    bold_pattern = re.compile(r'\*\*(.*?)\*\*|__(.*?)__')
    italic_pattern = re.compile(r'_(.*?)_')
    bullet_pattern = re.compile(r'^\s*\*\s*(.*)', re.MULTILINE)  # Only single *
    h1_pattern = re.compile(r'^#\s+(.+)', re.MULTILINE)
    h2_pattern = re.compile(r'^##\s+(.+)', re.MULTILINE)

    # Clean spacing
    text = re.sub(r'\n{3,}', '\n\n', text)
    text = re.sub(r'[ \t]+', ' ', text)

    segments = re.split(r'(\*\*.*?\*\*|__.*?__|_.*?_|^\s*\*\s.*)', text, flags=re.MULTILINE)

    for segment in segments:
        segment = segment.strip()
        if not segment:
            continue

        if bold_pattern.match(segment):  # Bold
            pdf.set_font('Arial', 'B', 10)
            clean_text = re.sub(r'\*\*|__', '', segment)
        elif italic_pattern.match(segment):  # Italic
            pdf.set_font('Arial', 'I', 9)
            clean_text = re.sub(r'_', '', segment)
        elif h1_pattern.match(segment):  # H1
            pdf.set_font('Arial', 'B', 14)
            clean_text = re.sub(r'^#\s+', '', segment)
        elif h2_pattern.match(segment):  # H2
            pdf.set_font('Arial', 'B', 12)
            clean_text = re.sub(r'^##\s+', '', segment)
        elif bullet_pattern.match(segment):  # Bullet → .
            pdf.set_font('Arial', '', 9)
            bullet_text = bullet_pattern.sub(r'\1', segment)
            pdf.cell(5, 5, ".", ln=0)  # Safe ASCII bullet
            clean_text = bullet_text
        else:  # Normal text
            pdf.set_font('Arial', '', 9)
            pdf.set_text_color(0, 0, 0)
            clean_text = segment

        pdf.multi_cell(0, 5, clean_text.encode('latin-1', 'ignore').decode('latin-1'))
        pdf.ln(1)
