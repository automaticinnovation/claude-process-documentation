# Process Documentation Generator

An intelligent tool that interviews clients about their workflows and automatically generates comprehensive process documentation and visual process maps.

## Features

- **Interactive Interview System**: Guided questionnaire that extracts workflow information through natural conversation
- **Smart Process Mapping**: Automatically generates visual flowcharts in Mermaid format
- **Comprehensive Documentation**: Creates detailed markdown documentation with process steps, roles, and decision points
- **Multiple Export Formats**: Exports to markdown, HTML, and Mermaid diagrams
- **Validation & Analysis**: Validates process logic and identifies potential bottlenecks
- **Template System**: Customizable templates for different documentation styles

## Installation

```bash
# Clone the repository
git clone https://github.com/automaticinnovation/claude-process-documentation.git
cd claude-process-documentation

# Install the package
pip install -e .

# Or install with development dependencies
pip install -e ".[dev]"
```

## Quick Start

### Interactive Mode

Start an interactive interview session to document a new process:

```bash
process-doc interview
```

The tool will guide you through questions about:
- Process name and description
- Process steps and sequence
- Roles and responsibilities
- Decision points and conditions
- Inputs and outputs
- Success criteria

### Generate Documentation

After the interview, generate documentation:

```bash
process-doc generate --input workflow.yaml --format markdown
```

### Generate Process Map

Create a visual flowchart:

```bash
process-doc generate --input workflow.yaml --format mermaid
```

### All-in-One

Run interview and generate all outputs:

```bash
process-doc create --name "Customer Onboarding"
```

## Usage Examples

### Example 1: Document a Simple Approval Process

```bash
$ process-doc interview

Welcome to the Process Documentation Generator!

Let's document your workflow. I'll ask you some questions.

What is the name of the process? Customer Approval Process

Describe the process in one sentence: Approve new customer accounts

How many main steps are in this process? 3

Step 1 - What happens in this step? Submit customer application
Step 1 - Who is responsible? Sales Team
Step 1 - Are there any decisions made? (y/n) n

Step 2 - What happens in this step? Review application
Step 2 - Who is responsible? Compliance Team
Step 2 - Are there any decisions made? (y/n) y
Step 2 - What is the decision about? Is customer eligible?
Step 2 - If yes, what happens next? Approve account
Step 2 - If no, what happens next? Reject application

Step 3 - What happens in this step? Notify customer
Step 3 - Who is responsible? Customer Service
Step 3 - Are there any decisions made? (y/n) n

Process documented successfully!
Generated files:
  - customer_approval_process.md
  - customer_approval_process_flowchart.mmd
  - customer_approval_process.yaml
```

### Example 2: Use YAML Input

Create a YAML file defining your process:

```yaml
process:
  name: "Invoice Processing"
  description: "Process for handling vendor invoices"
  steps:
    - id: 1
      name: "Receive Invoice"
      description: "Invoice received from vendor"
      role: "Accounts Payable"
      type: "action"
    - id: 2
      name: "Validate Invoice"
      description: "Check invoice details and PO match"
      role: "Accounts Payable"
      type: "decision"
      conditions:
        - condition: "Invoice valid?"
          true_next: 3
          false_next: 5
    - id: 3
      name: "Approve Payment"
      description: "Approve invoice for payment"
      role: "Manager"
      type: "action"
    - id: 4
      name: "Process Payment"
      description: "Execute payment to vendor"
      role: "Finance"
      type: "action"
    - id: 5
      name: "Return to Vendor"
      description: "Send invoice back for correction"
      role: "Accounts Payable"
      type: "action"
```

Generate documentation from YAML:

```bash
process-doc generate --input invoice_process.yaml --output docs/ --format all
```

## Output Examples

### Markdown Documentation

The tool generates comprehensive markdown documentation including:

- Process overview and objectives
- Step-by-step instructions
- Role responsibilities
- Decision trees
- Inputs and outputs
- Exception handling
- Metrics and KPIs

### Mermaid Flowcharts

Visual process maps using Mermaid syntax:

```mermaid
flowchart TD
    Start([Start]) --> Step1[Receive Invoice<br/>Accounts Payable]
    Step1 --> Step2{Validate Invoice<br/>Accounts Payable}
    Step2 -->|Valid| Step3[Approve Payment<br/>Manager]
    Step2 -->|Invalid| Step5[Return to Vendor<br/>Accounts Payable]
    Step3 --> Step4[Process Payment<br/>Finance]
    Step4 --> End([End])
    Step5 --> End
```

## Configuration

Create a `config.yaml` file to customize behavior:

```yaml
interview:
  max_steps: 20
  save_session: true

output:
  default_format: markdown
  include_metadata: true

templates:
  documentation: "templates/custom_doc.md.j2"
  flowchart: "templates/custom_flowchart.mmd.j2"
```

## Project Structure

```
claude-process-documentation/
├── src/
│   └── process_documentation/
│       ├── __init__.py
│       ├── cli.py              # CLI interface
│       ├── interviewer.py      # Interactive interview logic
│       ├── models.py           # Data models (Process, Step, etc.)
│       ├── generator.py        # Documentation generator
│       ├── flowchart.py        # Flowchart/process map generator
│       ├── validator.py        # Process validation
│       └── templates/          # Jinja2 templates
│           ├── process.md.j2
│           └── flowchart.mmd.j2
├── examples/                   # Example workflows
├── tests/                      # Unit tests
├── pyproject.toml
└── README.md
```

## Advanced Features

### Process Analysis

The tool can analyze your process and provide insights:

```bash
process-doc analyze --input workflow.yaml
```

Provides:
- Bottleneck identification
- Cycle time estimation
- Role workload distribution
- Complexity metrics

### Template Customization

Create custom templates for your documentation style:

```bash
process-doc template create --name custom
process-doc generate --input workflow.yaml --template custom
```

### Batch Processing

Document multiple processes at once:

```bash
process-doc batch --input-dir processes/ --output-dir docs/
```

## Contributing

Contributions are welcome! Please see [CONTRIBUTING.md](CONTRIBUTING.md) for guidelines.

## License

MIT License - see [LICENSE](LICENSE) file for details.

## Support

For issues, questions, or suggestions:
- GitHub Issues: https://github.com/automaticinnovation/claude-process-documentation/issues
- Email: info@automaticinnovation.com

## Roadmap

- [ ] Web UI interface
- [ ] Integration with process mining tools
- [ ] AI-powered process optimization suggestions
- [ ] Export to BPMN format
- [ ] Collaboration features
- [ ] Version control for processes
- [ ] Integration with project management tools
