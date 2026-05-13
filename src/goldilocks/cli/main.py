from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any

import yaml

from goldilocks import GoldilocksRequest, generate, recommend


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="goldilocks")
    subparsers = parser.add_subparsers(dest="command", required=True)

    recommend_parser = subparsers.add_parser("recommend", help="Recommend DFT input parameters from a YAML request")
    recommend_parser.add_argument("config", type=Path, help="YAML Goldilocks request file")
    recommend_parser.add_argument("--json", action="store_true", help="Emit JSON instead of human-readable text")

    generate_parser = subparsers.add_parser("generate", help="Generate a DFT input bundle from a YAML request")
    generate_parser.add_argument("config", type=Path, help="YAML Goldilocks request file")
    generate_parser.add_argument("--out", type=Path, required=True, help="Output directory for generated bundle")
    generate_parser.add_argument("--json", action="store_true", help="Emit JSON response")

    serve_parser = subparsers.add_parser("serve", help="Run the Goldilocks HTTP API")
    serve_parser.add_argument("--host", default="127.0.0.1")
    serve_parser.add_argument("--port", default=8000, type=int)

    args = parser.parse_args(argv)

    if args.command == "recommend":
        request = _load_request(args.config)
        response = recommend(request)
        if args.json:
            print(response.model_dump_json(indent=2))
        else:
            print(response.explanation)
            if response.warnings:
                print("\nWarnings:")
                for warning in response.warnings:
                    print(f"- {warning}")
        return 0

    if args.command == "generate":
        request = _load_request(args.config)
        response = generate(request, args.out)
        if args.json:
            print(response.model_dump_json(indent=2))
        else:
            print(f"Generated Goldilocks bundle in {response.output_dir}")
            for file in response.files:
                print(f"- {file.path} ({file.role})")
        return 0

    if args.command == "serve":
        import uvicorn

        uvicorn.run("goldilocks.api.app:app", host=args.host, port=args.port)
        return 0

    parser.error(f"Unknown command: {args.command}")
    return 2


def _load_request(path: Path) -> GoldilocksRequest:
    data = yaml.safe_load(path.read_text())
    if not isinstance(data, dict):
        raise ValueError(f"{path} must contain a YAML mapping")
    return GoldilocksRequest.model_validate(_normalise_legacy_keys(data))


def _normalise_legacy_keys(data: dict[str, Any]) -> dict[str, Any]:
    """Small convenience layer for early hand-written YAML files."""

    if "structure_path" in data and "structure" not in data:
        data = {**data, "structure": {"path": data["structure_path"]}}
    return data


if __name__ == "__main__":
    raise SystemExit(main())
