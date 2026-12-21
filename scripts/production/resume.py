"""Pre-render individual shots on RAM-limited machines using the native cache."""

from pathlib import Path
import tempfile
import gc
import json

from toonforge.studio.model import Project
from toonforge.studio.render import export_video


def prime_shots(source, output, *, width=None, height=None, indices=None):
    """Use one validated scene at a time, at project fps, without a second audio mix.

    Caller has already validated and saved the complete project. The cache key
    includes resolution and rendering settings. The final assembly always uses
    the complete project, preserving audio, frame offsets and scene order.
    """
    source, output = Path(source), Path(output)
    data = json.loads(source.read_bytes())
    scenes = data.pop("scenes")
    data["audio"] = []
    if indices is None:
        indices = range(len(scenes))
    # Temporary output must share its parent with the real master for cache reuse.
    with tempfile.NamedTemporaryFile(suffix=".mp4", dir=output.parent) as scratch:
        for i in indices:
            part = Project.model_validate(dict(data, scenes=[scenes[i]]))
            print("Caching", part.scenes[0].id, flush=True)
            export_video(
                part, Path(scratch.name), width=width, height=height, resume=True
            )
            del part
            gc.collect()
