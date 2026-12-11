#!/bin/bash
set -x
V=${V:-$(CDPATH= cd -- "$(dirname -- "$0")/../.." && pwd)/vendor}
# llama.cpp — todas as variantes de CPU (portável)
cd $V/llama.cpp
cmake -S . -B $V/obj-llama -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_BACKEND_DL=ON -DGGML_CPU_ALL_VARIANTS=ON -DBUILD_SHARED_LIBS=ON -DLLAMA_CURL=OFF -DLLAMA_BUILD_TESTS=OFF -DLLAMA_BUILD_EXAMPLES=OFF -DLLAMA_BUILD_SERVER=ON -DLLAMA_BUILD_TOOLS=ON -DCMAKE_INSTALL_PREFIX=/opt/agenteos/llama -DCMAKE_INSTALL_RPATH='$ORIGIN/../lib' && \
cmake --build $V/obj-llama -j4 && echo LLAMA_OK
# whisper.cpp
cd $V && [ -d whisper.cpp ] || git clone --depth 1 https://github.com/ggml-org/whisper.cpp
cd $V/whisper.cpp && cmake -S . -B $V/obj-whisper -DCMAKE_BUILD_TYPE=Release -DGGML_NATIVE=OFF -DGGML_BACKEND_DL=ON -DGGML_CPU_ALL_VARIANTS=ON -DBUILD_SHARED_LIBS=ON -DWHISPER_BUILD_TESTS=OFF -DWHISPER_SDL2=OFF && \
cmake --build $V/obj-whisper -j4 && echo WHISPER_OK
