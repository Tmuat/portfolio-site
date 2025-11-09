# Portfolio Homepage Development Plan

**Project Goal:** Transform the current basic homepage into a full-stack developer portfolio with **3 switchable design themes** (Minimal, Modern, Tech) featuring Hero, About, Skills, Projects, and Contact sections.

## User Requirements

- **Primary Focus:** Developer-focused homepage showcasing full-stack web development skills
- **Unique Feature:** Theme switcher allowing users to toggle between 3 design variations
- **Default Theme:** Variation 1 (Minimal & Spacious)
- **Homepage Sections:** Hero + About Me, Skills/Tech Stack, Projects/Portfolio, Contact Form
- **Other Pages:** Deferred for later (will provide examples)

## Design Themes

### Variation 1: Minimal & Spacious (Default)
- **Font:** Inter (light weights)
- **Style:** Clean, minimalist, generous whitespace
- **Color Scheme:** Blue accent, white/gray backgrounds
- **Animations:** Fade-in effects, hover-lift cards
- **Vibe:** Professional, easy to read, approachable

### Variation 2: Modern & Dynamic
- **Font:** Space Grotesk
- **Style:** Bold gradients, asymmetric layouts, dynamic
- **Color Scheme:** Purple-to-indigo gradients, dark sections
- **Animations:** Slide-in left/right, scale-hover, card-tilt effects
- **Vibe:** Eye-catching, contemporary, creative

### Variation 3: Tech-Forward & Sleek
- **Font:** JetBrains Mono (monospace) + Inter
- **Style:** Dark theme, terminal/code aesthetic
- **Color Scheme:** Cyan/purple neon on dark backgrounds
- **Animations:** Typing effect, glitch hover, neon glow
- **Vibe:** Developer-focused, unique, tech-savvy

## Current Codebase Summary

### Existing Assets
- **Flask App:** Production-ready with application factory pattern
- **Current Homepage:** Basic template with contact form and TODO placeholders
- **Contact Form:** Full validation, reCAPTCHA v3, dual email flow (business + customer)
- **Security:** CSRF protection, rate limiting, security headers, input validation
- **Example Files:** 3 complete standalone HTML variations in `/examples/` directory
- **Styling:** Tailwind CSS with custom theme colors

### Key Files
- `app/templates/index.html` - Current homepage (to be replaced)
- `app/templates/base.html` - Master template with SEO, meta tags
- `examples/variation-1-minimal.html` - Minimal design reference
- `examples/variation-2-modern.html` - Modern design reference
- `examples/variation-3-tech.html` - Tech design reference
- `app/static/css/input.css` - Tailwind input with custom theme
- `app/routes.py` - Route handlers and contact form logic

## Implementation Plan

### Phase 1: Theme Switcher Architecture

1. **Create JavaScript theme controller**
   - Implement theme state management with localStorage persistence
   - Add smooth transitions between themes (fade effect)
   - Default to `minimal` theme on first visit
   - Maintain scroll position on theme change

2. **Create theme toggle UI**
   - Add theme switcher to navigation (pill selector or dropdown)
   - Options: "Minimal", "Modern", "Tech"
   - Visual indicator of active theme
   - Accessible with ARIA labels

3. **CSS organization strategy**
   - Extract common structure (layout, spacing, sections)
   - Create theme-scoped CSS classes applied to `<body>`:
     - `.theme-minimal` - Blue accents, Inter font, clean styles
     - `.theme-modern` - Gradients, Space Grotesk, glass morphism
     - `.theme-tech` - Dark bg, JetBrains Mono, neon effects
   - Integrate with existing Tailwind build process

### Phase 2: Content Structure & Planning

1. **Define content data structure**
   - Create content configuration (in `config.py` or separate `content.py`)
   - Structure for:
     - **Hero:** Headline, subtitle, CTA text
     - **About:** Bio, experience highlights, photo/avatar
     - **Skills:** Tech stack array categorized (Frontend, Backend, Tools, Cloud)
     - **Projects:** Array of project objects (title, description, tech, links, images)
   - Content should be theme-agnostic (works across all 3 designs)

2. **Plan image assets**
   - Professional photo/avatar for About section
   - Project screenshots (3-4 projects)
   - Favicon/OG image for social sharing
   - Store in `/app/static/images/`

### Phase 3: Convert Examples to Flask Templates

1. **Create reusable Jinja2 macros/components**
   - Hero component (3 variations based on theme)
   - About component (3 variations)
   - Skills/Tech Stack component (pills, cards, terminal-style)
   - Projects/Portfolio grid component
   - Contact form component (integrate existing ContactForm)

2. **Template approach decision**
   - **Option A:** Single `index.html` with conditional rendering per theme
   - **Option B:** Separate template files (`index-minimal.html`, etc.) loaded dynamically
   - **Recommendation:** Option A (single file with theme-aware components) for easier maintenance

3. **Adapt HTML from examples**
   - Convert standalone HTML to extend `base.html`
   - Replace static content with Jinja2 variables
   - Preserve animations and interactions
   - Integrate Font Awesome icons (already in base.html)

### Phase 4: Section Implementation

#### Hero + About Me Section
- **Minimal Theme:**
  - Clean hero with blue gradient background
  - Simple headline and subtitle
  - Photo on side with rounded corners
  - CTA buttons: "View Projects", "Contact Me"

- **Modern Theme:**
  - Bold purple-indigo gradient background with blur effects
  - Asymmetric layout
  - Photo with glass morphism effect
  - Animated gradient CTA buttons

- **Tech Theme:**
  - Terminal window styling for hero
  - Monospace font with typing effect
  - Dark background with grid pattern
  - Neon border on photo
  - Terminal-style CTA buttons

- **Content:**
  - Professional headline (e.g., "Full-Stack Developer")
  - Bio paragraph highlighting experience and approach
  - Photo/avatar image
  - Links to GitHub, LinkedIn, resume

#### Skills/Tech Stack Section
- **Minimal Theme:**
  - Pill badges in grid layout
  - Subtle hover effects
  - Categorized by Frontend, Backend, Tools, Cloud

- **Modern Theme:**
  - Asymmetric card grid with gradients
  - Each tech in dark card with icon
  - Hover scale and glow effects

- **Tech Theme:**
  - Terminal-style or JSON format
  - Monospace labels
  - Neon borders on hover
  - Code block aesthetic

- **Tech Stack to Include:**
  - Frontend: JavaScript, React/Vue, Tailwind CSS, HTML/CSS
  - Backend: Python, Flask, REST APIs, SQL
  - Tools: Git, Docker, pytest, VS Code
  - Cloud: AWS/Render, CI/CD basics

#### Projects/Portfolio Section
- **Structure per project:**
  - Title and brief description
  - Tech stack used (pills/badges)
  - Live demo link + GitHub repo link
  - Screenshot/thumbnail image

- **Minimal Theme:**
  - Clean grid (3 columns on desktop, 1 on mobile)
  - White cards with subtle shadow
  - Hover lift effect

- **Modern Theme:**
  - 4-column asymmetric grid
  - Dark cards with gradient borders
  - Card tilt and scale on hover

- **Tech Theme:**
  - Terminal window cards
  - Neon borders
  - Glitch hover effect

- **Projects to showcase:** (3-4 key projects)
  - This portfolio site itself
  - Other notable full-stack projects
  - API/backend projects
  - Frontend showcases

#### Contact Form Section
- **Preserve existing functionality:**
  - ContactForm with validation (First Name, Last Name, Email, Phone, Message)
  - reCAPTCHA v3 integration
  - Rate limiting (5 per hour)
  - Dual email flow (business notification + customer confirmation)
  - Flash messages for success/errors

- **Style differently per theme:**
  - Minimal: Clean white form with blue accents
  - Modern: Form on gradient background with glass effect
  - Tech: Terminal-style form with neon accents

### Phase 5: CSS Theme Files

1. **Create theme-specific CSS files:**
   - `app/static/css/theme-minimal.css`
   - `app/static/css/theme-modern.css`
   - `app/static/css/theme-tech.css`

2. **CSS content per theme:**
   - Custom font imports (Inter, Space Grotesk, JetBrains Mono)
   - Theme-scoped color variables
   - Animation keyframes (fade-in, slide, typing, glitch, etc.)
   - Component-specific styles
   - Hover effects and transitions

3. **Update Tailwind build:**
   - Modify `input.css` to import theme files conditionally
   - Ensure custom theme classes work with Tailwind utilities
   - Run build: `./tailwindcss -i app/static/css/input.css -o app/static/css/tailwind.css --minify`

### Phase 6: Animations & Interactions

1. **Minimal theme animations:**
   - Fade-in on scroll with stagger delays
   - Subtle hover-lift on cards (translateY + shadow)
   - Smooth transitions (300ms ease)

2. **Modern theme animations:**
   - Slide-in from left/right on scroll
   - Scale on hover (1.05x)
   - Card tilt effect (3D transform)
   - Gradient shift animations on buttons

3. **Tech theme animations:**
   - Typing effect in hero headline
   - Glitch hover effect on cards
   - Neon glow pulses
   - Fade-up on scroll

4. **Smooth theme transitions:**
   - Fade entire page content when switching (300ms)
   - Preserve scroll position
   - Update body class and reload CSS

### Phase 7: Testing & Polish

1. **Cross-theme testing:**
   - Verify all sections render correctly in each theme
   - Test theme switcher functionality
   - Verify localStorage persistence works
   - Test theme transitions are smooth

2. **Responsive design testing:**
   - Mobile (320px - 767px)
   - Tablet (768px - 1023px)
   - Desktop (1024px+)
   - Test all 3 themes on each breakpoint

3. **Functionality testing:**
   - Contact form works in all themes
   - reCAPTCHA functions correctly
   - Email delivery (business + customer)
   - Rate limiting still enforced
   - Flash messages display correctly
   - All links work (projects, social, nav)

4. **Accessibility:**
   - ARIA labels on theme switcher
   - Keyboard navigation works
   - Focus states visible in all themes
   - Alt text on images
   - Semantic HTML maintained

5. **Performance:**
   - Check CSS bundle size
   - Optimize images (WebP format, compression)
   - Test animation performance
   - Verify no layout shift on theme change

6. **SEO & Meta:**
   - Update page title and description
   - Add OG image (1200x630)
   - Test social media previews
   - Verify sitemap includes new content

## Technical Decisions

### Theme Implementation Approach
- **CSS Scoping:** Use body classes (`.theme-minimal`, `.theme-modern`, `.theme-tech`)
- **State Management:** JavaScript localStorage with fallback to `minimal`
- **Template Strategy:** Single `index.html` with conditional components
- **CSS Loading:** All theme CSS loaded together (scoped by classes) for instant switching

### Content Management
- **Data Location:** Separate `content.py` or in `config.py` as class variables
- **Image Storage:** `/app/static/images/` organized by section
- **Flexibility:** Easy to update content without touching templates

### Preservation of Existing Features
- Keep all security features (CSRF, headers, rate limiting)
- Maintain dual email flow
- Preserve reCAPTCHA integration
- Keep reviews section (can be hidden or integrated later)
- Maintain SEO meta tags and structured logging

## File Structure (After Implementation)

```
app/
├── static/
│   ├── css/
│   │   ├── input.css              # Tailwind input + theme imports
│   │   ├── tailwind.css           # Compiled output
│   │   ├── theme-minimal.css      # Minimal theme styles
│   │   ├── theme-modern.css       # Modern theme styles
│   │   └── theme-tech.css         # Tech theme styles
│   ├── js/
│   │   └── theme-switcher.js      # Theme controller
│   └── images/
│       ├── avatar.jpg             # Professional photo
│       ├── projects/              # Project screenshots
│       └── og-image.jpg           # Social sharing image
├── templates/
│   ├── base.html                  # Master template (updated)
│   ├── index.html                 # New multi-theme homepage
│   └── components/                # Reusable macros (optional)
│       ├── hero.html
│       ├── about.html
│       ├── skills.html
│       ├── projects.html
│       └── contact.html
└── content.py                     # Content data structure (new)
```

## Content Placeholders to Fill

### Personal Information
- [ ] Professional photo/avatar
- [ ] Full name and title
- [ ] Bio paragraph (2-3 sentences)
- [ ] Location (optional)
- [ ] Social links (GitHub, LinkedIn, Twitter, etc.)
- [ ] Resume/CV link (optional)

### Skills/Tech Stack
- [ ] Frontend technologies
- [ ] Backend technologies
- [ ] Tools and workflow
- [ ] Cloud/deployment platforms

### Projects (3-4 projects)
For each project:
- [ ] Project name
- [ ] Description (1-2 sentences)
- [ ] Tech stack used
- [ ] Screenshot/thumbnail image
- [ ] Live demo URL (if applicable)
- [ ] GitHub repo URL (if public)

### Contact Information
- [ ] Email address for business notifications (already in .env)
- [ ] Phone number or contact preferences
- [ ] Availability status (optional)

## Development Tasks Checklist

- [ ] Set up theme switcher architecture and JavaScript controller
- [ ] Extract and organize CSS for 3 themes (minimal, modern, tech)
- [ ] Create theme-specific CSS files integrated with Tailwind
- [ ] Convert variation examples to reusable Jinja2 template components
- [ ] Create content structure for hero, about, skills, and projects
- [ ] Implement Hero + About Me section with 3 theme variations
- [ ] Implement Skills/Tech Stack section with 3 theme variations
- [ ] Implement Projects/Portfolio section with 3 theme variations
- [ ] Integrate existing Contact Form with all 3 themes
- [ ] Add theme-specific animations and interactions
- [ ] Test responsive design across all themes and devices
- [ ] Build and verify Tailwind CSS compilation
- [ ] Populate with actual content and images
- [ ] Final testing and optimization

## Future Enhancements (Post-Homepage)

- [ ] Additional business example pages (deferred)
- [ ] Individual project detail pages
- [ ] Blog/articles section
- [ ] Case studies with deep dives
- [ ] Dark mode toggle (separate from themes)
- [ ] Analytics integration
- [ ] Performance monitoring

## Reference Files

- **Design References:** `/examples/variation-1-minimal.html`, `variation-2-modern.html`, `variation-3-tech.html`
- **Current Homepage:** `/app/templates/index.html`
- **Current Base Template:** `/app/templates/base.html`
- **Contact Form Logic:** `/app/routes.py` (index route)
- **Form Validation:** `/app/forms.py` (ContactForm class)
- **Email System:** `/app/email.py` (dual flow)
- **Project Documentation:** `CLAUDE.md`, `README.md`

## Notes

- All 3 example variations use CDN Tailwind - we'll need to adapt to our build process
- Examples use HTMX for form handling - we'll use existing Flask form handling instead
- Theme switcher should be prominent but not distracting (top-right corner of nav?)
- Consider adding a "theme preview" on hover before clicking
- Ensure theme switching doesn't break form state if user is mid-entry
- Keep existing email, rate limiting, and security features untouched
- The tech theme may need more custom CSS due to terminal/code aesthetic

---

**Last Updated:** 2025-11-09
**Status:** Plan approved, ready to implement
