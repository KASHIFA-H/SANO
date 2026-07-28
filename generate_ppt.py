from pptx import Presentation

prs = Presentation()

# Slide 1: Title Slide
slide_layout = prs.slide_layouts[0]
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
subtitle = slide.placeholders[1]
title.text = "SANO Platform Readiness"
subtitle.text = "Development Updates & Enhancements\nPrepared for Live Demo"

# Slide 2: Core Feature Implementation
slide_layout = prs.slide_layouts[1]
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
title.text = "Core Features & Functionality"
content = slide.placeholders[1]
tf = content.text_frame
tf.text = "Successfully implemented critical user features:"
p = tf.add_paragraph()
p.text = "Persistent Chat History: Linked chat sessions directly to user accounts, ensuring history is retained across logins."
p.level = 1
p = tf.add_paragraph()
p.text = "Accounts & Settings Page: Built a fully interactive Accounts page."
p.level = 1
p = tf.add_paragraph()
p.text = "Integrated functional settings including Password Updates, 2FA Toggles, and Theme/Language preferences."
p.level = 2

# Slide 3: UI/UX & Aesthetic Polishing
slide_layout = prs.slide_layouts[1]
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
title.text = "UI/UX & Aesthetic Polishing"
content = slide.placeholders[1]
tf = content.text_frame
tf.text = "Refined the visual identity for a modern, high-tech feel:"
p = tf.add_paragraph()
p.text = "Home Page Animations: Enhanced visibility by darkening background blobs and applying custom grid/plus patterns."
p.level = 1
p = tf.add_paragraph()
p.text = "Cleaned up the Hero section by removing distracting elements (flowing ribbons)."
p.level = 1
p = tf.add_paragraph()
p.text = "Brand Identity: Designed and implemented a custom, highly-visible 'S' SVG favicon for the browser tab."
p.level = 1

# Slide 4: Cleanup & Deployment Readiness
slide_layout = prs.slide_layouts[1]
slide = prs.slides.add_slide(slide_layout)
title = slide.shapes.title
title.text = "Cleanup & Deployment Readiness"
content = slide.placeholders[1]
tf = content.text_frame
tf.text = "Streamlined the application for a seamless demo:"
p = tf.add_paragraph()
p.text = "Dashboard Removal: Completely excised the unnecessary Dashboard page and its routing to simplify the user flow."
p.level = 1
p = tf.add_paragraph()
p.text = "Navigation Updates: Removed dead links and ensured smooth navigation across the platform."
p.level = 1
p = tf.add_paragraph()
p.text = "Backend Verification: Checked session handling and analytics endpoints to ensure stability during the live demo."
p.level = 1

prs.save('SANO_Presentation.pptx')
