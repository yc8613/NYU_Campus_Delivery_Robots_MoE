"""Command-line entry point."""

import argparse
import json
import os
import sys
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen

from .runtime import CASES, ProviderError, TransientError, dry_run, run, validate_run


def openai_adapter(api_key, model):
    def call(prompt):
        request = Request(
            "https://api.openai.com/v1/responses",
            data=json.dumps({"model": model, "input": prompt, "store": False}).encode(),
            headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"},
        )
        try:
            with urlopen(request, timeout=90) as response:
                payload = json.load(response)
        except HTTPError as exc:
            error_type = TransientError if exc.code in (408, 429, 500, 502, 503, 504) else ProviderError
            raise error_type(f"OpenAI returned HTTP {exc.code}") from exc
        except (URLError, TimeoutError) as exc:
            raise TransientError("OpenAI request timed out or could not connect") from exc
        content = [
            part["text"]
            for item in payload.get("output", []) if item.get("type") == "message"
            for part in item.get("content", []) if part.get("type") == "output_text"
        ]
        raw = "".join(content)
        return raw or json.dumps(payload), payload.get("model")

    return call


def main():
    parser = argparse.ArgumentParser(description="NYU campus meal-delivery decision support")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--output-root", type=Path, default=Path("runs"))
    commands = parser.add_subparsers(dest="command")
    execute = commands.add_parser("run")
    execute.add_argument("--case", choices=CASES, required=True)
    execute.add_argument("--mode", choices=("live", "replay"), required=True)
    execute.add_argument("--run-dir", type=Path)
    execute.add_argument("--output-root", type=Path, default=Path("runs"))
    execute.add_argument("--evidence", type=Path)
    execute.add_argument("--packet-id")
    execute.add_argument("--cutoff")
    validate = commands.add_parser("validate")
    validate.add_argument("--run-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.dry_run and args.command is not None:
        parser.error("--dry-run cannot be combined with another command")
    if args.dry_run:
        print(f"Verified 21 prompts: {dry_run(args.output_root)}")
    elif args.command == "validate":
        manifest = validate_run(args.run_dir)
        print(f"Run artifacts verified ({manifest['mode']}), synthesis: {manifest['synthesis_status']}")
    elif args.command == "run" and args.mode == "replay":
        if args.run_dir is None:
            parser.error("--run-dir is required for replay")
        manifest = validate_run(args.run_dir, replay=True)
        if manifest["case"] != args.case:
            parser.error("Saved run case does not match --case")
        print(f"Saved live replay: {args.run_dir}\n{(args.run_dir / 'synthesis.json').read_text()}")
    elif args.command == "run":
        api_key, model = os.getenv("OPENAI_API_KEY"), os.getenv("OPENAI_MODEL")
        if not api_key or not model:
            parser.error("Live mode requires OPENAI_API_KEY and OPENAI_MODEL")
        if not (args.evidence and args.packet_id and args.cutoff):
            parser.error("Live mode requires --evidence, --packet-id and --cutoff")
        directory = run(
            args.case, args.output_root, openai_adapter(api_key, model), mode="live", model=model,
            packet_id=args.packet_id, cutoff=args.cutoff, evidence=args.evidence.read_bytes(),
        )
        print(f"Saved live-mode attempt: {directory}")
        manifest = validate_run(directory)
        if manifest["synthesis_status"] != "candidate_requires_review":
            return 1
    else:
        parser.error("Choose --dry-run, run, or validate")
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except (ValueError, OSError) as exc:
        sys.exit(str(exc))
