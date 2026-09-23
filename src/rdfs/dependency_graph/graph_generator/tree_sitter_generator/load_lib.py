import platform
import sys
from pathlib import Path

TS_LIB_PATH = Path(__file__).parent.parent.parent / "lib"


def get_builtin_lib_path(parent_dir: Path = TS_LIB_PATH) -> Path:
    if sys.platform.startswith("linux"):
        lib_path = parent_dir / "languages-linux-x86_64.so"
    elif sys.platform == "darwin":
        machine = platform.machine()
        if machine == "x86_64":
            lib_path = parent_dir / "languages-darwin-x86_64.dylib"
        elif machine == "arm64":
            lib_path = parent_dir / "languages-darwin-arm64.dylib"
        else:
            raise RuntimeError("Unsupported Darwin platform: " + machine)
    # ==================== [LOCAL PATCH] Windows support ====================
    # 原版没有 win32 分支，Windows 会直接落到最下面的 else，
    # 抛出 RuntimeError("Unsupported platform: win32") —— 也就是原版在 Windows 上
    # 连 import 都过不去。原始代码保留在下面作对照（块注释，未删除）：
    #
    #     else:
    #         raise RuntimeError("Unsupported platform: " + sys.platform)
    #
    # 本地补丁：仓库自带的 lib/ 只有 Linux .so 和 macOS .dylib，
    # 我们用 MSVC 从 tree-sitter-python / tree-sitter-java 源码编了一个
    # languages-win-x86_64.dll（见 ts_build/build_ts_dll.bat）。
    elif sys.platform == "win32":
        if platform.machine().lower() in ("amd64", "x86_64"):
            lib_path = parent_dir / "languages-win-x86_64.dll"
        else:
            raise RuntimeError("Unsupported Windows arch: " + platform.machine())
        if not lib_path.exists():
            raise RuntimeError(
                "Windows tree-sitter bundle missing: " + str(lib_path)
                + "\nBuild it first: ts_build\\build_ts_dll.bat"
            )
    # ================== [/LOCAL PATCH] Windows support ====================
    else:
        raise RuntimeError("Unsupported platform: " + sys.platform)
    return lib_path
