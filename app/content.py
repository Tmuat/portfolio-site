"""
Portfolio content configuration.

This module contains all content for the portfolio site organized in a structured format.
Content is theme-agnostic and works across all design variations (Minimal, Modern, Tech).

To customize: Replace placeholder values with your actual information.
"""

# ==============================================================================
# PERSONAL INFORMATION
# ==============================================================================

PERSONAL_INFO = {
    "name": "Tom Muat",
    "title": "Muat Digital",
    "tagline": "High-impact websites for small businesses. Without the big agency price tag.",
    "bio": "I help small businesses establish a powerful online presence without breaking the bank.",
    "bio_extended": "With a focus on modern technologies like Tailwind CSS and HTMX, I build websites that are fast, beautiful, and effective at growing your business.",
    "location": "Your Location",  # Optional: "London, UK" or empty string
    "email": "your.email@example.com",  # TODO: Replace with your email
    "availability": "Available for freelance projects",  # Optional status message
    # Avatar image - place in app/static/images/
    "avatar_image": "avatar.jpg",  # TODO: Add your professional photo
}

# Social links - add/remove as needed
SOCIAL_LINKS = {
    "github": "",  # Hidden
    "linkedin": "",  # Hidden
    "twitter": "",  # Optional: Leave empty to hide
    "portfolio": "",  # Optional: Link to another portfolio/site
    "resume": "",  # Optional: Link to PDF resume
}


# ==============================================================================
# SKILLS & TECH STACK
# ==============================================================================

# Organized by category for better presentation
SKILLS = {
    "Frontend": [
        {"name": "JavaScript (ES6+)", "icon": "fab fa-js"},
        {"name": "React", "icon": "fab fa-react"},
        {"name": "Vue.js", "icon": "fab fa-vuejs"},
        {"name": "HTML5 & CSS3", "icon": "fab fa-html5"},
        {"name": "Tailwind CSS", "icon": "fas fa-wind"},
        {"name": "Responsive Design", "icon": "fas fa-mobile-alt"},
    ],
    "Backend": [
        {"name": "Python", "icon": "fab fa-python"},
        {"name": "Flask", "icon": "fas fa-flask"},
        {"name": "Django", "icon": "fas fa-code"},
        {"name": "REST APIs", "icon": "fas fa-exchange-alt"},
        {"name": "SQL & PostgreSQL", "icon": "fas fa-database"},
        {"name": "Redis", "icon": "fas fa-memory"},
    ],
    "Tools & Workflow": [
        {"name": "Git & GitHub", "icon": "fab fa-git-alt"},
        {"name": "Docker", "icon": "fab fa-docker"},
        {"name": "VS Code", "icon": "fas fa-code"},
        {"name": "pytest", "icon": "fas fa-vial"},
        {"name": "CI/CD", "icon": "fas fa-sync"},
        {"name": "Agile/Scrum", "icon": "fas fa-tasks"},
    ],
    "Cloud & Deployment": [
        {"name": "AWS", "icon": "fab fa-aws"},
        {"name": "Render", "icon": "fas fa-cloud"},
        {"name": "Heroku", "icon": "fas fa-server"},
        {"name": "Nginx", "icon": "fas fa-network-wired"},
    ],
}


# ==============================================================================
# SERVICES / WHAT I BUILD
# ==============================================================================

SERVICES = [
    {
        "emoji": "🎨",
        "title": "Landing Pages",
        "description": "Beautiful, conversion-focused pages that turn visitors into customers.",
    },
    {
        "emoji": "⚡",
        "title": "Web Applications",
        "description": "Interactive apps that solve real problems for your business.",
    },
    {
        "emoji": "🛒",
        "title": "E-commerce",
        "description": "Online stores that make selling your products simple and seamless.",
    },
    {
        "emoji": "📊",
        "title": "Dashboards",
        "description": "Data visualization tools to help you make informed decisions.",
    },
]


# ==============================================================================
# PROJECTS / PORTFOLIO
# ==============================================================================

# Each project should include:
# - title: Project name
# - description: Brief overview (1-2 sentences)
# - tech_stack: List of technologies used
# - image: Screenshot/thumbnail (place in app/static/images/projects/)
# - live_url: Link to live demo (optional)
# - github_url: Link to GitHub repo (optional)
# - featured: Whether to highlight this project

PROJECTS = [
    {
        "title": "Multi-Theme Portfolio Site",
        "description": "A production-ready Flask portfolio with switchable design themes, "
        "featuring secure contact forms, email notifications, and modern UI/UX.",
        "tech_stack": ["Python", "Flask", "Tailwind CSS", "JavaScript", "pytest"],
        "image": "projects/portfolio-site.jpg",  # TODO: Add screenshot
        "live_url": "",  # TODO: Add when deployed
        "github_url": "https://github.com/yourusername/portfolio-site",  # TODO: Update
        "featured": True,
    },
    {
        "title": "E-Commerce API",
        "description": "RESTful API for an e-commerce platform with JWT authentication, "
        "product management, and order processing capabilities.",
        "tech_stack": ["Python", "Flask", "PostgreSQL", "JWT", "Docker"],
        "image": "projects/ecommerce-api.jpg",  # TODO: Add screenshot
        "live_url": "",
        "github_url": "https://github.com/yourusername/ecommerce-api",  # TODO: Update
        "featured": True,
    },
    {
        "title": "Task Management Dashboard",
        "description": "Real-time collaborative task manager with drag-and-drop interface, "
        "team features, and progress tracking.",
        "tech_stack": ["React", "Node.js", "MongoDB", "Socket.io", "Redux"],
        "image": "projects/task-manager.jpg",  # TODO: Add screenshot
        "live_url": "https://taskmanager-demo.example.com",  # TODO: Update
        "github_url": "https://github.com/yourusername/task-manager",  # TODO: Update
        "featured": True,
    },
    {
        "title": "Weather Analytics App",
        "description": "Weather data visualization tool integrating multiple APIs with "
        "historical trends and location-based forecasts.",
        "tech_stack": ["Vue.js", "Python", "FastAPI", "Chart.js", "Redis"],
        "image": "projects/weather-app.jpg",  # TODO: Add screenshot
        "live_url": "",
        "github_url": "",
        "featured": False,
    },
]


# ==============================================================================
# CALL-TO-ACTION BUTTONS
# ==============================================================================

CTA_BUTTONS = {
    "primary": {
        "text": "View My Work",
        "action": "#projects",  # Scroll to projects section
        "icon": "fas fa-briefcase",
    },
    "secondary": {
        "text": "Get In Touch",
        "action": "#contact",  # Scroll to contact section
        "icon": "fas fa-envelope",
    },
}


# ==============================================================================
# SECTION HEADINGS & DESCRIPTIONS
# ==============================================================================

SECTIONS = {
    "about": {
        "heading": "Designer & Developer",
        "subheading": "Full-stack developer with a passion for clean code",
        "description": "",  # Optional additional description
    },
    "skills": {
        "heading": "Skills & Technologies",
        "subheading": "Tools and technologies I work with daily",
        "description": "",
    },
    "projects": {
        "heading": "Featured Projects",
        "subheading": "Some of my recent work",
        "description": "Here are a few projects that showcase my skills and experience. "
        "Each one presented a unique challenge and learning opportunity.",
    },
    "contact": {
        "heading": "Let's Work Together",
        "subheading": "Have a project in mind? Let's talk!",
        "description": "I'm always interested in hearing about new projects and opportunities. "
        "Fill out the form below and I'll get back to you as soon as possible.",
    },
}


# ==============================================================================
# HELPER FUNCTIONS
# ==============================================================================


def get_featured_projects():
    """Return only featured projects for homepage display."""
    return [project for project in PROJECTS if project.get("featured", False)]


def get_all_skills_flat():
    """Return all skills as a flat list (useful for some themes)."""
    all_skills = []
    for _category, skills in SKILLS.items():
        all_skills.extend(skills)
    return all_skills


def get_social_links_active():
    """Return only social links that have URLs configured."""
    return {key: url for key, url in SOCIAL_LINKS.items() if url}
