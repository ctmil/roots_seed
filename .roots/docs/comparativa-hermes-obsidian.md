# roots_seed — Comparativa con Hermes Agent + Obsidian (memoria de agentes)

> **Foco (pedido del autor, 6-dic-2026):** la **memoria de agentes** — cómo cada sistema **guarda**,
> **recupera** y **hace aprender** a los agentes entre sesiones. No es una comparativa de features
> generales de agente (mensajería, sandboxes, proveedores): eso aparece sólo donde toca la memoria.
>
> **Fuentes:** código de `NousResearch/hermes-agent` leído en el commit `cb6f2f5c` (6-dic-2026), docs
> oficiales y docs de Obsidian (URLs al pie). Cuando el código y la doc se contradicen, **gana el
> código** y se dice. Lo que no se pudo verificar está marcado ❓.

---

## 1. Qué es cada uno, en una línea

| | Es | Unidad de memoria | Para quién |
|---|---|---|---|
| **Hermes Agent** (Nous Research, MIT, feb-2026, pre-1.0) | un agente que **se mejora solo**: después de cada turno, un fork del agente revisa la conversación y decide qué guardar | el **usuario** (un home `~/.hermes/` por perfil) | una persona y su asistente |
| **Obsidian** (app de notas, freeware **propietario**) | una bóveda de markdown local con wikilinks, grafo, propiedades y Bases | la **bóveda** (carpeta de `.md`) | una persona (o un equipo vía Sync) |
| **roots_seed** (GPL-3) | una **estructura de memoria versionada** que vive con el código, más el instrumental para coordinar sesiones y repos | el **proyecto / repo** (`.roots/`) y el **Forest** (N repos) | varias sesiones de agentes + varios humanos sobre los mismos repos |

**La diferencia conceptual de fondo:** Hermes resuelve *"que mi agente me recuerde y aprenda a
trabajar como yo quiero"*. roots_seed resuelve *"que un proyecto no pierda lo aprendido aunque cambie
la sesión, la máquina, la persona o la herramienta — y que las sesiones no se pisen"*. Hermes es
memoria **del agente sobre el usuario**; roots_seed es memoria **del trabajo, que cualquier agente
lee**. Obsidian es, en la combinación, sólo el **soporte y la vista** de esa memoria.

---

## 2. Cómo GUARDA cada uno

### Hermes — dos almacenes chicos + skills como memoria procedural

- **`MEMORY.md`** (notas del agente sobre el *entorno*: convenciones, mañas de tools, rutas) con tope
  **2.200 caracteres**, y **`USER.md`** (quién es el usuario, preferencias, estilo) con tope **1.375**.
  `tools/memory_tool.py` · `tools/memory_tool_store.py`.
- Lleno ⇒ el `add` se **rechaza** y el agente tiene que podar en el mismo batch: no hay
  auto-compactación. La escasez es deliberada: la memoria se inyecta en **cada** turno.
- **Regla de ruteo explícita** en el schema de la tool: memoria = sólo lo que vale para *toda*
  sesión; **lo aprendido haciendo una tarea va a la skill de esa tarea** (`skill_manage`), que se
  carga sólo cuando es relevante (`agent/prompt_builder.py`). *Skills = memoria procedural.*
- Escaneo de seguridad del contenido antes de escribir; gate de aprobación opcional
  (`memory.write_approval`, `/memory approve|reject`).
- **Proveedores externos** (Honcho para modelado dialéctico del usuario, Mem0, Supermemory,
  obsidian-memex…) corren **al lado** de la memoria nativa, **uno a la vez**.

### Obsidian — la bóveda como almacén

- Con Hermes, la integración oficial es una **skill `obsidian` filesystem-first**: lee, busca por
  palabra/nombre, crea y apendea notas con wikilinks en `OBSIDIAN_VAULT_PATH`. **No usa la API de la
  app ni índice semántico.**
- Integraciones más ricas son **de terceros** (plugins del marketplace de Hermes): `obsidian-memex`
  (indexa bóvedas en SQLite, sigue wikilinks y frontmatter con links tipados `supersedes`/`contradicts`,
  escribe sólo en carpetas propias, nunca borra) y `shared-vault` (inyecta secciones relevantes por
  turno, búsqueda híbrida con embeddings locales, read-only por defecto).

### roots_seed — memoria del proyecto, por tipo de documento

- `.roots/` dentro del repo, con **lugar fijo por tipo**: `context.md` (briefing de 30 s),
  `design/decisions.md` (ADRs), `debug/errors-log · fixes-log · migrations`, `tasks/` (planes),
  `journal/`, `docs/`, `state/` (dónde está el trabajo AHORA), `skills/`, `agents/`, `folios/`.
- **Sin tope de tamaño**: se controla por la **escalera de capas** (L0 índice → L1 slice activo → L2
  doc de dominio → L3 corpus) y la métrica CER/FS, no por un límite duro.
- **Plan antes de cada acción** (`on-task-start`) y registro al cerrar (`on-task-done`): la memoria
  se escribe **antes** de hacer, no sólo después de aprender.
- Junto al `.roots`, en un despliegue real conviven **memorias de agente** atómicas (un hecho por
  archivo, con frontmatter `type: user|feedback|project|reference`, enlazadas con `[[slug]]` e
  indexadas en un `MEMORY.md`) — medido en el Forest de origen: ~900 archivos, casi todos con links.
  Es el equivalente funcional a `MEMORY.md`+`USER.md` de Hermes, pero **sin tope** y **en grafo**.

---

## 3. Cómo RECUPERA cada uno

| Mecanismo | Hermes | roots_seed |
|---|---|---|
| Al iniciar sesión | **snapshot congelado** de MEMORY.md + USER.md en el system prompt (los cambios de mitad de sesión van a disco pero entran recién en la próxima — para no romper el prompt cache) | hook `session-start`: `context.md` → registro → `tasks/` → `journal/`; índice de memorias cargado |
| Durante la sesión | `skills_list` (nombres+descripciones) → `skill_view` → una referencia a la vez (carga progresiva) | **capa de entrega** (v1.19): en **cada prompt** llegan la *bandeja* (claims propios + mensajes abiertos del bus), el *manifiesto* normativo del proyecto activo y el *guard* de contexto |
| Conversaciones pasadas | **`session_search`**: SQLite + FTS5 sobre todas las sesiones, deduplicado por linaje de compactación. ⚠️ El README dice "con resumen LLM"; **el código dice "No LLM calls — every shape returns actual DB messages"** (`tools/session_search_tool.py`) — gana el código | **no hay búsqueda de transcripts**. Lo que sobrevive a una sesión es lo que se escribió en `.roots/`; las **actas** de pre-compactación (registro, no resumen) quedan como archivo, pero no indexadas |
| Por relevancia semántica | sólo vía proveedor externo / plugin | no; por estructura (dónde está cada tipo) + grep |

**Lectura:** Hermes recupera **por similitud y por historial** (qué se habló); roots_seed recupera
**por lugar y por momento** (qué documento corresponde a este tipo de cosa, y qué tiene que llegar
en este prompt aunque nadie lo busque). La tesis de la capa de entrega — *"los documentos se eligen
por TEMA y los normativos no compiten en esa selección"* — es justamente la falla que un buscador
semántico **no** resuelve: la regla de forma nunca es similar al tema de la tarea.

---

## 4. Cómo APRENDE cada uno — la diferencia más grande

### Hermes: aprendizaje automático, con curaduría automática

1. **Revisión en background después del turno** (`agent/background_review.py`): un **fork del
   agente** re-lee la conversación y se pregunta *"¿hay que guardar o actualizar alguna
   memoria/skill?"*. Comparte el prompt cache del padre y corre con whitelist de tools. Cadencia
   configurable (`memory.nudge_interval`, `skills.creation_nudge_interval`).
2. **Los prompts de revisión son la parte más valiosa del sistema** — reglas aprendidas en
   producción y escritas con el motivo al lado:
   - *Grounding*: guardar sólo hechos **anclados** en un mensaje o resultado concreto; **nunca
     inferir** rasgos, rol, nivel o preferencias del tono o del tema; no convertir un pedido puntual
     en preferencia permanente salvo "siempre / a partir de ahora / acordate".
   - *Forma de una skill*: procedimiento primero; un pitfall = **regla generalizable + una cláusula
     de por qué**, no la narración del incidente; **sin números de PR, fechas ni tickets como
     contenido**; la misma lección dos veces es **una** regla; corregir la frase que engañó en vez
     de apendear "UPDATE: …".
   - *Qué NO capturar*: fallas de entorno (binario faltante, credencial sin configurar); **afirmaciones
     negativas sobre tools** ("X no anda") — *se endurecen en negativas que el agente cita contra sí
     mismo meses después de arreglado*; errores transitorios; narrativas de una sola vez; y **fallas
     sin resolver presentadas como "workflow recomendado"**.
   - El prompt de skills pide ser **ACTIVO**: *"una pasada que no hace nada es una oportunidad de
     aprendizaje perdida"*.
3. **Curator** (`agent/curator.py`): en inactividad, transiciona el ciclo de vida de las skills por
   uso, y opcionalmente un fork **consolida, archiva o parchea**. Invariantes: sólo toca skills que
   creó la revisión automática (**procedencia**: `tools/skill_provenance.py` separa lo que pidió el
   usuario de lo que escribió el fork); **nunca borra, archiva**; las *pinned* no se tocan.
4. **Rollback de skills**: antes de cada pasada mutante, snapshot `tar.gz` de `~/.hermes/skills/`
   con manifiesto; el rollback primero snapshotea el estado actual (`agent/curator_backup.py`).
   **La memoria (MEMORY.md/USER.md) no tiene historial.**
5. **Lock humano**: `hermes curator lock <skill>` — el agente no puede escribir esa skill por ningún
   camino (tool, write_file, terminal) ni des-lockearla (`tools/skill_lock.py`).

### roots_seed: aprendizaje explícito, con promoción entre capas

1. **Se escribe por protocolo, no por nudge**: hooks `on-task-start` / `on-task-done` / `on-error` /
   `on-fix` / `session-end` dicen **qué** documento se actualiza en **qué** momento.
2. **Promoción en cadena** — lo que se aprendió abajo sube:
   hoja (`workbench/leaves/`, efímera) → **raíz** (`.roots/`) antes de que caiga ·
   cliente → **source** (*discovery promotion*, con el humano decidiendo qué gradúa) ·
   workspace → **base del seed** (agentes/skills probados) · seed → **upstream público**
   (`roots-suggest/issue/pr/triage`).
3. **Reglas duras con su incidente**: el seed y sus despliegues guardan la regla **con la fecha y
   el costo que la originó** (p.ej. "sin precisión en un caso, no se masifica"; "un instrumento que
   miente de forma plausible" + su control).
4. **Actas de pre-compactación**: *no un resumen, un REGISTRO* — sale del transcript, lista hechos
   verificables; si el acta y el relato del agente difieren, **gana el acta**.
5. **Todo en git**: cada cambio de memoria tiene autor, fecha, diff y reversión.

### El contraste, en una frase

> **Hermes aprende solo y se cura solo; roots_seed aprende por contrato y se audita.**
> Hermes optimiza la **tasa** de aprendizaje (cada turno puede dejar algo); roots_seed optimiza la
> **confiabilidad** de lo aprendido (quién lo escribió, cuándo, por qué, y cómo deshacerlo) y que
> **llegue** a quien lo necesita.

Una diferencia de estilo que vale la pena notar: Hermes **prohíbe** fechas e incidentes en las
skills (la regla tiene que valer sin la historia); roots_seed **los exige** junto a la regla (la
historia es lo que hace que la regla se respete y se pueda revisar). Las dos posturas tienen razón
para su alcance: una skill de un asistente personal tiene que ser compacta; una regla de un equipo
tiene que ser **defendible** cuando alguien quiere saltársela.

---

## 5. Varias sesiones, varios agentes

| | Hermes | roots_seed |
|---|---|---|
| Aislamiento | **perfiles** (`hermes -p`): home, memoria y sesiones propias | una sesión por pestaña; identidad `session=<tab>/<pid>/<uuid>` |
| Coordinación | **Kanban** SQLite compartido por los perfiles de **un host**; `delegate_task` (≤10 subagentes, sin memoria propia) | **tres semáforos**: `sync-lock` (worktrees) · `work-claim` (el trabajo, con vida verificable VIVA/MUERTA y `loop=`) · semáforo de entorno |
| Mensajes entre sesiones | ❓ no documentado más allá del Kanban | bus `state/comms.md` **ruteado por scope reclamado** (se le escribe a `@client-42` sin saber qué pestaña lo tiene) y entregado por hook |
| Entre máquinas | no hay memoria compartida entre hosts; según terceros, no apuntar dos procesos al mismo home ❓ | por diseño: git es el transporte; el `.roots` viaja con el repo |
| Escritura concurrente | lock de archivo en el store de memoria (`fcntl`/`msvcrt`); **sin locks sobre la bóveda** de Obsidian | runtime fuera de git (`.claim`, `.SYNCING`) para que un lock nunca genere conflictos |

---

## 6. Versionado, apertura, interfaz

| | Hermes + Obsidian | roots_seed |
|---|---|---|
| Historial de memoria | ninguno en MEMORY/USER; snapshots de skills; Obsidian Sync guarda versiones 1–12 meses (pago) | git completo |
| Licencia | Hermes **MIT**; Obsidian **propietario** (gratis, no open source) | **GPL-3**, todo markdown + JSON |
| Formato de skills | `SKILL.md` estándar **agentskills.io** + hub con **escáner de seguridad** | mismo `SKILL.md` (store → activación Claude Code / Codex) + **routing negativo** obligatorio en la `description` |
| Interfaz humana sobre la memoria | Obsidian: grafo, backlinks, propiedades, Bases, Canvas; dashboard de Hermes con pestaña Obsidian (plugin de terceros) | editor + `forest-dashboard` (Groves → Trees → Branches) + tablero htree |
| Publicación | Obsidian Publish (pago) | **folios**: la cara pública del mismo documento + `reception.md` (lo que vuelve) |
| Portabilidad entre herramientas | importa memoria/skills de Claude Code, Codex, Cursor, OpenClaw (`hermes import-agent`) | tool-agnostic por formato; activación generada para Claude Code y Codex |

---

## 7. Qué podríamos tomar (propuestas, ninguna implementada)

Ordenadas por valor/costo. **No se toca código del seed sin OK del autor.**

1. **Adoptar el texto de las reglas de revisión de Hermes como skill del seed** (`roots-learn` o
   dentro de `on-task-done`): grounding (*no inferir del tono*), *no capturar afirmaciones negativas
   sobre tools*, *no presentar fallas sin resolver como workflow*, *la misma lección dos veces es una
   regla*, *corregir la frase que engañó en vez de apendear*. Costo: un archivo. Es lo más barato y
   lo que más falta: hoy decimos **cuándo** escribir memoria, no **qué no** escribir.
2. **Búsqueda sobre sesiones pasadas** (FTS5 local sobre transcripts y actas), **read-only**, como
   instrumento de diagnóstico — sin convertirla en fuente de verdad (la verdad sigue siendo `.roots/`).
3. **Procedencia + lock humano** para memorias y skills: marcar qué escribió un agente sin pedido
   vs. qué pidió el humano, y permitir *pinnear* una regla para que ningún agente la reescriba.
4. **Topes y higiene del índice**: el `MEMORY.md` del Forest de origen ya excede lo que se carga
   (se corta a mitad). Hermes resuelve con tope duro + "podá en el mismo batch"; para nosotros
   alcanzaría un **chequeo** (aviso, no bloqueo — invariante 1 de la capa de entrega).
5. **Una pasada de "curaduría" periódica** que consolide memorias duplicadas — **archivando, nunca
   borrando**, y con commit (que ya nos da el rollback que Hermes tuvo que construir con tar.gz).
6. **Obsidian como vista opcional del `.roots/`**: es todo markdown; con wikilinks `[[…]]` y
   frontmatter ya se ve como grafo sin cambiar nada. Documentarlo como receta, no como dependencia
   (Obsidian no es open source).

## 8. Dónde roots_seed está adelante (y no conviene perderlo)

- **Memoria auditable y reversible** (git) frente a memoria auto-escrita sin historial.
- **Memoria de equipo y de proyecto**, multi-repo, multi-máquina, multi-herramienta.
- **La capa de entrega**: que la regla de forma **llegue** sin que nadie la busque — ningún buscador
  semántico lo resuelve.
- **Coordinación con vida verificable** (claims VIVA/MUERTA, bus por scope) — Hermes no tiene
  equivalente fuera de un host.
- **Promoción hacia arriba** (cliente → source → seed → upstream): el aprendizaje de uno sirve al
  resto; en Hermes el aprendizaje queda en el home de un usuario.
- **Actas como registro** frente a resúmenes escritos por el propio agente.

## 9. Riesgos que Hermes ya documentó y nos aplican

- **El agente que dice haber guardado y no guardó** (reportado por terceros con modelos débiles) —
  en nuestro caso: *"verificar por el camino real"*, releer lo escrito.
- **Prompt injection vía notas** traídas de la web o escritas por otro agente — Hermes etiqueta lo
  recuperado como *evidencia, no instrucciones* (`shared-vault`); nosotros lo aplicamos al bus entre
  sesiones, conviene decirlo también de las memorias.
- **La auto-escritura activa** ("una pasada que no hace nada es una oportunidad perdida") tiende a
  **acumular**: Hermes necesitó curator, archivo y rollback para contenerla.

---

## Fuentes

- Repo y README: https://github.com/NousResearch/hermes-agent (código leído en `cb6f2f5c`, 6-dic-2026):
  `tools/memory_tool.py`, `tools/memory_tool_store.py`, `agent/background_review.py`,
  `agent/prompt_builder.py`, `tools/session_search_tool.py`, `agent/curator.py`,
  `agent/curator_backup.py`, `tools/skill_provenance.py`, `tools/skill_lock.py`,
  `hermes_cli/setup_agent_import.py`.
- Memoria: https://hermes-agent.nousresearch.com/docs/user-guide/features/memory
- Proveedores de memoria: https://hermes-agent.nousresearch.com/docs/user-guide/features/memory-providers
- Skills: https://hermes-agent.nousresearch.com/docs/user-guide/features/skills
- Delegación: https://hermes-agent.nousresearch.com/docs/user-guide/features/delegation
- Kanban: https://hermes-agent.nousresearch.com/docs/user-guide/features/kanban
- Arquitectura: https://hermes-agent.nousresearch.com/docs/developer-guide/architecture
- Skill obsidian (oficial): https://www.skills.sh/nousresearch/hermes-agent/obsidian
- obsidian-memex: https://hermes-agent.nousresearch.com/marketplace/obsidian-memex
- shared-vault: https://hermes-agent.nousresearch.com/marketplace/shared-vault
- Skills de Obsidian: https://github.com/kepano/obsidian-skills
- Honcho: https://github.com/plastic-labs/honcho
- Licencia Obsidian: https://obsidian.md/license · Bases: https://obsidian.md/help/bases ·
  CLI: https://obsidian.md/help/cli · Sync: https://obsidian.md/help/sync/version-history
- Críticas (terceros): https://aitoolsreview.co.uk/insights/hermes-agent-obsidian-shared-memory ·
  https://hermesatlas.com/use-cases/obsidian-second-brain
- roots_seed: `roots_seed.md` v1.35 (§ Delivery layer, § Work semaphore, § Agents and skills,
  § Workbench/leaves, § Folios), `manual.md`, `README.md`.

❓ **No verificado:** fecha oficial de lanzamiento; un "proveedor de memoria Obsidian" en v0.14
citado por una guía comunitaria; licencia de `kepano/obsidian-skills`; mensajería entre perfiles
más allá del Kanban.
