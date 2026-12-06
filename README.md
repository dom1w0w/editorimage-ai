# Layered

**Layers, masks, words.** An AI image editor an agent can drive over MCP.

Fall down seven. Stand up eight. — a 7EightMade tool.

Layered is a non-destructive, layered image editor with an MCP server (82 tools), a `layered` CLI and a local web editor. Layers, groups, masks and clipping masks, blend modes, adjustment layers, text, shapes and pixel art run locally on NumPy and Pillow. Background removal runs locally with the optional `ai` extra (rembg/onnxruntime). Generative fill, image-to-image and similar tools need a local ComfyUI, or an outside service with your own API key; without one they stay off.

> Status: 7EightMade rebrand and agent pipeline integration in progress.

## Install from a clone

```bash
git clone https://github.com/dom1w0w/editorimage-ai.git layered
cd layered
python3 -m venv .venv && . .venv/bin/activate
pip install -e .            # add ".[ai]" for local background removal
layered doctor              # what is installed and what is missing
layered --help
```

Layered is not published to PyPI under this name; install it from this repository.

Web editor: build it once with `cd frontend && npm ci && npm run build`, then `layered ui` (http://127.0.0.1:8770).

### MCP

The server is `layered-mcp` (stdio) and advertises itself as `layered`:

```json
{"mcpServers": {"layered": {"command": "layered-mcp", "args": [], "env": {}}}}
```

The same config is in [.mcp.json](.mcp.json). Typical flow: `project_create` -> `add_image` / `add_text` / `add_shape` -> `set_mask` / `add_effect` / `add_adjustment` -> `preview` -> `export_image`.

The Python package inside is still imported as `pedit` (module path) so existing code keeps working; settings live in `~/.pedit` (or `PEDIT_HOME`).

## Demo

A real MCP session on this fork (initialize, tools/list, then create a document, add an image layer, put a feathered ellipse mask on it, add text, export) and the CLI surface, with captured logs, are in [demo/](demo/).

## Credits and license

7EightMade rebrand of metiutek/editorimage-ai (MIT). Not affiliated with the original author.

- Original project: [metiutek/editorimage-ai](https://github.com/metiutek/editorimage-ai) by metiu1, MIT License. Full original docs: [upstream README](https://github.com/metiutek/editorimage-ai#readme).
- The [LICENSE](LICENSE) file and its copyright notice (Copyright (c) 2026 metiu1) are kept unchanged.
- Third-party services (OpenAI, Gemini, Stability AI, ComfyUI and others) are optional, use your own keys or installs, and belong to their owners.
