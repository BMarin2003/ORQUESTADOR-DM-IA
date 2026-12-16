# Anonymized deposit (double-blind review)

This repository is the deposit of the submission: code, data, annotations under rater codes, judge outputs, the
deviations log (in Spanish), the context-delivery kit and the complete logs.

## Verify

```
pip install numpy scipy opentimestamps-client
PYTHONUTF8=1 python datos/validacion_v2/verificar_v5.py
```

It exits with code 0 only if everything matches. It checks:

- every hash in `datos/validacion_v2/MANIFIESTO_v6.sha256` (SHA-256 of the content with LF line endings);
- that `MANIFIESTO_v6.sha256` cites the earlier manifest `MANIFIESTO_v5.sha256` (`ce1bc4cb…4e25`);
- that each manifest, and the anonymization layer, is sealed by its OpenTimestamps file (`.ots`);
- every frozen plan;
- three analyses, rerun in a temporary folder and compared with the stored outputs.

## Anonymization

Some files were changed for review: names, the institution, local paths, the repository user and e-mail addresses were
replaced by placeholders (`Author A`, `[institution]`, `<REPO>`, `<USER>`, `[email]`). Some files outside the scope of
the deposit were left out. `datos/validacion_v2/ANONIMIZACION_espejo_v6.json` declares each changed or omitted file:

- the SHA-256 of the original;
- the SHA-256 of the anonymized file;
- the category of replacement.

It never lists the replaced terms. The verifier accepts a file that differs from the manifest only if the layer declares
it and its content matches the declared anonymized hash exactly. Any other change is a failure.

## Layout

- `experimento/scripts/`: analysis, instrument and figure scripts (`reporte_v2/`, `instrumentos/`).
- `motor/`: the game-master engine (both arms), the player agent, the extractor and its prompts.
- `datos/datos_v2/`: instrument values and every result file cited in the paper (`revision_v36/` holds D87 and D88).
- `datos/validacion_v2/`: frozen plans, the deviations log, validation lots, human annotations, judge outputs and the verifier.
- `datos/transcripciones/`: the narration of the 54 campaigns (Spanish).
- `datos/logs.tar.xz`: the complete per-turn and per-call logs. Run `tar -xJf datos/logs.tar.xz` from the root.
- `context_delivery_kit/`: the stub kit applied to three open frameworks, with its results.
- `supplement/part_c/`: the Part C form and its changes.

Licenses: code MIT (`LICENSE`), data CC BY 4.0 (`LICENSE-DATA.md`).
