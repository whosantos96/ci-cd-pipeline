"""Build, smoke-test and package the same container for either CI runner."""

import argparse
from contextlib import suppress
import hashlib
import json
from pathlib import Path
import subprocess
import time
from urllib.request import urlopen


def docker(*args: str, capture: bool = False) -> str:
    result = subprocess.run(["docker", *args], check=True, text=True, capture_output=capture)
    return result.stdout.strip() if capture else ""


def smoke(image: str) -> None:
    container = docker("run", "--detach", "--publish", "127.0.0.1::8080", image, capture=True)
    try:
        binding = docker("port", container, "8080/tcp", capture=True)
        base = f"http://{binding}"
        for attempt in range(30):
            try:
                with urlopen(base + "/health", timeout=2) as response:
                    if json.load(response) == {"status": "ok"}:
                        break
            except OSError:
                if attempt == 29:
                    raise
            time.sleep(1)
        else:
            raise RuntimeError("Health endpoint did not become ready")
        with urlopen(base + "/quote?zone=local&grams=1001", timeout=2) as response:
            if json.load(response)["price_cents"] != 750:
                raise RuntimeError("Unexpected shipping quote")
    finally:
        with suppress(subprocess.CalledProcessError):
            docker("rm", "--force", container)


def package(image: str, output: Path) -> None:
    output.mkdir(parents=True, exist_ok=True)
    image_tar = output / "shipping-demo.tar"
    docker("save", "--output", str(image_tar), image)
    with image_tar.open("rb") as archive:
        digest = hashlib.file_digest(archive, "sha256").hexdigest()
    (output / "shipping-demo.sha256").write_text(f"{digest}  {image_tar.name}\n", encoding="ascii")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("build", "smoke", "package"))
    parser.add_argument("--image", default="shipping-demo:local")
    parser.add_argument("--output", type=Path, default=Path("out"))
    args = parser.parse_args()
    if args.stage == "build":
        docker("build", "--tag", args.image, ".")
    elif args.stage == "smoke":
        smoke(args.image)
    else:
        package(args.image, args.output)


if __name__ == "__main__":
    main()
