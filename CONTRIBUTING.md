# Contributing to PKM System

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## How to Contribute

### Reporting Issues
- Check existing issues first
- Provide detailed reproduction steps
- Include your platform (OS, Python version)
- Share error messages and logs

### Suggesting Features
- Describe the use case
- Explain how it fits the PKM philosophy
- Consider cross-platform implications
- Discuss in issues before implementing

### Submitting Code

#### 1. Fork and Clone
```bash
git clone https://github.com/yourusername/PKM.git
cd PKM
git checkout -b feature/your-feature-name
```

#### 2. Set Up Development Environment
```bash
# Create virtual environment
python3 -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows

# Install dependencies
pip install -r requirements.txt
```

#### 3. Make Your Changes
- Follow existing code style
- Use meaningful variable names
- Add comments for complex logic
- Keep functions focused and small

#### 4. Test Your Changes
```bash
# Test core functionality
python3 scripts/sync_readwise.py --help

# Test CLI
./scripts/pkm help

# Verify no syntax errors
python3 -m py_compile scripts/*.py
```

#### 5. Update Documentation
- Update README.md if adding features
- Add to docs/ if creating new workflows
- Update PROGRESS.md for major milestones
- Document platform-specific requirements

#### 6. Commit and Push
```bash
git add .
git commit -m "feat: Add support for X"
git push origin feature/your-feature-name
```

#### 7. Create Pull Request
- Describe what you changed and why
- Reference related issues
- Include screenshots if applicable
- Explain platform compatibility

## Code Style

### Python
- Follow PEP 8
- Use type hints where helpful
- Use `pathlib.Path` for file operations
- Handle errors gracefully

```python
from pathlib import Path
from typing import Optional

def sync_content(api_token: str) -> Optional[dict]:
    """Sync content from API.

    Args:
        api_token: API authentication token

    Returns:
        Dictionary with sync results, or None on failure
    """
    try:
        # Implementation
        return {"synced": 10, "errors": 0}
    except Exception as e:
        print(f"Sync failed: {e}")
        return None
```

### Shell Scripts
- Use `#!/bin/bash` shebang
- Set `set -e` for safety
- Quote variables: `"$VAR"`
- Document configuration variables

```bash
#!/bin/bash
set -e

# CONFIGURATION: Update this path
PKM_ROOT="$( cd "$( dirname "${BASH_SOURCE[0]}" )/.." && pwd )"

echo "Running sync from: $PKM_ROOT"
```

### AppleScript
- Add configuration comments
- Use clear variable names
- Handle errors with try/catch

```applescript
-- CONFIGURATION: Update this path
set pkmDirectory to (system attribute "HOME") & "/Code/PKM"

try
    -- Implementation
on error errMsg
    display dialog "Error: " & errMsg
end try
```

## Platform Compatibility

### Cross-Platform Code
When possible, write code that works on Windows, macOS, and Linux:

```python
# Good: Cross-platform
from pathlib import Path
home = Path.home()

# Bad: Platform-specific
import os
home = os.path.expanduser("~")  # Works but Path is better
```

### Platform-Specific Features
If a feature is platform-specific:
1. Document it clearly in README.md
2. Add to docs/PLATFORM_SUPPORT.md
3. Provide alternatives for other platforms
4. Use try/except for graceful degradation

```python
def send_notification(title: str, message: str):
    """Send notification (macOS-specific)."""
    try:
        subprocess.run(["osascript", "-e", f'display notification "{message}"'])
    except FileNotFoundError:
        # osascript not available (Windows/Linux)
        print(f"{title}: {message}")
```

## Adding New Integrations

### Sync Script Template

```python
#!/usr/bin/env python3
"""
Sync [SOURCE] to PKM system.

Fetches [content type] from [API], converts to markdown,
and saves to [directory]/.

Usage:
    python scripts/sync_[source].py [--full]
"""

import json
import hashlib
from datetime import datetime
from pathlib import Path
import requests

# Paths
PKM_ROOT = Path(__file__).parent.parent
OUTPUT_DIR = PKM_ROOT / "directory"
METADATA_DIR = PKM_ROOT / ".metadata"
TOKEN_FILE = METADATA_DIR / "source-token.txt"
STATE_FILE = METADATA_DIR / "source-sync-state.json"

# Ensure directories exist
OUTPUT_DIR.mkdir(exist_ok=True)

def load_token():
    """Load API token."""
    if not TOKEN_FILE.exists():
        raise FileNotFoundError(f"Token not found at {TOKEN_FILE}")
    return TOKEN_FILE.read_text().strip()

def fetch_content(api_token: str):
    """Fetch content from API."""
    # Implementation
    pass

def save_to_file(content: dict):
    """Save content as markdown with frontmatter."""
    # Generate collision-proof filename
    source_url = content['url']
    file_hash = hashlib.sha256(source_url.encode()).hexdigest()[:8]
    slug = sanitize_filename(content['title'])[:50]
    filename = f"{slug}-{file_hash}.md"

    # Write file
    filepath = OUTPUT_DIR / filename
    with open(filepath, 'w') as f:
        f.write(f"---\n")
        f.write(f"title: {content['title']}\n")
        # ... more frontmatter
        f.write(f"---\n\n")
        f.write(content['body'])

    return filepath

if __name__ == "__main__":
    # Main sync logic
    pass
```

## Testing

### Manual Testing
1. Test with clean environment
2. Test with existing data (don't break deduplication)
3. Test error cases (missing API key, network failure)
4. Test on different platforms if possible

### Automated Testing (Future)
```python
# scripts/test_sync.py
def test_filename_generation():
    """Test collision-proof filename generation."""
    assert generate_filename("Test", "http://example.com") == "test-a1b2c3d4.md"
```

## Documentation Standards

### README Updates
- Add to relevant section
- Include example commands
- Document any new dependencies
- Update Quick Start if needed

### New Documentation Files
Use this template:

```markdown
# Feature Name

Brief description of what this does.

## Quick Start

\```bash
# Minimal example
command here
\```

## Detailed Setup

Step-by-step instructions.

## Troubleshooting

Common issues and solutions.

## See Also

- Related documentation
```

## Review Process

1. **Automated Checks** (future)
   - Python syntax validation
   - Markdown linting
   - Link checking

2. **Manual Review**
   - Code quality
   - Documentation completeness
   - Platform compatibility
   - Security implications

3. **Testing**
   - Maintainer tests on macOS
   - Community tests on Windows/Linux
   - Edge case verification

## Community Guidelines

- Be respectful and constructive
- Help others learn and improve
- Share your use cases and adaptations
- Document what you discover
- Credit others' contributions

## Questions?

- Open an issue for questions
- Discuss major changes before implementing
- Share your setup and workflows
- Help improve documentation

## License

By contributing, you agree that your contributions will be licensed under the MIT License.
