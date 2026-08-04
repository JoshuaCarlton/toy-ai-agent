import os
import subprocess


def run_python_file(
    working_directory: str, file_path: str, args: list[str] | None = None
) -> str:
    try:
        working_dir_abs = os.path.abspath(working_directory)
        target_file = os.path.normpath(os.path.join(working_dir_abs, file_path))
        if os.path.commonpath([working_dir_abs, target_file]) != working_dir_abs:
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
        if not os.path.isfile(target_file):
            return f'Error: "{file_path}" does not exist or is not a regular file'
        if not target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file'
        command = ["python", target_file]
        if args:
            command.extend(args)
        completed = subprocess.run(command, capture_output=True, text=True, timeout=30)  # noqa: PLW1510
        message = ""
        if completed.returncode != 0:
            message += f" Process exited with code {completed.returncode}"
        if completed.stderr == "" and completed.stdout == "":
            message += " No output produced"
        if completed.stderr != "":
            message += f" STDERR: {completed.stderr}"
        if completed.stdout != "":
            message += f" STDOUT: {completed.stdout}"
        return message
    except Exception as e:  # noqa: BLE001
        return f"Error: executing Python file: {e}"
