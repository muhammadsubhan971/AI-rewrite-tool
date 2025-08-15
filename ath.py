import PyPDF2
import fitz  # PyMuPDF
import time
import test
import google.generativeai as genai
import pdf

genai.configure(api_key="api-key")

def extract_text_and_images_from_pdf(pdf_file):
    models=['models/gemini-2.0-flash','models/gemini-2.0-flash-exp','gemini-2.5-flash-lite','models/gemini-1.5-flash','models/gemini-2.0-flash-live-001']


    reader = PyPDF2.PdfReader(open(pdf_file, "rb"))
    doc = fitz.open(pdf_file)

    extracted_content = []  # List of ("text", value) or ("image", path)

    for i, page in enumerate(reader.pages[:20]):
        original_text = page.extract_text()

        if original_text:
            prompt = (
                "Rewrite the following technical manual text in clear, correct, "
                "and well-structured English without changing meaning or sequence. "
                "Preserve all details exactly, and keep placeholders like 'Diagram:' "
                "in the same positions.\n\n"
                f"{original_text}"
            )

            if i < 10:
                rewritten_text = test.send_message(prompt, models[1])
            elif i <= 20:
                rewritten_text = test.send_message(prompt, models[2])
            elif i <= 26:
                rewritten_text = test.send_message(prompt, models[3])
            elif i <= 35:
                rewritten_text = test.send_message(prompt, models[0])
            elif i <= 42:
                rewritten_text = test.send_message(prompt, models[1])
            elif i <= 50:
                rewritten_text = test.send_message(prompt, models[2])
            else:
                rewritten_text = test.send_message(prompt, models[3])

            # Split text by "Diagram:" marker to insert images exactly there
            parts = rewritten_text.split("Diagram:")
            for idx, part in enumerate(parts):
                extracted_content.append(("text", part.strip()))
                if idx < len(parts) - 1:
                    # If there is an image on this page, insert it right after "Diagram:"
                    images = doc[i].get_images(full=True)
                    if images:
                        xref = images[0][0]  # Take first diagram for that marker
                        pix = fitz.Pixmap(doc, xref)
                        img_path = f"temp_img_{i}_{idx}.png"
                        if pix.n < 5:
                            pix.save(img_path)
                        else:
                            pix1 = fitz.Pixmap(fitz.csRGB, pix)
                            pix1.save(img_path)
                            pix1 = None
                        pix = None
                        extracted_content.append(("image", img_path))

        time.sleep(1)

    pdf.pdf1(extracted_content)


if __name__ == "__main__":
    pdf_file_path = r"E:\os mod\Manual.pdf"
    extract_text_and_images_from_pdf(pdf_file_path)
