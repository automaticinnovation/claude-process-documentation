"""
Interactive interviewer for gathering process information.
"""

from typing import List, Optional, Dict
from rich.console import Console
from rich.prompt import Prompt, Confirm, IntPrompt
from rich.panel import Panel
from rich.table import Table
from .models import Process, Step, Decision, Role, StepType


class ProcessInterviewer:
    """Interactive interviewer that collects process information from users."""

    def __init__(self):
        self.console = Console()
        self.process_data: Dict = {}
        self.steps: List[Step] = []
        self.roles: List[Role] = []

    def welcome(self):
        """Display welcome message."""
        self.console.print(
            Panel(
                "[bold cyan]Welcome to the Process Documentation Generator![/bold cyan]\n\n"
                "I'll guide you through documenting your workflow by asking questions.\n"
                "Your answers will be used to generate comprehensive process documentation\n"
                "and visual process maps.",
                title="🎯 Process Documentation",
                border_style="cyan",
            )
        )
        self.console.print()

    def gather_basic_info(self) -> Dict:
        """Gather basic process information."""
        self.console.print("[bold yellow]📋 Basic Process Information[/bold yellow]\n")

        name = Prompt.ask("What is the [bold]name[/bold] of the process?")
        description = Prompt.ask(
            "Describe the process in [bold]one sentence[/bold]"
        )
        owner = Prompt.ask(
            "Who is the [bold]process owner[/bold]? (name/role)",
            default="Not specified",
        )
        department = Prompt.ask(
            "Which [bold]department[/bold] owns this process?",
            default="",
        )
        objective = Prompt.ask(
            "What is the main [bold]objective[/bold] of this process?",
            default="",
        )

        return {
            "name": name,
            "description": description,
            "owner": owner if owner != "Not specified" else None,
            "department": department or None,
            "objective": objective or None,
        }

    def gather_triggers(self) -> List[str]:
        """Gather process triggers."""
        self.console.print("\n[bold yellow]🎬 Process Triggers[/bold yellow]\n")
        triggers = []

        while True:
            trigger = Prompt.ask(
                f"What triggers this process to start? (trigger #{len(triggers) + 1}, or press Enter to skip)",
                default="",
            )
            if not trigger:
                break
            triggers.append(trigger)

            if not Confirm.ask("Add another trigger?", default=False):
                break

        return triggers

    def gather_steps(self) -> List[Step]:
        """Gather process steps through interactive questions."""
        self.console.print("\n[bold yellow]👣 Process Steps[/bold yellow]\n")

        num_steps = IntPrompt.ask(
            "How many [bold]main steps[/bold] are in this process?",
            default=3,
        )

        steps = []

        for i in range(num_steps):
            self.console.print(f"\n[bold cyan]Step {i + 1}[/bold cyan]")

            name = Prompt.ask(f"  Step {i + 1} - What happens in this step?")
            description = Prompt.ask(
                f"  Step {i + 1} - Describe this step in detail",
                default=name,
            )
            role = Prompt.ask(f"  Step {i + 1} - Who is responsible?")

            # Determine step type
            is_decision = Confirm.ask(
                f"  Step {i + 1} - Are there any decisions made?",
                default=False,
            )

            decision = None
            next_step = None

            if is_decision:
                step_type = StepType.DECISION
                condition = Prompt.ask(
                    f"  Step {i + 1} - What is the decision about?"
                )

                # Ask about decision branches
                self.console.print(
                    "  [dim]What happens based on the decision?[/dim]"
                )
                true_action = Prompt.ask("    If YES/TRUE, what happens next?")
                false_action = Prompt.ask("    If NO/FALSE, what happens next?")

                decision = Decision(
                    condition=condition,
                    true_next=i + 2 if i + 2 <= num_steps else None,
                    false_next=i + 2 if i + 2 <= num_steps else None,
                )
            else:
                step_type = StepType.ACTION
                next_step = i + 2 if i + 1 < num_steps else None

            # Optional details
            inputs = []
            outputs = []

            if Confirm.ask(
                f"  Step {i + 1} - Specify inputs/outputs?", default=False
            ):
                input_str = Prompt.ask(
                    "    Inputs (comma-separated)", default=""
                )
                if input_str:
                    inputs = [x.strip() for x in input_str.split(",")]

                output_str = Prompt.ask(
                    "    Outputs (comma-separated)", default=""
                )
                if output_str:
                    outputs = [x.strip() for x in output_str.split(",")]

            # Duration estimate
            duration = None
            if Confirm.ask(
                f"  Step {i + 1} - Add duration estimate?", default=False
            ):
                duration = Prompt.ask("    Estimated duration (e.g., '5 minutes', '2 hours')")

            step = Step(
                id=i + 1,
                name=name,
                description=description,
                role=role,
                type=step_type,
                inputs=inputs,
                outputs=outputs,
                duration_estimate=duration,
                decision=decision,
                next_step=next_step,
            )

            steps.append(step)

        return steps

    def gather_success_criteria(self) -> List[str]:
        """Gather success criteria."""
        self.console.print("\n[bold yellow]✅ Success Criteria[/bold yellow]\n")
        criteria = []

        while True:
            criterion = Prompt.ask(
                f"What indicates this process was successful? (criterion #{len(criteria) + 1}, or press Enter to skip)",
                default="",
            )
            if not criterion:
                break
            criteria.append(criterion)

            if not Confirm.ask("Add another criterion?", default=False):
                break

        return criteria

    def gather_exceptions(self) -> List[str]:
        """Gather exception handling information."""
        self.console.print("\n[bold yellow]⚠️  Exception Handling[/bold yellow]\n")
        exceptions = []

        while True:
            exception = Prompt.ask(
                f"What are common exceptions or errors? (exception #{len(exceptions) + 1}, or press Enter to skip)",
                default="",
            )
            if not exception:
                break
            exceptions.append(exception)

            if not Confirm.ask("Add another exception?", default=False):
                break

        return exceptions

    def review_process(self, process: Process):
        """Display a review of the gathered process information."""
        self.console.print("\n[bold green]📊 Process Review[/bold green]\n")

        # Basic info table
        info_table = Table(title="Process Information", show_header=False)
        info_table.add_column("Field", style="cyan")
        info_table.add_column("Value", style="white")

        info_table.add_row("Name", process.name)
        info_table.add_row("Description", process.description)
        if process.owner:
            info_table.add_row("Owner", process.owner)
        if process.department:
            info_table.add_row("Department", process.department)
        if process.objective:
            info_table.add_row("Objective", process.objective)

        self.console.print(info_table)
        self.console.print()

        # Steps table
        steps_table = Table(title="Process Steps")
        steps_table.add_column("ID", style="cyan", width=4)
        steps_table.add_column("Name", style="yellow")
        steps_table.add_column("Role", style="green")
        steps_table.add_column("Type", style="magenta")

        for step in process.steps:
            steps_table.add_row(
                str(step.id),
                step.name,
                step.role,
                step.type.value,
            )

        self.console.print(steps_table)

    def conduct_interview(self) -> Process:
        """Conduct the full interview process."""
        self.welcome()

        # Gather all information
        basic_info = self.gather_basic_info()
        triggers = self.gather_triggers()
        steps = self.gather_steps()
        success_criteria = self.gather_success_criteria()
        exceptions = self.gather_exceptions()

        # Get unique roles from steps
        unique_roles = list(set(step.role for step in steps))
        roles = [Role(name=role_name) for role_name in unique_roles]

        # Create process object
        process = Process(
            name=basic_info["name"],
            description=basic_info["description"],
            owner=basic_info["owner"],
            department=basic_info["department"],
            objective=basic_info["objective"],
            steps=steps,
            roles=roles,
            triggers=triggers,
            success_criteria=success_criteria,
            exceptions=exceptions,
        )

        # Review with user
        self.review_process(process)

        # Confirm
        if Confirm.ask(
            "\n[bold]Is this information correct?[/bold]", default=True
        ):
            self.console.print(
                "\n[bold green]✓ Process documented successfully![/bold green]\n"
            )
            return process
        else:
            self.console.print(
                "\n[yellow]Please run the interview again to make changes.[/yellow]\n"
            )
            return None
