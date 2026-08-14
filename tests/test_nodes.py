import asyncio
import importlib.util
import sys
from pathlib import Path

PACKAGE_ROOT = Path(__file__).parents[1]
COMFYUI_ROOT = PACKAGE_ROOT.parents[1]
sys.path.insert(0, str(COMFYUI_ROOT))

import folder_paths
from comfy_api.latest import InputImpl, io


def load_package():
    spec = importlib.util.spec_from_file_location(
        "cephy_lazy_nodes_test_package",
        PACKAGE_ROOT / "__init__.py",
        submodule_search_locations=[str(PACKAGE_ROOT)],
    )
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module
    spec.loader.exec_module(module)
    return module


def test_schema_has_documented_native_video_contract(monkeypatch, tmp_path):
    (tmp_path / "clip.mp4").touch()
    (tmp_path / "notes.txt").touch()
    monkeypatch.setattr(folder_paths, "get_input_directory", lambda: str(tmp_path))

    package = load_package()
    schema = package.LazyLoadVideo.define_schema()

    assert schema.node_id == "CephyLazyLoadVideo"
    assert schema.description
    assert schema.inputs[0].id == "file"
    assert schema.inputs[0].options == ["clip.mp4"]
    assert schema.inputs[0].upload == io.UploadType.video
    assert schema.inputs[0].tooltip
    assert len(schema.outputs) == 1
    assert schema.outputs[0].tooltip


def test_execute_returns_native_video(monkeypatch, tmp_path):
    video_path = tmp_path / "clip.mp4"
    video_path.touch()
    monkeypatch.setattr(folder_paths, "get_annotated_filepath", lambda file: str(video_path))

    sentinel = object()
    monkeypatch.setattr(InputImpl, "VideoFromFile", lambda path: sentinel if path == str(video_path) else None)

    package = load_package()
    result = package.LazyLoadVideo.execute("clip.mp4")

    assert result.result == (sentinel,)


def test_custom_extension_exposes_node():
    package = load_package()
    extension = asyncio.run(package.comfy_entrypoint())
    node_list = asyncio.run(extension.get_node_list())

    assert node_list == [package.LazyLoadVideo]
