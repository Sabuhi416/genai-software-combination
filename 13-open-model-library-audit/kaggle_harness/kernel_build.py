# Kaggle kernel: compile llama.cpp (llama-server) for Tesla T4 (sm75) once and publish it as this kernel's output.
# Generation kernels attach this kernel as a "kernel source" and unpack the tarball instead of compiling (saves ~35 min).
import json, subprocess, time
from pathlib import Path

W = Path("/kaggle/working")
ST = {"t0": time.time()}
def save():
    (W / "build_status.json").write_text(json.dumps(ST, indent=1))

libcuda = subprocess.run("ls /usr/local/nvidia/lib64/libcuda.so /usr/lib/x86_64-linux-gnu/libcuda.so "
                         "/usr/local/cuda/lib64/stubs/libcuda.so 2>/dev/null", shell=True,
                         capture_output=True, text=True).stdout.split()
ST["libcuda"] = libcuda; save()
drv = f"-DCUDA_cuda_driver_LIBRARY={libcuda[0]}" if libcuda else ""
cmd = ("cd /tmp && rm -rf llama.cpp && git clone --depth 1 https://github.com/ggml-org/llama.cpp && cd llama.cpp && "
       f"cmake -B build -DGGML_CUDA=ON -DCMAKE_CUDA_ARCHITECTURES=75 -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF {drv} "
       "> /tmp/cmake.log 2>&1 && cmake --build build --config Release -j 4 --target llama-server > /tmp/build.log 2>&1")
r = subprocess.run(cmd, shell=True)
ST["rc"] = r.returncode; ST["build_s"] = time.time() - ST["t0"]
ST["commit"] = subprocess.run("cd /tmp/llama.cpp && git rev-parse --short HEAD", shell=True,
                              capture_output=True, text=True).stdout.strip()
if r.returncode == 0:
    subprocess.run("cd /tmp/llama.cpp/build && tar czf /kaggle/working/llamacpp-bin.tar.gz bin", shell=True, check=True)
    ST["tar_bytes"] = (W / "llamacpp-bin.tar.gz").stat().st_size
else:
    for f in ["/tmp/cmake.log", "/tmp/build.log"]:
        if Path(f).exists():
            ST[Path(f).name] = Path(f).read_text()[-3000:]
save()
print(json.dumps({k: v for k, v in ST.items() if not k.endswith(".log")}, indent=1), flush=True)
