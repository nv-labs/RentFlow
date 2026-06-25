from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class FeatureCard:
    title: str
    subtitle: str
    detail: str


SITE_CONTENT = {
    "brand": "RentFlow",
    "tagline": "Reliability, made visible",
    "hero": {
        "title": "Renting, finally stress-free.",
        "description": (
            "Tenants can present proof of reliability while owners and agencies "
            "review trustworthy applications with confidence."
        ),
        "primary_cta": "Start as a tenant",
        "secondary_cta": "Start as a landlord",
    },
    "profile_cards": [
        {
            "title": "I am a tenant",
            "description": "Build a verified renter profile and stand out in seconds.",
            "button": "Tenant area",
            "route": "tenant_auth",
        },
        {
            "title": "I am a landlord",
            "description": "Receive consistent applicant files without sorting chaos.",
            "button": "Landlord area",
            "route": "landlord",
        },
    ],
    "featured_logos": ["Finance Weekly", "Home Standards", "Urban Report"],
    "features": [
        FeatureCard(
            title="We prove",
            subtitle="Evidence over promises",
            detail="Secure bank-history checks and document verification in one guided flow.",
        ),
        FeatureCard(
            title="We share",
            subtitle="One-click trusted files",
            detail="A complete renter dossier can be shared with owners and agencies instantly.",
        ),
        FeatureCard(
            title="We choose",
            subtitle="Confident decisions",
            detail="Owners compare consistent applications and reduce risk before signing.",
        ),
    ],
    "footer_links": {
        "Product": [
            ("Tenants", "tenant"),
            ("Landlords", "landlord"),
            ("Pricing", "pricing"),
            ("FAQ", "faq"),
        ],
        "Company": [
            ("About", "about"),
            ("How it works", "how_it_works"),
            ("Request a demo", "demo"),
        ],
        "Legal": [
            ("Terms", "legal"),
            ("Privacy", "legal"),
            ("Cookies", "legal"),
        ],
    },
}
