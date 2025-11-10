"""
Unit tests for process models.
"""

import pytest
from process_documentation.models import (
    Process,
    Step,
    Decision,
    Role,
    StepType,
)


def test_role_creation():
    """Test creating a role."""
    role = Role(name="Manager", department="Operations")
    assert role.name == "Manager"
    assert role.department == "Operations"


def test_decision_creation():
    """Test creating a decision."""
    decision = Decision(
        condition="Is amount over $1000?", true_next=2, false_next=3
    )
    assert decision.condition == "Is amount over $1000?"
    assert decision.true_next == 2
    assert decision.false_next == 3


def test_step_creation():
    """Test creating a step."""
    step = Step(
        id=1,
        name="Review Document",
        description="Review the submitted document",
        role="Manager",
        type=StepType.ACTION,
    )
    assert step.id == 1
    assert step.name == "Review Document"
    assert step.role == "Manager"
    assert step.type == StepType.ACTION


def test_step_with_decision():
    """Test creating a decision step."""
    decision = Decision(condition="Approve?", true_next=2, false_next=3)
    step = Step(
        id=1,
        name="Approval Decision",
        description="Decide whether to approve",
        role="Manager",
        type=StepType.DECISION,
        decision=decision,
    )
    assert step.type == StepType.DECISION
    assert step.decision.condition == "Approve?"


def test_process_creation():
    """Test creating a complete process."""
    steps = [
        Step(
            id=1,
            name="Start",
            description="Begin process",
            role="User",
            type=StepType.ACTION,
            next_step=2,
        ),
        Step(
            id=2,
            name="Review",
            description="Review submission",
            role="Manager",
            type=StepType.ACTION,
        ),
    ]

    roles = [Role(name="User"), Role(name="Manager")]

    process = Process(
        name="Test Process",
        description="A test process",
        steps=steps,
        roles=roles,
        triggers=["Manual start"],
        success_criteria=["Task completed"],
    )

    assert process.name == "Test Process"
    assert len(process.steps) == 2
    assert len(process.roles) == 2
    assert len(process.triggers) == 1


def test_process_get_step_by_id():
    """Test retrieving steps by ID."""
    steps = [
        Step(
            id=1,
            name="Step 1",
            description="First step",
            role="User",
            next_step=2,
        ),
        Step(id=2, name="Step 2", description="Second step", role="User"),
    ]

    process = Process(
        name="Test", description="Test process", steps=steps, roles=[]
    )

    step = process.get_step_by_id(1)
    assert step is not None
    assert step.name == "Step 1"

    step = process.get_step_by_id(99)
    assert step is None


def test_process_get_steps_by_role():
    """Test retrieving steps by role."""
    steps = [
        Step(id=1, name="Step 1", description="First", role="Manager"),
        Step(id=2, name="Step 2", description="Second", role="User"),
        Step(id=3, name="Step 3", description="Third", role="Manager"),
    ]

    process = Process(
        name="Test", description="Test process", steps=steps, roles=[]
    )

    manager_steps = process.get_steps_by_role("Manager")
    assert len(manager_steps) == 2
    assert all(step.role == "Manager" for step in manager_steps)


def test_process_get_all_roles():
    """Test getting all unique roles."""
    steps = [
        Step(id=1, name="Step 1", description="First", role="Manager"),
        Step(id=2, name="Step 2", description="Second", role="User"),
        Step(id=3, name="Step 3", description="Third", role="Manager"),
        Step(id=4, name="Step 4", description="Fourth", role="Admin"),
    ]

    process = Process(
        name="Test", description="Test process", steps=steps, roles=[]
    )

    roles = process.get_all_roles()
    assert len(roles) == 3
    assert "Manager" in roles
    assert "User" in roles
    assert "Admin" in roles


def test_process_to_dict():
    """Test converting process to dictionary."""
    steps = [
        Step(
            id=1,
            name="Step 1",
            description="First step",
            role="User",
        )
    ]

    process = Process(
        name="Test Process",
        description="A test",
        steps=steps,
        roles=[],
    )

    process_dict = process.to_dict()
    assert isinstance(process_dict, dict)
    assert process_dict["name"] == "Test Process"
    assert len(process_dict["steps"]) == 1


def test_process_from_dict():
    """Test creating process from dictionary."""
    data = {
        "name": "Test Process",
        "description": "A test process",
        "steps": [
            {
                "id": 1,
                "name": "Step 1",
                "description": "First step",
                "role": "User",
                "type": "action",
            }
        ],
        "roles": [],
        "triggers": [],
        "success_criteria": [],
        "exceptions": [],
    }

    process = Process.from_dict(data)
    assert process.name == "Test Process"
    assert len(process.steps) == 1


def test_process_validation_no_steps():
    """Test that process requires steps."""
    with pytest.raises(ValueError):
        Process(
            name="Test", description="Test process", steps=[], roles=[]
        )


def test_process_validation_duplicate_ids():
    """Test that duplicate step IDs are not allowed."""
    steps = [
        Step(id=1, name="Step 1", description="First", role="User"),
        Step(id=1, name="Step 2", description="Second", role="User"),
    ]

    with pytest.raises(ValueError):
        Process(
            name="Test", description="Test process", steps=steps, roles=[]
        )


def test_decision_step_validation():
    """Test that decision steps require decision details."""
    with pytest.raises(ValueError):
        Step(
            id=1,
            name="Decision",
            description="A decision",
            role="Manager",
            type=StepType.DECISION,
            decision=None,  # Should raise error
        )
