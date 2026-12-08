import os
import zipfile
import stat
import shutil
from pathlib import PurePosixPath, PureWindowsPath


def extract_repo(project_id, upload_path="data/projects"):
    zip_path = os.path.join(upload_path, project_id, "repo.zip")
    extract_to = os.path.join(upload_path, project_id, "extracted")

    os.makedirs(extract_to, exist_ok=True)

    MAX_FILES = 5000
    MAX_FILE_SIZE = 50 * 1024 * 1024       # 50 MB
    MAX_TOTAL_SIZE = 200 * 1024 * 1024     # 200 MB

    extract_root = os.path.realpath(extract_to)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:

        members = zip_ref.infolist()

        if len(members) > MAX_FILES:
            raise ValueError("ZIP contains too many files.")

        total_size = 0
        validated_files = []

        # Validate every ZIP entry before extracting anything.
        for member in members:
            filename = member.filename.replace("\\", "/")

            posix_path = PurePosixPath(filename)
            windows_path = PureWindowsPath(filename)

            if (
                posix_path.is_absolute()
                or windows_path.is_absolute()
                or windows_path.drive
                or ".." in posix_path.parts
            ):
                raise ValueError(
                    f"Unsafe ZIP entry detected: {member.filename}"
                )

            # Reject symbolic links.
            unix_mode = member.external_attr >> 16

            if stat.S_ISLNK(unix_mode):
                raise ValueError(
                    f"Symbolic links are not allowed: {member.filename}"
                )

            target_path = os.path.realpath(
                os.path.join(extract_root, *posix_path.parts)
            )

            if os.path.commonpath([extract_root, target_path]) != extract_root:
                raise ValueError(
                    f"ZIP entry attempts to escape extraction folder: {member.filename}"
                )

            if not member.is_dir():
                if member.file_size > MAX_FILE_SIZE:
                    raise ValueError(
                        f"File exceeds size limit: {member.filename}"
                    )

                total_size += member.file_size

                if total_size > MAX_TOTAL_SIZE:
                    raise ValueError(
                        "ZIP exceeds the maximum uncompressed size of 200 MB."
                    )

            validated_files.append((member, target_path))

        # Extract only after all entries pass validation.
        for member, target_path in validated_files:

            if member.is_dir():
                os.makedirs(target_path, exist_ok=True)
                continue

            os.makedirs(os.path.dirname(target_path), exist_ok=True)

            bytes_written = 0

            with zip_ref.open(member, "r") as source:
                with open(target_path, "wb") as destination:

                    while True:
                        chunk = source.read(1024 * 1024)

                        if not chunk:
                            break

                        bytes_written += len(chunk)

                        if bytes_written > MAX_FILE_SIZE:
                            raise ValueError(
                                f"Extracted file exceeds size limit: {member.filename}"
                            )

                        destination.write(chunk)

    return extract_to



def read_code_files(folder_path):
    code_extensions = (
        ".py", ".js", ".jsx", ".ts", ".tsx",
        ".java", ".cpp", ".cc", ".c", ".h", ".hpp",
        ".cs", ".go", ".rs", ".php", ".rb", ".swift",
        ".kt", ".kts", ".m", ".mm", ".scala",
        ".sql", ".html", ".css", ".scss",
        ".json", ".xml", ".yaml", ".yml",
        ".sh", ".bat", ".ps1"
    )

    # Manifest files with no/unusual extension that dependency analysis needs
    # (e.g. requirements.txt has no code extension, so it's matched by exact name instead)
    manifest_filenames = (
        "requirements.txt", "pipfile", "pyproject.toml",
        "dockerfile", "docker-compose.yml", "docker-compose.yaml",
    )

    files_data = []

    for root, dirs, files in os.walk(folder_path):
        dirs[:] = [
            d for d in dirs
            if d not in (
                "node_modules",
                ".git",
                "__pycache__",
                "venv",
                ".venv",
                "dist",
                "build"
            )
        ]

        for file in files:
            is_code_file = file.lower().endswith(code_extensions)
            is_manifest_file = file.lower() in manifest_filenames

            if is_code_file or is_manifest_file:
                full_path = os.path.join(root, file)
                relative_path = os.path.relpath(full_path, folder_path)

                try:
                    with open(full_path, "r", encoding="utf-8", errors="ignore") as f:
                        content = f.read()

                    files_data.append({
                        "path": relative_path,
                        "content": content
                    })

                except Exception:
                    continue

    return files_data

def list_files(project_id, upload_path="data/projects"):
    extracted_folder = f"{upload_path}/{project_id}/extracted"
    files_data = read_code_files(extracted_folder)
    return [f["path"] for f in files_data]
