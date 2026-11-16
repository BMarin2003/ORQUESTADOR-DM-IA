@echo off
rem Servidor del juez de G-Eval (plan v5, ?8): llama.cpp b12110 (Vulkan, RX 9070 XT), Qwen3-30B-A3B-Instruct-2507 Q5_K_M.
rem Deja esta ventana abierta mientras corre geval_v5.py. Para detenerlo: Ctrl+C.
set H=C:\BMARIN2003\DEV\herramientas
"%H%\llama.cpp\b12110\llama-server.exe" -m "%H%\modelos\Qwen3-30B-A3B-Instruct-2507-Q5_K_M.gguf" --device Vulkan0 -ngl 99 --n-cpu-moe 14 -c 8192 -np 1 --port 8088 --seed 744834978
