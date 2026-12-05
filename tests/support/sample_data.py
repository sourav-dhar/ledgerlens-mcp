"""Core-api responses for tests that need a realistic Customer or Document.

Built from core-api's own response models, so a sample cannot drift from the contract.
"""

from datetime import UTC, date, datetime

from core_api.schemas.customers import Address, CustomerProfile
from core_api.schemas.kb import DocumentChunk, KbDocument
from kosha_domain.ids import IdPrefix, new_id
from kosha_domain.vocabulary import (
    AddressType,
    Classification,
    CustomerStatus,
    Department,
    DocumentStatus,
    DocumentType,
    Gender,
    OnboardingChannel,
    Persona,
    ResidentialStatus,
    RiskCategory,
    Segment,
)

NOW = datetime(2026, 11, 20, 9, 30, tzinfo=UTC)


def customer_profile(customer_id: str) -> CustomerProfile:
    return CustomerProfile(
        customer_id=customer_id,
        cif_number="4000012345",
        first_name="Ravi",
        middle_name=None,
        last_name="Kumar",
        date_of_birth=date(1987, 4, 12),
        gender=Gender.MALE,
        email="ravi.kumar@example.com",
        mobile="9876547890",
        mobile_verified=True,
        persona=Persona.SALARIED,
        occupation="Engineer",
        employer_name="Acme Software",
        annual_income_band=None,
        segment=Segment.MASS,
        residential_status=ResidentialStatus.RESIDENT,
        preferred_language="en",
        onboarding_channel=OnboardingChannel.APP,
        relationship_start_date=date(2021, 6, 1),
        status=CustomerStatus.ACTIVE,
        risk_category=RiskCategory.LOW,
        created_at=NOW,
        updated_at=NOW,
        addresses=[
            Address(
                address_id=new_id(IdPrefix.ADDRESS),
                address_type=AddressType.PERMANENT,
                line1="12 MG Road",
                line2=None,
                city="Bengaluru",
                district="Bengaluru Urban",
                state="Karnataka",
                state_code="29",
                pincode="560001",
                country="IN",
                is_verified=True,
                valid_from=date(2021, 6, 1),
                valid_to=None,
            )
        ],
    )


def sop_document(
    *contents: str,
    doc_code: str = "CMP-SOP-004",
    department: Department = Department.COMPLIANCE,
    classification: Classification = Classification.INTERNAL,
) -> KbDocument:
    return KbDocument(
        doc_code=doc_code,
        title="Transaction Monitoring & Alert Handling SOP",
        department=department,
        doc_type=DocumentType.SOP,
        version="2.0",
        status=DocumentStatus.EFFECTIVE,
        effective_date=date(2026, 4, 1),
        review_due=date(2027, 4, 1),
        owner_role="MLRO",
        classification=classification,
        regulatory_refs=["PMLA 2002 s.12"],
        tags=["aml", "alerts"],
        chunks=[
            DocumentChunk(chunk_index=i, section_path=f"{i + 1}", content=content)
            for i, content in enumerate(contents)
        ],
    )
