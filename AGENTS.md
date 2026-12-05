# AGENTS.md

## Python

- always use `camelCase` for function names.
- always use `PascalCase` for class and component names.
- always use `lower_snake_case` for variable names.
- prefer `match`/`case` over `if/elif` blocks when there are more than 2 possibilities.
- ensure all functions have type hints for arguments and return types.
- avoid `Any`; strive for exact type hints.
- add docstrings to all functions and classes explaining their purpose, parameters, and return values.

## JavaScript and CSS

- no frameworks, build steps or CDN assets: everything under `sleepydocs/static/` is served as written.
- `camelCase` functions and variables; colours only via the Catppuccin variables at the top of `app.css`.

## Shell Script

- always put variables at the top in `UPPER_SNAKE_CASE`
- be sparing and succinct with comments, only when a line of code is dense or unintuitive
- the shebang should be `#!/bin/zsh`

## Documentation

- `README.md` :: succinct project overview, and steps to deploy/teardown the project
- `docs/*.md` :: succinct, single-purpose documentation for a human developer with no AI help; prefer many small files over few large ones. Update the matching doc in the same change as the code.

## Tooling

- `tools/*` :: scripts for humans to run, each with a readme comment block in the form:

  ```
  <tool_title>

  <description>

  Usage:
      <cli_tool_usage>
  ```
