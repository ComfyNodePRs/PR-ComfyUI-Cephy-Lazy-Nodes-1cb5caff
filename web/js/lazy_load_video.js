import { app } from "/scripts/app.js";
import { api } from "/scripts/api.js";

const NODE_ID = "CephyLazyLoadVideo";
const VIDEO_EXTENSIONS = new Set([
    "3g2", "3gp", "avi", "flv", "m2ts", "m4v", "mkv", "mov", "mp4",
    "mpeg", "mpg", "mts", "ogv", "ts", "webm", "wmv",
]);

function isVideoFile(file) {
    if (!file) return false;
    if (file.type?.startsWith("video/")) return true;
    const extension = file.name?.split(".").pop()?.toLowerCase();
    return VIDEO_EXTENSIONS.has(extension);
}

function getDroppedVideo(event) {
    return Array.from(event?.dataTransfer?.files ?? []).find(isVideoFile);
}

function selectUploadedFile(node, filename) {
    const widget = node.widgets?.find((item) => item.name === "file");
    if (!widget) throw new Error("The file widget is unavailable.");

    const values = widget.options?.values;
    if (Array.isArray(values) && !values.includes(filename)) values.push(filename);
    widget.value = filename;
    widget.callback?.(filename);
    node.setDirtyCanvas?.(true, true);
}

async function uploadVideo(node, file) {
    const body = new FormData();
    body.append("image", file, file.name);
    body.append("type", "input");

    const response = await api.fetchApi("/upload/image", {
        method: "POST",
        body,
    });
    if (!response.ok) {
        throw new Error(`Upload failed (${response.status} ${response.statusText})`);
    }

    const uploaded = await response.json();
    const filename = uploaded.subfolder
        ? `${uploaded.subfolder}/${uploaded.name}`
        : uploaded.name;
    selectUploadedFile(node, filename);
}

app.registerExtension({
    name: "CephyLazyNodes.LazyLoadVideo",

    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData?.name !== NODE_ID) return;

        const onDragOver = nodeType.prototype.onDragOver;
        nodeType.prototype.onDragOver = function (event) {
            if (getDroppedVideo(event)) return true;
            return onDragOver?.apply(this, arguments) ?? false;
        };

        const onDragDrop = nodeType.prototype.onDragDrop;
        nodeType.prototype.onDragDrop = async function (event) {
            const file = getDroppedVideo(event);
            if (!file) return await onDragDrop?.apply(this, arguments) ?? false;

            try {
                await uploadVideo(this, file);
                return true;
            } catch (error) {
                console.error("[Cephy Lazy Nodes] Video upload failed:", error);
                window.alert(`Could not upload video: ${error.message}`);
                return false;
            }
        };
    },
});
