#!/bin/bash
set -eu
export AWS_DEFAULT_REGION=$region
trap 'systemctl poweroff --no-block' EXIT
shutdown -h +6
mkdir -p /tmp/studio
cd /tmp/studio
exec > worker.log 2>&1
trap 'aws s3 cp worker.log s3://$bucket/logs/$job_id/studio.log --only-show-errors || true; systemctl poweroff --no-block' EXIT
aws s3 cp s3://$bucket/bundle/toonforge-$job_id.tar.gz pack.tar.gz --only-show-errors
echo "BUNDLE_HASH  pack.tar.gz" | sha256sum -c -
tar -xzf pack.tar.gz
mkdir -p python/lib /usr/local/share/fonts
if test -d fonts; then cp -r fonts /usr/local/share/fonts/studio; fi
ln -s ../lib64/python3.11 python/lib/python3.11
(
export LD_LIBRARY_PATH="$$PWD/python/lib64" PYTHONHOME="$$PWD/python" PYTHONPATH="$$PWD/site:$$PWD/python/lib64/python3.11:$$PWD/python/lib64/python3.11/lib-dynload"
export OMP_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1
python/bin/python3.11 - <<'PY'
from pathlib import Path
import sys, json, subprocess, zipfile
if Path("requests.json").exists():
    with zipfile.ZipFile("takes.zip","w") as z:
        for name,(text,voice,speed) in json.loads(Path("requests.json").read_text()).items():
            subprocess.run([sys.executable,"speech.py",".",name,"--voice",voice,"--speed",str(speed),"--",text],check=True,timeout=120)
            z.write(name)
    sys.exit(0)
from toonforge.studio.model import Project
from toonforge.studio.render import export_video
export_video(Project.model_validate_json(Path("project.toon").read_bytes()),Path("video.mp4"))
PY
)
file=video.mp4
mime=video/mp4
if test -f requests.json; then file=takes.zip; mime=application/zip; fi
sha=$$(sha256sum "$$file" | cut -d ' ' -f1)
aws s3 cp "$$file" s3://$bucket/outputs/$job_id/$$file --metadata sha256=$$sha --content-type "$$mime" --only-show-errors
