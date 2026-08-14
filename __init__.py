import os

import folder_paths
from comfy_api.latest import ComfyExtension, InputImpl, io
from typing_extensions import override


class LazyLoadVideo(io.ComfyNode):
    @classmethod
    def define_schema(cls):
        input_dir = folder_paths.get_input_directory()
        files = [file for file in os.listdir(input_dir) if os.path.isfile(os.path.join(input_dir, file))]
        files = folder_paths.filter_files_content_types(files, ["video"])
        return io.Schema(
            node_id="CephyLazyLoadVideo",
            search_aliases=["drag drop video", "drop video", "import video", "open video"],
            display_name="Lazy Load Video",
            category="Cephy Lazy Nodes/video",
            description="Loads a native ComfyUI video from the input directory. Drop a local video anywhere on this node to upload and select it, or use the normal file controls.",
            inputs=[
                io.Combo.Input(
                    "file",
                    options=sorted(files),
                    upload=io.UploadType.video,
                    tooltip="Video in ComfyUI's input directory. Dropping a local video on the node uploads it there and selects the uploaded file.",
                ),
            ],
            outputs=[
                io.Video.Output(tooltip="Native ComfyUI video preserving the source stream, frame rate, and audio for downstream video nodes."),
            ],
        )

    @classmethod
    def execute(cls, file) -> io.NodeOutput:
        video_path = folder_paths.get_annotated_filepath(file)
        return io.NodeOutput(InputImpl.VideoFromFile(video_path))

    @classmethod
    def fingerprint_inputs(cls, file):
        video_path = folder_paths.get_annotated_filepath(file)
        return os.path.getmtime(video_path)

    @classmethod
    def validate_inputs(cls, file):
        if not folder_paths.exists_annotated_filepath(file):
            return f"Invalid video file: {file}"
        return True


class CephyLazyNodesExtension(ComfyExtension):
    @override
    async def get_node_list(self) -> list[type[io.ComfyNode]]:
        return [LazyLoadVideo]


async def comfy_entrypoint() -> CephyLazyNodesExtension:
    return CephyLazyNodesExtension()

WEB_DIRECTORY = "./web"

__all__ = ["LazyLoadVideo", "WEB_DIRECTORY", "comfy_entrypoint"]
