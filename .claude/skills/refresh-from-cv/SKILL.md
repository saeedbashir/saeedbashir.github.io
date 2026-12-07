---
name: refresh-from-cv
description: Update the portfolio from a new CV or LinkedIn profile. Use when given a new CV PDF, or asked to "refresh the site", "update my experience" or "sync with my CV".
---

# Refresh from the CV

1. Read the CV. Compare it section by section with `content.json`: person, about, experience,
   clients, products, certifications, skills, education.
2. List the differences for him first (added, changed, removed) and wait for a yes. Removing a
   client or changing a number is his call.
3. Apply them. Keep his voice: first person in `about`, plain verbs, no buzzwords. Leave out
   email and phone even if the CV has them.
4. Set `site.updated`. If the name, role or headline changed, run `python3 tools/make_images.py`.
5. Build, check with `--links`, smoke, look at the screenshots. Update the profile README
   (`saeedbashir/saeedbashir`) if the headline, current client or certifications changed.
