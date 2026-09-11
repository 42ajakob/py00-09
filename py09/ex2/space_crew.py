from datetime import datetime
from typing import List
from enum import Enum

from pydantic import BaseModel, Field, ValidationError, model_validator


class Rank(str, Enum):
    CADET = "cadet"
    OFFICER = "officer"
    LIEUTENANT = "lieutenant"
    CAPTAIN = "captain"
    COMMANDER = "commander"


class CrewMember(BaseModel):
    member_id: str = Field(..., min_length=3, max_length=10)
    name: str = Field(..., min_length=2, max_length=50)
    rank: Rank
    age: int = Field(..., ge=18, le=80)
    specialization: str = Field(..., min_length=3, max_length=30)
    years_experience: int = Field(..., ge=0, le=50)
    is_active: bool = True


class SpaceMission(BaseModel):
    mission_id: str = Field(..., min_length=5, max_length=15)
    mission_name: str = Field(..., min_length=3, max_length=100)
    destination: str = Field(..., min_length=3, max_length=50)
    launch_date: datetime
    duration_days: int = Field(..., ge=1, le=3650)
    crew: List[CrewMember] = Field(..., min_length=1, max_length=12)
    mission_status: str = "planned"
    budget_millions: float = Field(..., ge=1.0, le=10000.0)

    @model_validator(mode="after")
    def check_safety_rules(self) -> "SpaceMission":
        if not self.mission_id.startswith("M"):
            raise ValueError('Mission ID must start with "M"')

        has_senior_officer = any(
            member.rank in (Rank.COMMANDER, Rank.CAPTAIN)
            for member in self.crew
        )
        if not has_senior_officer:
            raise ValueError(
                "Mission must have at least one Commander or Captain"
            )

        if self.duration_days > 365:
            experienced_count = sum(
                1 for member in self.crew if member.years_experience >= 5
            )
            if experienced_count < len(self.crew) / 2:
                raise ValueError(
                    "Long missions (> 365 days) require at least "
                    "50% experienced crew (5+ years)"
                )

        if not all(member.is_active for member in self.crew):
            raise ValueError("All crew members must be active")

        return self


def print_mission(mission: SpaceMission) -> None:
    print("Valid mission created:")
    print(f"Mission: {mission.mission_name}")
    print(f"ID: {mission.mission_id}")
    print(f"Destination: {mission.destination}")
    print(f"Duration: {mission.duration_days} days")
    print(f"Budget: ${mission.budget_millions}M")
    print(f"Crew size: {len(mission.crew)}")
    print("Crew members:")
    for member in mission.crew:
        crew_line = (
            f"- {member.name} ({member.rank.value}) - "
            f"{member.specialization}"
        )
        print(crew_line)


def print_validation_errors(e: ValidationError, label: str) -> None:
    print("Expected validation error:")
    for error in e.errors():
        print(error["msg"].removeprefix("Value error, "))
    print()


def main() -> None:
    print("Space Mission Crew Validation")
    print("=" * 41)

    # 1. Valid mission
    valid_mission = SpaceMission(
        mission_id="M2024_MARS",
        mission_name="Mars Colony Establishment",
        destination="Mars",
        launch_date=datetime(2024, 11, 1, 8, 0),
        duration_days=900,
        budget_millions=2500.0,
        crew=[
            CrewMember(
                member_id="CM001",
                name="Sarah Connor",
                rank=Rank.COMMANDER,
                age=45,
                specialization="Mission Command",
                years_experience=20,
            ),
            CrewMember(
                member_id="CM002",
                name="John Smith",
                rank=Rank.LIEUTENANT,
                age=34,
                specialization="Navigation",
                years_experience=8,
            ),
            CrewMember(
                member_id="CM003",
                name="Alice Johnson",
                rank=Rank.OFFICER,
                age=29,
                specialization="Engineering",
                years_experience=6,
            ),
        ],
    )
    print_mission(valid_mission)

    print()
    print("=" * 41)

    # 2. Invalid: no Commander or Captain
    try:
        SpaceMission(
            mission_id="M2024_MOON",
            mission_name="Lunar Survey",
            destination="Moon",
            launch_date=datetime(2024, 9, 1, 6, 0),
            duration_days=30,
            budget_millions=150.0,
            crew=[
                CrewMember(
                    member_id="CM010",
                    name="Bob Lee",
                    rank=Rank.LIEUTENANT,
                    age=31,
                    specialization="Navigation",
                    years_experience=4,
                ),
                CrewMember(
                    member_id="CM011",
                    name="Nina Patel",
                    rank=Rank.OFFICER,
                    age=27,
                    specialization="Geology",
                    years_experience=3,
                ),
            ],
        )
    except ValidationError as e:
        print_validation_errors(e, "no commander or captain")

    # 3. Invalid: long mission without enough experienced crew
    try:
        SpaceMission(
            mission_id="M2024_JUP",
            mission_name="Jupiter Flyby",
            destination="Jupiter",
            launch_date=datetime(2024, 10, 1, 6, 0),
            duration_days=700,
            budget_millions=5000.0,
            crew=[
                CrewMember(
                    member_id="CM020",
                    name="Kara Zor",
                    rank=Rank.CAPTAIN,
                    age=40,
                    specialization="Command",
                    years_experience=15,
                ),
                CrewMember(
                    member_id="CM021",
                    name="Tom Reyes",
                    rank=Rank.CADET,
                    age=22,
                    specialization="Support",
                    years_experience=1,
                ),
                CrewMember(
                    member_id="CM022",
                    name="Liam Wu",
                    rank=Rank.OFFICER,
                    age=25,
                    specialization="Engineering",
                    years_experience=2,
                ),
            ],
        )
    except ValidationError as e:
        print_validation_errors(e, "long mission, inexperienced crew")

    # 4. Invalid: inactive crew member
    try:
        SpaceMission(
            mission_id="M2024_VEN",
            mission_name="Venus Atmospheric Study",
            destination="Venus",
            launch_date=datetime(2024, 12, 1, 6, 0),
            duration_days=200,
            budget_millions=1200.0,
            crew=[
                CrewMember(
                    member_id="CM030",
                    name="Rex Grant",
                    rank=Rank.COMMANDER,
                    age=50,
                    specialization="Command",
                    years_experience=25,
                ),
                CrewMember(
                    member_id="CM031",
                    name="Mia Chen",
                    rank=Rank.OFFICER,
                    age=33,
                    specialization="Science",
                    years_experience=7,
                    is_active=False,
                ),
            ],
        )
    except ValidationError as e:
        print_validation_errors(e, "inactive crew member")

    # 5. Invalid: mission_id doesn't start with "M"
    try:
        SpaceMission(
            mission_id="X2024_SAT",
            mission_name="Saturn Ring Survey",
            destination="Saturn",
            launch_date=datetime(2025, 1, 1, 6, 0),
            duration_days=500,
            budget_millions=3000.0,
            crew=[
                CrewMember(
                    member_id="CM040",
                    name="Eve Torres",
                    rank=Rank.CAPTAIN,
                    age=42,
                    specialization="Command",
                    years_experience=18,
                ),
            ],
        )
    except ValidationError as e:
        print_validation_errors(e, "bad mission_id prefix")


if __name__ == "__main__":
    main()
