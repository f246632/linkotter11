# GUIDES - How-To Documentation

This directory contains step-by-step guides for various tasks and workflows.

## Main Guides

### README.md
Primary developer guide covering:
- Architecture overview and system layers
- Coding conventions for adding new features
- Pydantic model conventions
- Astro component conventions
- CSS conventions in master.css
- Git conventions
- Validation system
- Commands reference

### AI-CONFIG-GUIDE/
**Comprehensive guide for creating website configurations using YAML.**

This is the most important directory for understanding how to create websites with ASTROFORGE. Contains:
- Component catalog with all available sections
- Configuration syntax and rules
- Schema.org reference
- Sample configurations
- Pre-flight checklist
- Validation workflow
- Sales funnel system guide

See [AI-CONFIG-GUIDE/README.md](./AI-CONFIG-GUIDE/README.md) for the full guide structure.

### GOTCHAS.md
Known issues, edge cases, and workarounds. Contains:
- Common pitfalls and how to avoid them
- Unexpected behaviors and explanations
- System quirks and limitations
- Lessons learned during development

**IMPORTANT**: Update this file when you discover new gotchas!

### DEVELOPER-GUIDE.md
Comprehensive developer onboarding and workflow documentation. Contains:
- Project setup instructions
- Development environment configuration
- Common workflows and commands
- Code organization principles
- Testing and debugging procedures

### DEVELOPMENT-PRACTICES.md
Codified solutions to recurring problems. Contains:
- Best practices for common tasks
- Patterns that work well
- Anti-patterns to avoid
- Team conventions

### DEVELOPMENT-PROTOCOLS.md
Step-by-step workflows for various development tasks. Contains:
- Protocol for adding new section types
- Protocol for modifying existing components
- Protocol for adding new Schema.org types
- Testing and validation protocols

### PATTERNS.md
Code patterns and best practices discovered during development. Contains:
- Proven architectural patterns
- Data flow patterns
- Error handling patterns
- Performance optimization patterns

### TESTING-GUIDE.md
Testing strategies and procedures. Contains:
- Unit testing approach
- Integration testing
- Validation testing
- Output verification
- Manual testing checklists

### JSONLD-LIBRARY.md
Complete documentation of the JSON-LD Schema.org library. Contains:
- Library structure and organization
- API reference for JsonLdBuilder
- @id linking system
- Supported schema types (150+)
- Usage examples
- Extension guide

### IMAGE-ASSETS.md
Guide for managing images, logos, and favicons. Contains:
- OG image requirements
- Logo specifications
- Favicon system
- Image optimization
- Asset organization

### MAINTAINING-AI-CONFIG-GUIDE.md
**CRITICAL**: Protocol for keeping the AI Config Guide synchronized with code changes. Contains:
- When to update the guide
- Which files to update
- Update checklist
- Verification steps

**Always consult this when modifying the framework!**

### VISUALIZER.md
Documentation for the configuration visualizer tool. Contains:
- Visualizer features
- Usage instructions
- Customization options

### CHECKPOINT-PROTOCOL.md
Protocol for creating project checkpoints and milestones. Contains:
- When to create checkpoints
- Checkpoint document structure
- Verification criteria
- Checkpoint archival

## Directory Structure

```
GUIDES/
├── README.md                           # Main developer guide (architecture, conventions)
├── AI-CONFIG-GUIDE/                    # Website configuration guide (comprehensive)
│   ├── README.md                       # Guide overview
│   ├── COMPONENT-CATALOG.md            # All available components
│   ├── SYNTAX-RULES.md                 # YAML syntax reference
│   ├── SCHEMA-REFERENCE.md             # Schema.org types
│   ├── UNIVERSAL-COLLECTIONS.md        # Collection system
│   ├── SALES-FUNNEL-GUIDE.md           # Sales funnel configuration
│   ├── PRE-FLIGHT-CHECKLIST.md         # Before generation checklist
│   ├── PRECOMPILER-WORKFLOW.md         # How generation works
│   ├── sample-configs/                 # Example configurations
│   └── functions/                      # Validation functions
├── GOTCHAS.md                          # Known issues and workarounds
├── DEVELOPER-GUIDE.md                  # Onboarding and workflows
├── DEVELOPMENT-PRACTICES.md            # Best practices and conventions
├── DEVELOPMENT-PROTOCOLS.md            # Step-by-step workflows
├── PATTERNS.md                         # Code patterns
├── TESTING-GUIDE.md                    # Testing strategies
├── JSONLD-LIBRARY.md                   # JSON-LD library documentation
├── IMAGE-ASSETS.md                     # Image and favicon guide
├── MAINTAINING-AI-CONFIG-GUIDE.md      # Guide maintenance protocol (CRITICAL)
├── VISUALIZER.md                       # Configuration visualizer
└── CHECKPOINT-PROTOCOL.md              # Checkpoint creation protocol
```

## When to Use Each Guide

| Task | Read This Guide |
|------|-----------------|
| **Adding a new section type** | README.md > "Adding a New Section Type" |
| **Creating a website config** | AI-CONFIG-GUIDE/README.md |
| **Understanding collections** | AI-CONFIG-GUIDE/UNIVERSAL-COLLECTIONS.md |
| **Debugging validation errors** | GOTCHAS.md, TESTING-GUIDE.md |
| **Setting up dev environment** | DEVELOPER-GUIDE.md |
| **Adding Schema.org support** | JSONLD-LIBRARY.md |
| **Managing images/logos** | IMAGE-ASSETS.md |
| **Modifying framework code** | MAINTAINING-AI-CONFIG-GUIDE.md (FIRST!) |
| **Creating checkpoints** | CHECKPOINT-PROTOCOL.md |

## Contributing to Guides

When you discover something noteworthy:
1. **GOTCHAS.md** - Document unexpected behavior, edge cases, workarounds
2. **PATTERNS.md** - Add proven patterns that work well
3. **DEVELOPMENT-PRACTICES.md** - Codify recurring solutions
4. **AI-CONFIG-GUIDE/** - Update when framework features change

## Critical Update Protocol

**ALWAYS check MAINTAINING-AI-CONFIG-GUIDE.md before modifying:**
- Pydantic models in `src_py/config_models/`
- Astro components in `templates_astro/`
- Generator logic in `src_py/generator/`
- Validation rules

The AI Config Guide must stay synchronized with code changes!

## Related Documentation

- [Architecture Decision Records](../ARCHITECTURE/) - Why decisions were made
- [Project Elaboration](../MANAGEMENT/PROJECT-ELABORATION.md) - What to build next
- [Developer Knowledge Base](../KNOWLEDGE/DEVELOPER-GUIDE.md) - Onboarding guide
