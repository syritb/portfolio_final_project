"""
Approved identity, contact and education content for the site.

Edit this file to change site-wide copy. Content that changes often
(projects, skills, experience) lives in the database and is edited in admin.
"""

PROFILE = {
    "name": "Syrit Bansi",
    "initials": "SB",
    "title": "Finance, Technology & Global Business Professional",
    "hero_heading": "Hi, I'm Syrit Bansi.",
    "tagline": "Bridging Finance, Technology, and Global Business.",
    "hero_intro": (
        "I am passionate about leveraging financial insights, emerging technologies, "
        "and a global business perspective to solve complex challenges, drive innovation, "
        "and create meaningful business value."
    ),
    "bio": [
        "I am a senior at Baylor University studying Finance, Management Information Systems, "
        "and International Business, graduating in December 2026. Through my IT Finance and "
        "Capital internships at Sally Beauty Holdings and my international internship in London, "
        "I have gained experience in financial analysis, emerging technologies, and global "
        "business operations.",
        "These experiences have strengthened my analytical abilities, adaptability, and "
        "understanding of how businesses operate across different markets and cultures. I aspire "
        "to pursue a career in finance, consulting, or business technology, where I can combine "
        "my financial expertise, technical skills, and international perspective to deliver "
        "innovative business solutions.",
    ],
    # Set to a static path (e.g. "img/headshot.jpg") once a headshot is supplied.
    "photo": "img/headshot.jpg",
    "email": "syritb@gmail.com",
    "linkedin": "https://www.linkedin.com/in/syrit-bansi",
    "github": "https://github.com/syritb",
    # Set to a static path (e.g. "files/Syrit_Bansi_Resume.pdf") only after a
    # public-safe (redacted) resume PDF has been approved.
    "resume_pdf": "files/Syrit_Bansi_Resume.pdf",
}

EDUCATION = {
    "school": "Baylor University",
    "degree": "Bachelor of Business Administration",
    "majors": "Finance, Management Information Systems & International Business",
    "graduation": "December 2026",
    "gpa": "3.80 / 4.00",
    "honors": [
        "Business Scholars Student",
        "Dean's Academic Honor List",
        "Baylor Distinction Award",
    ],
    "study_abroad": {
        "program": "CEA CAPA London Center",
        "term": "Spring 2025",
        "location": "London, United Kingdom",
    },
}

FOCUS_AREAS = [
    {
        "icon": "bi-graph-up-arrow",
        "title": "Finance",
        "text": "Forecasting, budgeting and variance analysis that turn technology spend into clear decisions.",
    },
    {
        "icon": "bi-cpu",
        "title": "Technology & AI",
        "text": "Hands-on coursework with chatbots, agents, generative media, machine learning and Django.",
    },
    {
        "icon": "bi-globe-americas",
        "title": "Global Business",
        "text": "International operations experience in London and research on cultural intelligence.",
    },
]
