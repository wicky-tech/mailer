"""Outreach copy generation for AeroMail Core.

Produces personalized text templates for engaging ingested leads.
"""


def generate_outreach_copy(name: str) -> str:
    """Return a personalized outreach text template for the given lead name."""
    return (
        f"Hi {name},\n\n"
        "I came across your profile and thought you'd be a great fit for what "
        "we're building. I'd love to connect and explore how we can work "
        "together.\n\n"
        "Best regards,\nThe AeroMail Team"
    )
