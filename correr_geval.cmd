@echo off
rem G-Eval v5 de punta a punta. Requiere: r?bricas reconciliadas en datos\validacion_v2\geval\rubricas_geval_v5.json
rem y el servidor del juez abierto en otra ventana (iniciar_juez.cmd). Se puede volver a ejecutar: retoma donde qued?.
cd /d C:\BMARIN2003\DEV\proyecto
set PYTHONUTF8=1
set PY=C:\BMARIN2003\DEV\herramientas\venv-tesis\Scripts\python.exe
set S=experimento\scripts\reporte_v2\geval_v5.py
set LOG=datos\datos_v2\geval_v5\registro_geval.txt
docker start dmia_db >nul
%PY% %S% --verificar || goto :fin
%PY% %S% --autocot >> %LOG% 2>&1 || goto :fin
if not exist datos\datos_v2\geval_v5\sensibilidad.json %PY% %S% --sensibilidad >> %LOG% 2>&1
%PY% %S% --muestra >> %LOG% 2>&1
:fin
echo Terminado. Revisa %LOG%
pause
