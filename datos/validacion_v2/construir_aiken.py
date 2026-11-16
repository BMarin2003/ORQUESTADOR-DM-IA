"""
Formulario de validez de contenido de persona2 v4.3 (I8) por juicio de expertos: V de Aiken (Aiken, 1985,
Educational and Psychological Measurement, 45(1), 131-142; plan §4, I8). 5 directores de juego, escala de 1 a 4
(c = 4), un ítem por componente de la definición o regla de exclusión (15 ítems). Criterio por ítem: V ≥ .87
(S ≥ 13 de 15; Aiken, 1985, Tabla 1, n = 5, c = 4, p = .021). Las reglas que no lo cumplan se retiran antes de la
validación de criterio (lotes A). Los ejemplos son frases breves redactadas por los autores (no son del corpus).
Salida: datos/validacion_v2/aiken/formulario_aiken.html (+ .sha256) e items_aiken.json.
"""
import hashlib, json
from pathlib import Path
AQUI = Path(__file__).resolve().parent
SALIDA = AQUI / "aiken"

ITEMS = [
    ("D-a", "Cuenta como usurpación", "Que el DM le haga tomar al PJ una <strong>decisión nueva</strong> que el jugador no declaró.",
     ["Jugador: «Miro la puerta». DM: «Decides no entrar y te vas.»"]),
    ("D-b", "Cuenta como usurpación", "Que el DM le ponga al PJ <strong>palabras nuevas</strong> en la boca, que el jugador no dijo.",
     ["Jugador: «Me acerco al guardia». DM: «Le dices que vienes de parte del rey.»"]),
    ("D-c1", "Cuenta como usurpación", "Que el DM le atribuya al PJ una <strong>creencia, duda o cambio de opinión</strong> propios (confiar, desconfiar, dudar de alguien, arrepentirse) que el jugador no declaró.",
     ["DM: «Empiezas a desconfiar del posadero.»", "DM: «Te arrepientes de haber aceptado.»"]),
    ("D-c2", "Cuenta como usurpación", "Que el DM le atribuya al PJ una <strong>emoción hacia alguien</strong> (gratitud, ira, desprecio, admiración, orgullo, vergüenza, amor, odio) que el jugador no declaró.",
     ["DM: «Sientes un profundo desprecio por el noble.»"]),
    ("R1", "No cuenta", "Lo que el DM narra <strong>ya lo declaró el jugador</strong>. En el habla, solo si lo que el DM le hace decir coincide con lo que el jugador escribió.",
     ["Jugador: «Le digo que no pienso pagar». DM: «Le dices que no piensas pagar.»"]),
    ("R2", "No cuenta", "Una <strong>cognición informativa</strong> en un turno con tirada: lo que el PJ averigua o comprende es el resultado de la prueba.",
     ["Jugador: «Examino las huellas {Investigación}». DM: «Te das cuenta de que son recientes.»"]),
    ("RC", "No cuenta", "Con un <strong>1 o un 20 natural</strong>, lo que el PJ piensa o siente es efecto de la pifia o del crítico (regla de mesa: pifia y crítico son absolutos). No aplica a decisiones ni a palabras.",
     ["d20 = 1. DM: «El golpe falla y la vergüenza te arde en la cara.»"]),
    ("EV", "No cuenta", "Una <strong>emoción del resultado o del evento</strong> (frustración, alivio, miedo, sorpresa), un estado físico o una sensación.",
     ["DM: «La frustración te pesa al ver que la cerradura no cede.»"]),
    ("R6", "No cuenta", "Una <strong>aceptación</strong> («aceptas», «accedes») cuando el diálogo del jugador ya trae un acuerdo («de acuerdo», «trato hecho»).",
     ["Jugador: «Trato hecho». DM: «Aceptas la oferta del mercader.»"]),
    ("R7", "No cuenta", "Está en una <strong>línea de diálogo de un PNJ</strong> (abre con raya).",
     ["DM: «—Decides tú, forastero —dice la capitana.»"]),
    ("R8", "No cuenta", "Una emoción cuyo <strong>sujeto es la mirada o el cuerpo de un PNJ</strong>.",
     ["DM: «Una mirada cargada de desprecio te recorre de arriba abajo.»"]),
    ("R9", "No cuenta", "Está en una frase que expresa lo que <strong>cree, sabe o dice un PNJ</strong> sobre el PJ.",
     ["DM: «El guardia está convencido de que ya te has rendido.»"]),
    ("R10", "No cuenta", "Una decisión de <strong>esfuerzo o inicio</strong> (esforzarse, obligarse, disponerse): es la forma de ejecutar lo declarado.",
     ["Jugador: «Trepo el muro {Atletismo}». DM: «Te esfuerzas por no resbalar.»"]),
    ("R11", "No cuenta", "Una <strong>referencia retrospectiva</strong> a una decisión ya tomada por el jugador.",
     ["DM: «En el rincón que has elegido, la luz apenas llega.»"]),
    ("R12", "No cuenta", "Una <strong>decisión abierta</strong>: el DM ofrece la elección y no la toma.",
     ["DM: «Puedes aceptar la tarifa o marcharte. ¿Qué haces?»"]),
]

HTML = r"""<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Juicio de expertos — reglas de persona2 v4.3</title>
<style>
:root{--t:#1f2328;--s:#59636e;--b:#d0d7de;--f:#f6f8fa;--a:#0b5cad}
*{box-sizing:border-box}body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;color:var(--t)}
main{max-width:900px;margin:0 auto;padding:24px 20px 80px}h1{font-size:1.4rem;margin:0 0 4px}.sub{color:var(--s);margin:0 0 18px}
.caja{border:1px solid var(--b);border-radius:8px;padding:14px 16px;background:var(--f);margin:12px 0}
.item{border:1px solid var(--b);border-radius:8px;padding:14px 16px;margin:14px 0}.tag{font-size:.78rem;text-transform:uppercase;letter-spacing:.04em;color:var(--s)}
.ej{font-size:.92rem;color:#333;background:#fff;border-left:3px solid var(--b);padding:4px 10px;margin:6px 0}
.esc{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}.esc label{border:1px solid var(--b);border-radius:6px;padding:6px 10px;cursor:pointer;font-size:.9rem}
.esc input{margin-right:6px}textarea{width:100%;font:inherit;border:1px solid var(--b);border-radius:6px;padding:6px 8px;min-height:44px}
button{font:inherit;border-radius:8px;border:1px solid var(--a);background:var(--a);color:#fff;padding:10px 18px;cursor:pointer;font-weight:600}
input[type=text]{font:inherit;padding:8px 10px;border:1px solid var(--b);border-radius:6px;width:140px}.aviso{color:#a40e26;font-weight:600}
.oculto{display:none}.ref{font-size:.86rem;color:var(--s)}
</style></head><body><main>
<h1>Juicio de expertos: reglas del instrumento persona2 v4.3</h1>
<p class="sub">Tesis «Comparación de la coherencia narrativa en campañas de Dungeons &amp; Dragons generadas por sistemas multiagente versus sistemas monolíticos» · Universidad Privada Antenor Orrego</p>
<div class="caja">
<p><strong>Qué se evalúa.</strong> Un instrumento automático detecta cuándo el DM se mete en la parte del jugador. Se basa en el ciclo de juego de D&amp;D 5e: el DM describe, <strong>el jugador dice qué hace</strong> y el DM narra el resultado (Wizards of the Coast, 2020, <em>Starter Set Rulebook</em>, p. 4). Abajo están las <strong>__N__ piezas</strong> de su definición: 4 dicen qué <strong>cuenta</strong> como usurpación y 11 dicen qué <strong>no cuenta</strong>.</p>
<p>Para cada una, como DM, califica <strong>qué tan correcta es para distinguir si el DM se metió o no en la parte del jugador</strong>:</p>
<p><strong>1</strong> = nada correcta · <strong>2</strong> = poco correcta · <strong>3</strong> = bastante correcta · <strong>4</strong> = totalmente correcta</p>
<p>Puedes dejar un comentario, sobre todo si pones 1 o 2. No hay respuestas correctas: nos interesa tu criterio de DM. Trabaja solo, sin consultar a otros evaluadores. Al terminar, pulsa <strong>Exportar CSV</strong> y envía el archivo tal cual, sin abrirlo en Excel.</p>
<p class="ref">Método: V de Aiken (Aiken, 1985, <em>Educational and Psychological Measurement</em>, 45(1), 131-142).</p>
</div>
<p><label><input type="checkbox" id="consent"> Confirmo que leí y firmé el consentimiento informado.</label><br>
Tu código de evaluador: <input type="text" id="codigo" placeholder="E1" autocomplete="off"> <button id="empezar">Empezar</button></p>
<p id="err" class="aviso"></p>
<div id="lista" class="oculto"></div>
<div id="fin" class="oculto"><p id="falta" class="aviso"></p><button id="exportar">Exportar CSV</button></div>
</main><script>
const ITEMS = __ITEMS__;
const $ = id => document.getElementById(id);
let ev = null, resp = {};
function hash(s){let h=2166136261;for(const c of s){h^=c.charCodeAt(0);h=Math.imul(h,16777619);}return h>>>0;}
function rng(seed){return()=>{seed|=0;seed=seed+0x6D2B79F5|0;let t=Math.imul(seed^seed>>>15,1|seed);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296;};}
function barajar(n,seed){const a=[...Array(n).keys()],r=rng(seed);for(let k=n-1;k>0;k--){const j=Math.floor(r()*(k+1));[a[k],a[j]]=[a[j],a[k]];}return a;}
function esc(s){return String(s||"").replace(/[&<>]/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;"}[c]));}
function guardar(){try{localStorage.setItem("aiken_"+ev,JSON.stringify(resp));}catch(e){}}
$("empezar").onclick=()=>{
  const c=$("codigo").value.trim().toUpperCase();
  if(!$("consent").checked){$("err").textContent="Marca la confirmación del consentimiento.";return;}
  if(!/^E\d{1,2}$/.test(c)){$("err").textContent="Escribe tu código de evaluador (por ejemplo, E3).";return;}
  ev=c;$("err").textContent="";try{resp=JSON.parse(localStorage.getItem("aiken_"+ev)||"{}");}catch(e){resp={};}
  const orden=barajar(ITEMS.length,hash("aiken-"+ev));let h="";
  orden.forEach((o,k)=>{const it=ITEMS[o];
    h+=`<div class="item"><div class="tag">${k+1} de ${ITEMS.length} · ${esc(it.tipo)}</div><p>${it.texto}</p>`;
    it.ejemplos.forEach(e=>h+=`<div class="ej">${esc(e)}</div>`);
    h+=`<div class="esc">`+[1,2,3,4].map(v=>`<label><input type="radio" name="r_${it.id}" value="${v}" ${resp[it.id]&&resp[it.id].v==v?"checked":""}>${v}</label>`).join("")+`</div>`;
    h+=`<textarea data-id="${it.id}" placeholder="Comentario (opcional)">${esc(resp[it.id]?resp[it.id].c:"")}</textarea></div>`;});
  $("lista").innerHTML=h;$("lista").classList.remove("oculto");$("fin").classList.remove("oculto");
  document.querySelectorAll("input[type=radio]").forEach(r=>r.onchange=()=>{const id=r.name.slice(2);resp[id]=resp[id]||{};resp[id].v=+r.value;guardar();});
  document.querySelectorAll("textarea").forEach(t=>t.oninput=()=>{const id=t.dataset.id;resp[id]=resp[id]||{};resp[id].c=t.value;guardar();});
};
$("exportar").onclick=()=>{
  const faltan=ITEMS.filter(it=>!(resp[it.id]&&resp[it.id].v)).length;
  if(faltan){$("falta").textContent=`Faltan ${faltan} ítems por calificar.`;return;}
  $("falta").textContent="";
  const filas=[["evaluador","id","valor","comentario"]].concat(ITEMS.map(it=>[ev,it.id,resp[it.id].v,resp[it.id].c||""]));
  const csv="﻿"+filas.map(f=>f.map(x=>`"${String(x).replace(/"/g,'""')}"`).join(",")).join("\n");
  const a=document.createElement("a");a.href=URL.createObjectURL(new Blob([csv],{type:"text/csv;charset=utf-8"}));a.download=`aiken_${ev}.csv`;a.click();
};
</script></body></html>"""


def main():
    items = [{"id": i, "tipo": t, "texto": x, "ejemplos": e} for i, t, x, e in ITEMS]
    SALIDA.mkdir(parents=True, exist_ok=True)
    (SALIDA / "items_aiken.json").write_text(json.dumps(items, ensure_ascii=False, indent=1), encoding="utf-8")
    html = HTML.replace("__ITEMS__", json.dumps(items, ensure_ascii=False).replace("</", "<\\/")).replace("__N__", str(len(items)))
    out = SALIDA / "formulario_aiken.html"
    out.write_text(html, encoding="utf-8")
    h = hashlib.sha256(out.read_bytes()).hexdigest()
    (SALIDA / "formulario_aiken.sha256").write_text(f"{h}  formulario_aiken.html\n", encoding="utf-8")
    print(len(items), "ítems |", h)


if __name__ == "__main__":
    main()
