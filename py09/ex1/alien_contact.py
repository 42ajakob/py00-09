from datetime import datetime
from typing import Optional
from enum import Enum

from pydantic import BaseModel, Field, ValidationError, model_validator


class ContactType(str, Enum):
    RADIO = "radio"
    VISUAL = "visual"
    PHYSICAL = "physical"
    TELEPATHIC = "telepathic"


class AlienContact(BaseModel):
    contact_id: str = Field(..., min_length=5, max_length=15)
    timestamp: datetime
    location: str = Field(..., min_length=3, max_length=100)
    contact_type: ContactType
    signal_strength: float = Field(..., ge=0.0, le=10.0)
    duration_minutes: int = Field(..., ge=1, le=1440)
    witness_count: int = Field(..., ge=1, le=100)
    message_received: Optional[str] = Field(default=None, max_length=500)
    is_verified: bool = False

    @model_validator(mode="after")
    def check_business_rules(self) -> "AlienContact":
        if not self.contact_id.startswith("AC"):
            raise ValueError('Contact ID must start with "AC"')

        if (self.contact_type == ContactType.PHYSICAL
                and not self.is_verified):
            raise ValueError("Physical contact reports must be verified")

        if (self.contact_type == ContactType.TELEPATHIC
                and self.witness_count < 3):
            raise ValueError(
                "Telepathic contact requires at least 3 witnesses"
            )

        if (self.signal_strength > 7.0
                and not self.message_received):
            raise ValueError(
                "Strong signals (> 7.0) should include received messages"
            )

        return self


def print_contact(contact: AlienContact) -> None:
    print("Valid contact report:")
    print(f"ID: {contact.contact_id}")
    print(f"Type: {contact.contact_type.value}")
    print(f"Location: {contact.location}")
    print(f"Signal: {contact.signal_strength}/10")
    print(f"Duration: {contact.duration_minutes} minutes")
    print(f"Witnesses: {contact.witness_count}")
    if contact.message_received:
        print(f"Message: '{contact.message_received}'")


def print_validation_errors(e: ValidationError, label: str) -> None:
    print("Expected validation error:")
    for error in e.errors():
        print(error["msg"].removeprefix("Value error, "))
    print()


def main() -> None:
    print("Alien Contact Log Validation")
    print("=" * 38)

    # 1. Valid contact report
    valid_contact = AlienContact(
        contact_id="AC_2024_001",
        timestamp=datetime(2024, 6, 12, 22, 15),
        location="Area 51, Nevada",
        contact_type=ContactType.RADIO,
        signal_strength=8.5,
        duration_minutes=45,
        witness_count=5,
        message_received="Greetings from Zeta Reticuli",
        is_verified=True,
    )
    print_contact(valid_contact)

    print()
    print("=" * 38)

    # 2. Invalid: Telepathic contact without enough witnesses
    try:
        AlienContact(
            contact_id="AC_2024_002",
            timestamp=datetime(2024, 7, 1, 3, 0),
            location="Roswell, New Mexico",
            contact_type=ContactType.TELEPATHIC,
            signal_strength=6.0,
            duration_minutes=20,
            witness_count=1,
        )
    except ValidationError as e:
        print_validation_errors(e, "telepathic, too few witnesses")

    # 3. Invalid: Physical contact not verified
    try:
        AlienContact(
            contact_id="AC_2024_003",
            timestamp=datetime(2024, 7, 2, 14, 30),
            location="Bermuda Triangle",
            contact_type=ContactType.PHYSICAL,
            signal_strength=5.5,
            duration_minutes=10,
            witness_count=2,
            is_verified=False,
        )
    except ValidationError as e:
        print_validation_errors(e, "physical, unverified")

    # 4. Invalid: Strong signal with no message received
    try:
        AlienContact(
            contact_id="AC_2024_004",
            timestamp=datetime(2024, 7, 3, 9, 45),
            location="Sedona, Arizona",
            contact_type=ContactType.VISUAL,
            signal_strength=9.2,
            duration_minutes=15,
            witness_count=4,
        )
    except ValidationError as e:
        print_validation_errors(e, "strong signal, no message")

    # 5. Invalid: Contact ID does not start with "AC"
    try:
        AlienContact(
            contact_id="XX_2024_005",
            timestamp=datetime(2024, 7, 4, 18, 0),
            location="Loch Ness, Scotland",
            contact_type=ContactType.RADIO,
            signal_strength=3.0,
            duration_minutes=5,
            witness_count=2,
        )
    except ValidationError as e:
        print_validation_errors(e, "bad contact_id prefix")


if __name__ == "__main__":
    main()
