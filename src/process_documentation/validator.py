"""
Process validator for checking process model integrity and logic.
"""

from typing import List, Dict, Set
from .models import Process, Step, StepType


class ValidationError:
    """Represents a validation error."""

    def __init__(self, severity: str, message: str, step_id: int = None):
        self.severity = severity  # 'error', 'warning', 'info'
        self.message = message
        self.step_id = step_id

    def __str__(self):
        prefix = f"Step {self.step_id}: " if self.step_id else ""
        return f"[{self.severity.upper()}] {prefix}{self.message}"


class ProcessValidator:
    """Validates process models for completeness and logical consistency."""

    def __init__(self):
        """Initialize the validator."""
        self.errors: List[ValidationError] = []

    def validate(self, process: Process) -> List[ValidationError]:
        """
        Validate a process model.

        Args:
            process: Process to validate

        Returns:
            List of validation errors/warnings
        """
        self.errors = []

        # Run all validation checks
        self._validate_basic_info(process)
        self._validate_steps(process)
        self._validate_flow(process)
        self._validate_roles(process)
        self._validate_decisions(process)
        self._validate_completeness(process)

        return self.errors

    def _validate_basic_info(self, process: Process):
        """Validate basic process information."""
        if not process.name or not process.name.strip():
            self.errors.append(
                ValidationError("error", "Process name is required")
            )

        if not process.description or not process.description.strip():
            self.errors.append(
                ValidationError("error", "Process description is required")
            )

        if not process.owner:
            self.errors.append(
                ValidationError("warning", "Process owner not specified")
            )

    def _validate_steps(self, process: Process):
        """Validate process steps."""
        if not process.steps:
            self.errors.append(
                ValidationError("error", "Process must have at least one step")
            )
            return

        # Check for duplicate step IDs
        step_ids = [step.id for step in process.steps]
        if len(step_ids) != len(set(step_ids)):
            self.errors.append(
                ValidationError("error", "Duplicate step IDs found")
            )

        # Check each step
        for step in process.steps:
            if not step.name or not step.name.strip():
                self.errors.append(
                    ValidationError(
                        "error", "Step name is required", step_id=step.id
                    )
                )

            if not step.role or not step.role.strip():
                self.errors.append(
                    ValidationError(
                        "error", "Step role is required", step_id=step.id
                    )
                )

            if not step.description or not step.description.strip():
                self.errors.append(
                    ValidationError(
                        "warning",
                        "Step description is missing",
                        step_id=step.id,
                    )
                )

    def _validate_flow(self, process: Process):
        """Validate process flow logic."""
        if not process.steps:
            return

        # Check for orphaned steps (steps not connected to anything)
        step_ids = {step.id for step in process.steps}
        referenced_ids: Set[int] = set()

        for step in process.steps:
            if step.next_step:
                referenced_ids.add(step.next_step)

            if step.decision:
                if step.decision.true_next:
                    referenced_ids.add(step.decision.true_next)
                if step.decision.false_next:
                    referenced_ids.add(step.decision.false_next)
                if step.decision.options:
                    for next_id in step.decision.options.values():
                        referenced_ids.add(next_id)

        # Check for invalid references
        for ref_id in referenced_ids:
            if ref_id not in step_ids:
                self.errors.append(
                    ValidationError(
                        "error",
                        f"Reference to non-existent step ID: {ref_id}",
                    )
                )

        # Check for unreachable steps (except first step)
        first_step_id = process.steps[0].id
        reachable = self._find_reachable_steps(process, first_step_id)

        for step in process.steps:
            if step.id != first_step_id and step.id not in reachable:
                self.errors.append(
                    ValidationError(
                        "warning",
                        f"Step may be unreachable",
                        step_id=step.id,
                    )
                )

    def _find_reachable_steps(
        self, process: Process, start_id: int, visited: Set[int] = None
    ) -> Set[int]:
        """Find all steps reachable from a starting step."""
        if visited is None:
            visited = set()

        if start_id in visited:
            return visited

        visited.add(start_id)

        step = process.get_step_by_id(start_id)
        if not step:
            return visited

        # Follow next_step
        if step.next_step:
            self._find_reachable_steps(process, step.next_step, visited)

        # Follow decision branches
        if step.decision:
            if step.decision.true_next:
                self._find_reachable_steps(
                    process, step.decision.true_next, visited
                )
            if step.decision.false_next:
                self._find_reachable_steps(
                    process, step.decision.false_next, visited
                )
            if step.decision.options:
                for next_id in step.decision.options.values():
                    self._find_reachable_steps(process, next_id, visited)

        return visited

    def _validate_roles(self, process: Process):
        """Validate roles consistency."""
        # Get roles from steps
        step_roles = process.get_all_roles()

        # Get defined roles
        defined_roles = {role.name for role in process.roles}

        # Check if all step roles are defined
        for role in step_roles:
            if role not in defined_roles:
                self.errors.append(
                    ValidationError(
                        "info",
                        f"Role '{role}' used in steps but not defined in roles list",
                    )
                )

        # Check for unused roles
        for role in defined_roles:
            if role not in step_roles:
                self.errors.append(
                    ValidationError(
                        "info",
                        f"Role '{role}' defined but not used in any steps",
                    )
                )

    def _validate_decisions(self, process: Process):
        """Validate decision points."""
        for step in process.steps:
            if step.type == StepType.DECISION:
                if not step.decision:
                    self.errors.append(
                        ValidationError(
                            "error",
                            "Decision step must have decision details",
                            step_id=step.id,
                        )
                    )
                elif not step.decision.condition:
                    self.errors.append(
                        ValidationError(
                            "error",
                            "Decision must have a condition",
                            step_id=step.id,
                        )
                    )

    def _validate_completeness(self, process: Process):
        """Check for completeness of process documentation."""
        if not process.triggers:
            self.errors.append(
                ValidationError(
                    "info", "Consider adding process triggers/start conditions"
                )
            )

        if not process.success_criteria:
            self.errors.append(
                ValidationError(
                    "info", "Consider adding success criteria/KPIs"
                )
            )

        if not process.objective:
            self.errors.append(
                ValidationError("info", "Consider adding process objective")
            )

        # Check if steps have duration estimates
        steps_without_duration = [
            step for step in process.steps if not step.duration_estimate
        ]
        if len(steps_without_duration) == len(process.steps):
            self.errors.append(
                ValidationError(
                    "info", "Consider adding duration estimates to steps"
                )
            )

    def is_valid(self) -> bool:
        """
        Check if the last validation had any errors.

        Returns:
            True if no errors, False otherwise
        """
        return not any(error.severity == "error" for error in self.errors)

    def get_summary(self) -> Dict[str, int]:
        """
        Get a summary of validation results.

        Returns:
            Dictionary with counts of errors, warnings, and info messages
        """
        return {
            "errors": sum(1 for e in self.errors if e.severity == "error"),
            "warnings": sum(1 for e in self.errors if e.severity == "warning"),
            "info": sum(1 for e in self.errors if e.severity == "info"),
        }
