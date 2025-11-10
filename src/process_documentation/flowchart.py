"""
Flowchart generator for creating visual process maps.
"""

from typing import Optional, Set
from .models import Process, Step, StepType


class FlowchartGenerator:
    """Generates flowcharts in Mermaid format from process models."""

    def __init__(self):
        """Initialize the flowchart generator."""
        self.visited_steps: Set[int] = set()

    def generate_mermaid(
        self,
        process: Process,
        output_path: Optional[str] = None,
        orientation: str = "TD",
    ) -> str:
        """
        Generate a Mermaid flowchart from a process.

        Args:
            process: Process model to visualize
            output_path: Optional file path to save flowchart
            orientation: Chart orientation (TD=top-down, LR=left-right)

        Returns:
            Mermaid flowchart syntax as string
        """
        lines = [f"flowchart {orientation}"]
        lines.append(f"    Start([Start: {process.name}])")

        # Generate nodes and connections
        for i, step in enumerate(process.steps):
            node_id = f"Step{step.id}"
            node_label = self._format_node_label(step)

            # Add node definition
            if step.type == StepType.DECISION:
                # Diamond shape for decisions
                lines.append(f"    {node_id}{{{node_label}}}")
            elif step.type == StepType.START:
                # Already handled as Start
                continue
            elif step.type == StepType.END:
                # Stadium shape for end
                lines.append(f"    {node_id}([{node_label}])")
            else:
                # Rectangle for actions
                lines.append(f"    {node_id}[{node_label}]")

        # Add connections
        lines.append("")
        lines.append("    %% Connections")

        # Connect start to first step
        if process.steps:
            first_step = process.steps[0]
            lines.append(f"    Start --> Step{first_step.id}")

        # Connect steps
        for step in process.steps:
            connections = self._generate_connections(step, process)
            lines.extend(connections)

        # Add end node if needed
        last_step = process.steps[-1] if process.steps else None
        if last_step:
            lines.append(f"    Step{last_step.id} --> End([End])")

        # Add styling
        lines.extend(self._generate_styling())

        mermaid_code = "\n".join(lines)

        # Save to file if path provided
        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(mermaid_code)

        return mermaid_code

    def _format_node_label(self, step: Step) -> str:
        """
        Format a node label for display.

        Args:
            step: Step to format

        Returns:
            Formatted label string
        """
        # Truncate long names
        name = step.name if len(step.name) <= 30 else step.name[:27] + "..."

        # Add role info
        label = f"{name}<br/>{step.role}"

        return label

    def _generate_connections(self, step: Step, process: Process) -> list:
        """
        Generate connection lines for a step.

        Args:
            step: Step to generate connections for
            process: Parent process

        Returns:
            List of connection lines
        """
        connections = []
        node_id = f"Step{step.id}"

        if step.type == StepType.DECISION and step.decision:
            # Decision node with branches
            if step.decision.true_next:
                true_target = f"Step{step.decision.true_next}"
                connections.append(
                    f"    {node_id} -->|Yes/True| {true_target}"
                )

            if step.decision.false_next:
                false_target = f"Step{step.decision.false_next}"
                connections.append(
                    f"    {node_id} -->|No/False| {false_target}"
                )

            if step.decision.options:
                for option, next_id in step.decision.options.items():
                    target = f"Step{next_id}"
                    connections.append(f"    {node_id} -->|{option}| {target}")

        elif step.next_step:
            # Linear connection
            next_target = f"Step{step.next_step}"
            connections.append(f"    {node_id} --> {next_target}")

        return connections

    def _generate_styling(self) -> list:
        """
        Generate styling directives for the flowchart.

        Returns:
            List of styling lines
        """
        styling = [
            "",
            "    %% Styling",
            "    classDef startEnd fill:#90EE90,stroke:#006400,stroke-width:2px",
            "    classDef decision fill:#FFD700,stroke:#FF8C00,stroke-width:2px",
            "    classDef action fill:#87CEEB,stroke:#4682B4,stroke-width:2px",
            "    class Start,End startEnd",
        ]
        return styling

    def generate_ascii_flowchart(self, process: Process) -> str:
        """
        Generate a simple ASCII text flowchart.

        Args:
            process: Process to visualize

        Returns:
            ASCII flowchart as string
        """
        lines = []
        lines.append(f"\n{'=' * 60}")
        lines.append(f"{process.name.center(60)}")
        lines.append(f"{'=' * 60}\n")

        for i, step in enumerate(process.steps, 1):
            # Step box
            lines.append(f"  Step {i}: {step.name}")
            lines.append(f"  [{step.role}]")

            if step.type == StepType.DECISION and step.decision:
                lines.append(f"  ? {step.decision.condition}")
                lines.append("      |")
                lines.append("      +--[YES]--> (continue)")
                lines.append("      |")
                lines.append("      +--[NO]---> (alternate path)")
            else:
                lines.append("      |")
                lines.append("      v")

            lines.append("")

        lines.append("  [END]")
        lines.append("")

        return "\n".join(lines)

    def generate_html_interactive(
        self, process: Process, output_path: Optional[str] = None
    ) -> str:
        """
        Generate an interactive HTML page with embedded Mermaid diagram.

        Args:
            process: Process to visualize
            output_path: Optional file path to save HTML

        Returns:
            HTML content as string
        """
        mermaid_code = self.generate_mermaid(process)

        html = f"""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{process.name} - Process Map</title>
    <script src="https://cdn.jsdelivr.net/npm/mermaid@10/dist/mermaid.min.js"></script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1400px;
            margin: 0 auto;
            background-color: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 4px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #4682B4;
            padding-bottom: 10px;
        }}
        .info {{
            background-color: #f0f8ff;
            padding: 15px;
            border-radius: 5px;
            margin: 20px 0;
        }}
        .mermaid {{
            text-align: center;
            margin: 30px 0;
        }}
        .metadata {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 15px;
            margin: 20px 0;
        }}
        .metadata-item {{
            background-color: #f9f9f9;
            padding: 10px;
            border-radius: 4px;
        }}
        .metadata-item strong {{
            color: #4682B4;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🔄 {process.name}</h1>

        <div class="info">
            <p><strong>Description:</strong> {process.description}</p>
        </div>

        <div class="metadata">
            <div class="metadata-item">
                <strong>Steps:</strong> {len(process.steps)}
            </div>
            <div class="metadata-item">
                <strong>Roles:</strong> {len(process.roles)}
            </div>
            <div class="metadata-item">
                <strong>Decision Points:</strong> {len([s for s in process.steps if s.decision])}
            </div>
        </div>

        <h2>Process Flow</h2>
        <div class="mermaid">
{mermaid_code}
        </div>

        <h2>Process Steps</h2>
        <ol>
        {"".join([f'<li><strong>{step.name}</strong> - {step.role}</li>' for step in process.steps])}
        </ol>
    </div>

    <script>
        mermaid.initialize({{ startOnLoad: true, theme: 'default' }});
    </script>
</body>
</html>
"""

        if output_path:
            with open(output_path, "w", encoding="utf-8") as f:
                f.write(html)

        return html
