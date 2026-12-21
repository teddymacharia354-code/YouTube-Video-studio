"""Single temporary CPU render, using the ToonForge launcher, account guard and S3 ledger."""

import hashlib
import shutil
import os
import zipfile
import wave
import json
import sys
import tarfile
import tempfile
import time
import uuid
from datetime import UTC, datetime
from pathlib import Path

from boto3.s3.transfer import TransferConfig
from botocore.exceptions import ClientError
from toonforge.cloud import launcher
from toonforge.cloud.config import Settings
from toonforge.cloud.store import Store

TIMEOUT = 360
TRANSFER = TransferConfig(use_threads=False, max_concurrency=1)


def digest(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def package(root, project, archive, speech=False):
    """AL2023 x86_64, CPython 3.11. Only ship rendering modules and the compiled drawing."""
    if sys.version_info[:2] != (3, 11):
        raise RuntimeError("Remote rendering needs the AL2023 3.11 environment")
    site = Path(sys.prefix) / "lib64/python3.11/site-packages"
    with tarfile.open(archive, "w:gz", compresslevel=1) as tar:

        def clean(item):
            if "__pycache__" in item.name or item.name.startswith(
                "python/lib64/python3.11/site-packages"
            ):
                return None
            return item

        for item in (
            "bin/python3.11",
            "lib64/python3.11",
            "lib64/libpython3.11.so.1.0",
        ):
            tar.add(Path("/usr") / item, "python/" + item, filter=clean)
        if speech:
            venv = Path(os.environ["STUDIO_SPEECH_PYTHON"]).absolute().parents[1]
            if not (venv / "pyvenv.cfg").exists():
                raise ValueError("Use a dedicated speech virtual environment")
            lib = venv / "lib/python3.11/site-packages"
            for module in lib.iterdir():
                if module.name.split("-")[0] in {
                    "pip",
                    "piper",
                    "piper_tts",
                    "__pycache__",
                }:
                    continue
                tar.add(module, "site/" + module.name, filter=clean)
            models = Path(os.environ["STUDIO_MODELS"])
            for filename in ("voices-v1.0.bin", "kokoro-v1.0.int8.onnx"):
                tar.add(models / filename, filename)
            tar.add(Path(__file__).with_name("speech.py"), "speech.py")
            tar.add(project, "requests.json")
            return
        for module in (
            "pydantic",
            "pydantic_core",
            "typing_extensions.py",
            "typing_inspection",
            "annotated_types",
            "resvg_py",
            "imageio_ffmpeg",
        ):
            tar.add(site / module, "site/" + module, filter=clean)
        for src in (
            "__init__.py",
            "render/__init__.py",
            "render/ffmpeg.py",
            "studio/__init__.py",
            "studio/editor.py",
            "studio/model.py",
            "studio/render.py",
        ):
            tar.add(root / "src/toonforge" / src, "site/toonforge/" + src)
        tar.add("/usr/share/fonts/google-noto-vf", "fonts")
        tar.add(project, "project.toon")


def reserve(config, store, ec2, job, target):
    if not launcher.acquire(store, job):
        raise RuntimeError("ToonForge launcher is busy")
    try:
        account = config.client("freetier").get_account_plan_state()
        day = datetime.now(UTC).date().isoformat()
        cost = (TIMEOUT + 180) * target.ceiling / 3600
        entries = store.read(launcher.LEDGER).get("entries", [])
        if store.read(launcher.PAUSE).get("paused"):
            raise RuntimeError("Workers paused")
        if any("finished" not in row for row in entries) or any(
            i["State"]["Name"] != "terminated" for i in launcher.describe(ec2).values()
        ):
            raise RuntimeError(
                "Another worker is reserved or active. Wait for ToonForge reconciliation."
            )
        spent = sum(e["usd"] for e in entries if e["day"] == day)
        if cost + spent > config.max_daily_usd or cost > 0.02:
            raise RuntimeError("Compute budget exceeded")
        if account["accountPlanType"] == "FREE" and (
            account["accountPlanStatus"] != "ACTIVE"
            or float(account.get("accountPlanRemainingCredits", {}).get("amount", 0))
            < cost
        ):
            raise RuntimeError("Insufficient free-plan credits")
        entries.append(
            dict(
                day=day,
                start=time.time(),
                dispatch=job,
                jobs=[],
                timeout=TIMEOUT,
                rate=target.ceiling,
                usd=cost,
            )
        )
        store.write(launcher.LEDGER, {"entries": entries})
    finally:
        store.edit(
            launcher.LOCK,
            lambda previous: {"expires": 0}
            if previous.get("owner") == job
            else previous,
        )


def prepare_voice(root, spec, cache):
    from .sound import request

    requests = {}
    for shot in spec["shots"]:
        for line in shot.get("dialogue", []):
            if line.get("file"):
                continue
            profile = spec["profiles"][line.get("profile", "default")]
            dest, text, speed, _ = request(line, profile, cache)
            if not dest.exists():
                requests[dest.name] = [text, profile["voice"], speed]
    if not requests:
        return
    with tempfile.TemporaryDirectory(dir=cache) as tmp:
        task = Path(tmp) / "requests.json"
        task.write_text(json.dumps(requests))
        archive = Path(tmp) / "takes.zip"
        remote(root, task, archive, speech=True)
        with zipfile.ZipFile(archive) as z:
            for name in requests:
                temp = Path(tmp) / name
                temp.write_bytes(z.read(name))
                with wave.open(str(temp)) as audio:
                    if audio.getframerate() != 24000 or audio.getnframes() == 0:
                        raise ValueError("Invalid remote speech take")
                temp.replace(cache / name)
        receipt = archive.with_suffix(".receipt.json")
        receipt.replace(cache / (digest(task) + ".receipt.json"))


def remote(root, project, movie, speech=False):
    config = Settings.load(root / ".env")
    s3, ec2 = config.client("s3"), config.client("ec2")
    store = Store(s3, config.bucket)
    target = config.target("install")
    job = uuid.uuid4().hex
    prefix = "outputs/" + job + "/"
    key = prefix + ("takes.zip" if speech else "video.mp4")
    spool = root / ".toonforge" / "staging"
    spool.mkdir(exist_ok=True, parents=True)
    if shutil.disk_usage(spool).free < 2 * 1024**3:
        raise RuntimeError("Worker staging needs 2 GiB free on the project volume")
    with tempfile.TemporaryDirectory(dir=spool) as tmp:
        bundle = Path(tmp) / "studio.tar.gz"
        package(root, project, bundle, speech)
        template = (
            Path(__file__)
            .with_name("render-worker.sh")
            .read_text()
            .replace("BUNDLE_HASH", digest(bundle))
        )
        s3.upload_file(
            str(bundle),
            config.bucket,
            "bundle/toonforge-" + job + ".tar.gz",
            Config=TRANSFER,
        )
        bundle.unlink()
        reserve(config, store, ec2, job, target)
        instance, size, market = launcher.launch(
            ec2, config, template, job, job, spot=False, target=target
        )
        if not instance:

            def release(ledger):
                for entry in ledger["entries"]:
                    if entry["dispatch"] == job:
                        entry.update(finished=time.time(), usd=0)
                return ledger

            store.edit(launcher.LEDGER, release)
            raise RuntimeError("Launch unavailable: " + market)
        try:
            print("Temporary worker", job, instance, size, flush=True)
            deadline = time.monotonic() + TIMEOUT
            while time.monotonic() < deadline:
                try:
                    info = s3.head_object(Bucket=config.bucket, Key=key)
                    break
                except ClientError as error:
                    if error.response["Error"]["Code"] not in {
                        "404",
                        "403",
                        "NoSuchKey",
                    }:
                        raise
                worker = launcher.describe(ec2).get(job)
                if worker and worker["State"]["Name"] in {
                    "shutting-down",
                    "terminated",
                    "stopped",
                }:
                    raise RuntimeError(
                        f"Worker exited early. Inspect logs/{job}/studio.log"
                    )
                time.sleep(4)
            else:
                raise TimeoutError("Worker exceeded the six-minute render budget")
        finally:
            ec2.terminate_instances(InstanceIds=[instance])
            ec2.get_waiter("instance_terminated").wait(
                InstanceIds=[instance], WaiterConfig={"Delay": 4, "MaxAttempts": 50}
            )
            print("Verified termination", instance, flush=True)

            def finish(ledger):
                for entry in ledger["entries"]:
                    if entry["dispatch"] == job:
                        entry.update(
                            instance=instance,
                            finished=time.time(),
                            market=market,
                            usd=round(
                                max(60, time.time() - entry["start"])
                                * target.rate(market)
                                / 3600,
                                6,
                            ),
                        )
                return ledger

            store.edit(launcher.LEDGER, finish)
        output = Path(tmp) / ("takes.zip" if speech else "video.mp4")
        s3.download_file(config.bucket, key, str(output), Config=TRANSFER)
        checksum = digest(output)
        if (
            output.stat().st_size != info["ContentLength"]
            or info["Metadata"]["sha256"] != checksum
        ):
            raise RuntimeError("Remote render verification failed")
        with tempfile.TemporaryDirectory(dir=movie.parent) as folder:
            verified = Path(folder) / movie.name
            shutil.move(output, verified)
            verified.replace(movie)
        receipt = dict(
            instance=instance,
            terminated=True,
            uri=f"s3://{config.bucket}/{key}",
            bytes=movie.stat().st_size,
            sha256=checksum,
        )
        movie.with_suffix(".receipt.json").write_text(json.dumps(receipt, indent=2))
        print(receipt)
