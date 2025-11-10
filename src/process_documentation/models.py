"""
Data models for process documentation.
"""

from typing import List, Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, validator


class StepType(str, Enum):
    """Type of process step."""
    ACTION = "action"
    DECISION = "decision"
    START = "start"
    END = "end"
    SUBPROCESS = "subprocess"


class Decision(BaseModel):
    """Represents a decision point in a process."""
    condition: str = Field(..., description="The decision condition or question")
    true_next: Optional[int] = Field(None, description="Next step ID if condition is true")
    false_next: Optional[int] = Field(None, description="Next step ID if condition is false")
    options: Optional[Dict[str, int]] = Field(None, description="Multiple choice options")


class Role(BaseModel):
    """Represents a role responsible for process steps."""
    name: str = Field(..., description="Role name")
    department: Optional[str] = Field(None, description="Department")
    responsibilities: List[str] = Field(default_factory=list, description="Key responsibilities")


class Step(BaseModel):
    """Represents a single step in a process."""
    id: int = Field(..., description="Unique step identifier")
    name: str = Field(..., description="Step name")
    description: str = Field(..., description="Detailed step description")
    role: str = Field(..., description="Role responsible for this step")
    type: StepType = Field(default=StepType.ACTION, description="Type of step")
    inputs: List[str] = Field(default_factory=list, description="Required inputs")
    outputs: List[str] = Field(default_factory=list, description="Produced outputs")
    duration_estimate: Optional[str] = Field(None, description="Estimated duration")
    tools: List[str] = Field(default_factory=list, description="Tools or systems used")
    decision: Optional[Decision] = Field(None, description="Decision details if type is DECISION")
    notes: Optional[str] = Field(None, description="Additional notes")
    next_step: Optional[int] = Field(None, description="Next step ID for linear flows")

    @validator("decision")
    def validate_decision(cls, v, values):
        """Ensure decision is provided for decision-type steps."""
        if values.get("type") == StepType.DECISION and v is None:
            raise ValueError("Decision details required for decision-type steps")
        return v


class Process(BaseModel):
    """Represents a complete business process."""
    name: str = Field(..., description="Process name")
    description: str = Field(..., description="Process description")
    owner: Optional[str] = Field(None, description="Process owner")
    department: Optional[str] = Field(None, description="Owning department")
    objective: Optional[str] = Field(None, description="Process objective")
    scope: Optional[str] = Field(None, description="Process scope")
    steps: List[Step] = Field(default_factory=list, description="Process steps")
    roles: List[Role] = Field(default_factory=list, description="Involved roles")
    triggers: List[str] = Field(default_factory=list, description="Process triggers")
    success_criteria: List[str] = Field(default_factory=list, description="Success metrics")
    exceptions: List[str] = Field(default_factory=list, description="Exception handling")
    frequency: Optional[str] = Field(None, description="How often process runs")
    tags: List[str] = Field(default_factory=list, description="Process tags")
    metadata: Dict[str, Any] = Field(default_factory=dict, description="Additional metadata")

    @validator("steps")
    def validate_steps(cls, v):
        """Ensure steps have unique IDs."""
        if not v:
            raise ValueError("Process must have at least one step")
        ids = [step.id for step in v]
        if len(ids) != len(set(ids)):
            raise ValueError("Step IDs must be unique")
        return v

    def get_step_by_id(self, step_id: int) -> Optional[Step]:
        """Get a step by its ID."""
        for step in self.steps:
            if step.id == step_id:
                return step
        return None

    def get_steps_by_role(self, role: str) -> List[Step]:
        """Get all steps assigned to a specific role."""
        return [step for step in self.steps if step.role == role]

    def get_start_step(self) -> Optional[Step]:
        """Get the starting step of the process."""
        for step in self.steps:
            if step.type == StepType.START:
                return step
        # If no explicit start, return first step
        return self.steps[0] if self.steps else None

    def get_decision_points(self) -> List[Step]:
        """Get all decision point steps."""
        return [step for step in self.steps if step.type == StepType.DECISION]

    def get_all_roles(self) -> List[str]:
        """Get all unique roles mentioned in steps."""
        return list(set(step.role for step in self.steps))

    def to_dict(self) -> Dict[str, Any]:
        """Convert process to dictionary with proper enum serialization."""
        data = self.model_dump(mode='python')
        # Recursively convert all enums to their string values
        return self._serialize_dict(data)

    @staticmethod
    def _serialize_dict(obj: Any) -> Any:
        """Recursively serialize objects, converting enums to strings."""
        if isinstance(obj, dict):
            return {k: Process._serialize_dict(v) for k, v in obj.items()}
        elif isinstance(obj, list):
            return [Process._serialize_dict(item) for item in obj]
        elif isinstance(obj, Enum):
            return obj.value
        else:
            return obj

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "Process":
        """Create process from dictionary."""
        return cls(**data)
