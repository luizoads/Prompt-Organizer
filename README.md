# Prompt Organizer

A lightweight, **fully offline** command-line tool that turns a request written informally into an organized, structured Markdown prompt, ready to be copied and sent to any AI.

> **Version 0.1 uses no artificial intelligence and no APIs.** Templates are selected with rules and keywords. The tool does not answer your request: it only reorganizes it.

## The problem

Many people know what they want to ask an AI but not how to structure the request. Prompt Organizer takes the text exactly as you wrote it, preserves it in full, and places it in a template with an objective, context, guidelines and an expected output format.

## Features (v0.1)

- Reads a `.txt` file (UTF-8) containing the request.
- Classifies the probable task type by keywords: `study`, `creation`, `analysis`, `summary`, `review` or `general`.
- Generates a Markdown prompt with fixed sections per template.
- Preserves the original text, with no content changes.
- Lets you pick the type manually (`--type`) and the output path (`-o`).
- Asks for confirmation before overwriting an existing file.
- Recognizes keywords in English and Portuguese.
- Uses only the Python standard library.

## Requirements

- Python 3.10 or higher.
- No external dependencies.

```bash
git clone https://github.com/luizoads/Prompt-Organizer
cd prompt-organizer
```

## Usage

```bash
python main.py request.txt
```

This creates `request.md` next to the original file.

### CLI examples

```bash
# Automatic output name (request.txt -> request.md)
python main.py request.txt

# Custom output path (must end in .md)
python main.py request.txt -o my_prompt.md

# Choose the template manually (overrides the classifier)
python main.py request.txt --type summary

# Overwrite without asking (useful in scripts)
python main.py request.txt -y
```

Available types: `study`, `creation`, `analysis`, `summary`, `review`, `general`.

### Exit codes

| Code | Meaning |
|-----:|---------|
| 0 | Success |
| 1 | Input file error (missing, invalid extension, empty, not UTF-8) |
| 2 | Invalid command-line usage |
| 3 | Output file error (extension, missing folder, write failure) |
| 4 | Cancelled at the overwrite confirmation |

## Input and output example

Input (`examples/request.txt`):

```text
I want to learn the concept of recursion in Python.
I'm a beginner and I already know the basics of functions and loops.
Explain it with simple examples, without too much technical jargon.
```

Command:

```bash
python main.py examples/request.txt
```

Output (`examples/request.md`):

````markdown
# Prompt: Study and learning

## Objective

Help me understand the subject described in the request below, with didactic explanations focused on comprehension.

## Context and original request

User's request, preserved unchanged:

```text
I want to learn the concept of recursion in Python.
I'm a beginner and I already know the basics of functions and loops.
Explain it with simple examples, without too much technical jargon.
```

## Guidelines

- Explain the concepts clearly.
- Prioritize understanding, not just the final answer.
- Use examples when they are helpful.
- Respect the knowledge level indicated by the user.

## Expected output format

- A well-organized explanation, from the simplest ideas to the most detailed.
- Examples where they help understanding.
- If the request involves exercises, show the reasoning step by step.
````

## How classification works

The classifier (`src/prompt_organizer/classifier.py`) is simple and predictable:

1. The text and the keywords are normalized: lowercase, no accents.
2. Each keyword is searched as a **whole word or phrase** (`lesson` does not match `lessonx`).
3. Each keyword found adds its weight to its category, once: **1** for generic words (`create`, `evaluate`), **2** for specific ones (`summarize`, `concept`) and **3** for phrases (`teach me`, `key points`).
4. The category with the highest score wins.
5. On a **tie** or with **no evidence**, the `general` template is used.

This way a generic word does not outweigh more specific signals: in "Create a summary of the chapter", `create` is worth 1 and `summary` is worth 2, so the type is `summary`.

To tune the behavior, edit only the keyword tables in `classifier.py` (English and Portuguese are kept separate). The classifier knows nothing about templates or Markdown, so it can be replaced by another system in the future.

## Known limitations

- Classification is keyword-based, not semantic. Ambiguous sentences, or ones with no recognized words, fall back to the `general` template.
- Only the word forms listed in the keyword tables are recognized (for example `summarize` and `summary`, but not `summarizing`).
- Requests mixing several tasks with equal weight result in `general`; use `--type` to decide.
- Only UTF-8 `.txt` files are accepted; line endings are normalized to `\n`.
- Generated prompts (template text) are in English.

## Tests

```bash
python -m unittest discover -s tests -v
```

The tests need no internet connection or external services.

## Project structure

```text
prompt-organizer/
├── main.py                      # entry point (python main.py ...)
├── src/prompt_organizer/
│   ├── main.py                  # CLI and workflow coordination
│   ├── parser.py                # input file reading and validation
│   ├── classifier.py            # keyword-based classification
│   ├── templates.py             # per-category templates
│   └── formatter.py             # final Markdown assembly
├── tests/
├── examples/
│   ├── request.txt
│   └── request_pt.txt
├── README.md
├── LICENSE
└── .gitignore
```

## Roadmap

None of the items below is implemented in v0.1.

- **v0.1.1**: interactive mode and usability improvements.
- **v0.2**: new templates and custom keyword configuration.
- **v0.5**: simple graphical interface.
- **v1.0**: optional integration with an AI API for semantic interpretation and prompt enhancement.
- **v2.0**: support for multiple providers, additional document types and more advanced features.

## License

MIT. See the [LICENSE](LICENSE) file.
