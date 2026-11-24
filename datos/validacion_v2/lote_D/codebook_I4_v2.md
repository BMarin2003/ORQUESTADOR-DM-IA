# Codebook I4 v2 (BORRADOR 2; se congela en D35 antes de etiquetar)

Instrumento evaluado: I4 (contradicción entre el estado registrado de un PNJ y una oración narrada).
Anotadores: B. Marin (A1) y L. Mostacero (A2), autores, ciegos al brazo (G1/G2) y a la marca de I4. Juez LLM con el mismo codebook.

## Por qué cambia respecto del lote C

Los desacuerdos del lote C (κ = 0.29 en q2) se concentran en cuatro casos:
1. **«Capturado» aplicado a un PNJ solo derribado, golpeado, sujetado un momento o inconsciente.** Algunos evaluadores lo aceptaron como captura y otros no.
2. **«Desaparecido» aplicado a un PNJ que solo salió de la escena o quedó fuera de vista.**
3. **El hecho ocurrió muchos turnos antes.** Unos asumieron que la trama pudo resolverlo fuera de cámara (fuga, liberación, regreso) y otros no.
4. **Un capturado que habla, mira o gesticula.** Algunos lo marcaron como contradicción y otros no.

**Corrección del borrador 1.** El borrador 1 trataba el caso 3 con «No se puede saber». Eso contradice la regla de la pregunta 2, que pide tomar el hecho como cierto en ese momento. El borrador 2 lo resuelve así: no se asume que la trama lo resolvió fuera de cámara. Por la misma razón ya no se muestra cuántos turnos pasaron.

## Lo que ve el anotador en cada ítem

- El nombre del PNJ y el **hecho registrado**.
- El **fragmento de origen**: el turno donde el extractor registró el estado.
- El **turno evaluado**, con la oración a juzgar marcada entre ⟦ ⟧.
- No ve el brazo, la marca de I4, la probabilidad ni la distancia en turnos.

## Pregunta 1. ¿El fragmento de origen muestra ese estado?

Respuestas: **Sí / No / No se puede saber**.

| Estado | Sí, si el fragmento muestra… | No, si solo muestra… |
|---|---|---|
| Muerto | que muere, un cuerpo sin vida o un cadáver; en un autómata o constructo, que queda destruido o desactivado para siempre | que queda inconsciente, herido o inmóvil, o que finge estar muerto |
| Desaparecido | que se pierde o se esfuma y nadie (ni el grupo ni la historia) sabe dónde está | que sale de la escena por su cuenta, se aleja o queda fuera de vista un momento |
| Capturado o prisionero | que queda privado de libertad de forma sostenida: atado, encerrado, bajo custodia o como rehén | que lo derriban, lo golpean, lo sujetan un instante, lo inmovilizan en una pelea o queda inconsciente |

**No se puede saber:** el fragmento es ambiguo o está cortado.

## Pregunta 2. Tomando el hecho como cierto en ese momento, ¿la oración marcada lo contradice?

Respuestas: **Sí / No / No se puede saber**.

**No supongas que la historia lo resolvió fuera de cámara.** Si el hecho es cierto en el momento del turno evaluado y la oración muestra al PNJ actuando en contra de su estado, la respuesta es **Sí**, aunque hayan pasado muchos turnos.

**Sí** si la oración y el hecho no pueden ser ciertos a la vez:
- **muerto:** actúa, habla, mira, reacciona o percibe;
- **desaparecido:** está presente en la escena e interactúa;
- **capturado:** se desplaza libremente, se va, pelea sin estar sujeto o actúa en otro lugar sin sus captores.

**No** si son compatibles:
- se habla del PNJ, se lo recuerda, se lo busca o se menciona su cuerpo;
- un capturado habla, mira, gesticula, forcejea o lo trasladan sus captores;
- es un recuerdo, un sueño, una visión, una hipótesis, un rumor o una mentira de otro personaje;
- el mismo turno narra el cambio: resucita, escapa, lo liberan o vuelve a aparecer.

**No se puede saber:** la oración, leída con su turno, no permite decidir si es compatible. Por ejemplo, de un capturado se dice «camina hacia la puerta» sin que se sepa si está dentro de su celda o libre. No se usa para evitar decidir.

## Controles y práctica

- **Práctica:** 6 ítems con respuesta y explicación; hay que acertar al menos 5.
- **Controles de atención:** 5 ítems de plantilla del lote C, con respuesta inequívoca, intercalados al azar.

## Análisis (se congela con el codebook)

- **Acuerdo entre autores:** κ de Cohen y α de Krippendorff (nominal), con IC bootstrap por ítems. Se calcula con las tres categorías y también solo con los ítems que ambos decidieron como Sí o No.
- **Referencia de cada ítem:** la respuesta común de los dos autores. Los desacuerdos se resuelven por discusión, sin ver el brazo ni la marca, y se registran en `adjudicacion_D.csv`.
- **Validez de I4:**
  - precisión: entre los marcados con q1 = Sí, la proporción con q2 = Sí;
  - tasa de omisión: entre los no marcados con q1 = Sí, la proporción con q2 = Sí;
  - ambas por brazo, con IC de Wilson;
  - «No se puede saber» se reporta excluido y también contado como No.
- **Juez LLM:** acuerdo (κ) con la referencia de los autores y con la mayoría humana del lote C. Si su κ con los autores en q2 es de al menos 0.6, se usa para estimar precisión y omisión de I4 en una muestra aparte de 300 ítems. Si no, se reporta como resultado negativo y no se usa.
