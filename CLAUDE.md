# CFO Inteligente
Sistema financiero, contable y jurídico para Conexión Consultora (estudio jurídico-contable, Uruguay). Producción en Railway. Operaciones reales bimoneda (UYU/USD) + motor jurídico local con corpus de sentencias, normas y resoluciones URCDP.

## Stack
- Backend: Python 3.11 + FastAPI 0.115 + SQLAlchemy 2.0 (SYNC) + Pydantic + Alembic
- Frontend: React 19 + Vite 7 + TailwindCSS 3.4 + Recharts + Framer Motion (JS puro)
- BD: PostgreSQL 15 (UUID PK, soft delete con `deleted_at`)
- IA cloud: Anthropic API — `claude-sonnet-4-5-20250929` (SQL, narrativa, soporte, ALA, contratos)
- IA local (Atlas): Ollama (gemma4, qwen3.6:27b) + vLLM (llama-3.3-70b-instruct-awq) — uso jurídico
- Deploy: Railway. Backend `dazzling-courage`, frontend `sunny-serenity`. Auto-deploy en push a `main`
- Cotización: DolarApi (`uy.dolarapi.com/v1/cotizaciones/usd`)

## Arquitectura de ramas
- **`main`** → producción Railway. Cualquier push despliega. Contiene SOLO lo apto para producción.
- **`local-only`** → rama de trabajo con motor jurídico, corpus legal, scripts de ingesta, modelos RAG. **JAMÁS se pushea a `main`**. Tampoco a `origin/local-only` salvo orden explícita.
- Worktrees: `worktree-agent-*` son sandboxes temporales de agentes, no commitear desde ahí sin revisión.

## Módulos del sistema

| Módulo | Estado | Backend | Frontend | Descripción |
|---|---|---|---|---|
| Dashboard | activo | sí | sí | Métricas, gráficos Recharts |
| Operaciones | activo | sí | sí | CRUD bimoneda, retiros, distribuciones |
| CFO AI | activo | sí | sí | NL→SQL (Haiku router → templates → Sonnet fallback), streaming SSE |
| Expedientes | activo | sí | sí | Sincronización SOAP Poder Judicial UY |
| Casos | activo | sí | sí | CRUD legal con estados y prioridades |
| Contratos (Notarial) | activo | sí | sí | Plantillas DOCX, extracción de campos con Claude |
| Indicadores | activo | sí | sí | UI, UR, BPC, inflación, cotización USD |
| Soporte AI | activo | sí | sí | Chat con documentación contextual |
| Contable | activo | sí | sí | 10 servicios DGI (afiliación, consultas, otras consultas, etc.) |
| ALA (Anti-Lavado) | activo | sí | sí | Verificación PEP/ONU/OFAC/UE, certificado PDF |
| DGR (Trámites) | activo | sí | no | Scheduler + scraping trámites DGR (sin UI propia aún) |
| Jurisprudencia | activo | sí | sí | 103.574 sentencias, búsqueda full-text |
| Normativa | parcial | sí | **deshabilitado** | 22.130 normas + aliases jurídicos; UI comentada en App.jsx/Sidebar.jsx |
| URCDP | activo | sí | sí | 1.132 resoluciones, embeddings + RAG híbrido |
| RAG Jurídico | activo | sí | (vía Soporte/CFO) | Orquestador Ollama+vLLM contra corpus legal |
| Doctrina | pendiente | modelo | no | Tabla con 1.061 registros; falta service/endpoint/UI |
| Telegram | activo | sí | n/a | Notificaciones/bot (modelo `telegram_usuario`) |

## Routers backend (21)
`auth` `/api/auth` · `operaciones` `/api/operaciones` · `tipo_cambio` `/api/tipo-cambio` · `cfo` `/api/cfo` · `cfo_streaming` `/api/cfo` · `chat_export` `/api/cfo` · `frases_motivacionales` (sin prefix) · `catalogos` `/api/catalogos` · `metricas` `/api/metricas` · `soporte_ai` · `indicadores` · `expedientes` · `casos` · `contratos` · `jurisprudencia` `/api/jurisprudencia` · `normativa` `/api/normativa` · `urcdp` `/api/urcdp` · `ala` `/api/ala` · `contable` `/api/contable` · `tramites_dgr` `/api/tramites-dgr` · `rag` `/api/rag`

## Páginas frontend (13)
`Home`, `Dashboard`, `Operaciones` (modal/sección dentro del layout), `CFO AI` (modal), `Expedientes`, `Contratos` (Notarial), `Casos`, `ALA`, `Contable`, `Jurisprudencia`, `Normativa` (lazy import existe, ruta y sidebar comentadas), `URCDP`, `Indicadores`, `Soporte`, `ColaboradorView`. No hay `Login.jsx` (login es modal sobre `Home`).

## Modelos de BD (21)
`area`, `caso`, `cliente`, `consulta_contable`, `contrato`, `conversacion`, `distribucion`, `doctrina`, `expediente`, `ley_alias`, `norma`, `operacion`, `proveedor`, `resolucion_urcdp`, `scraping_progress`, `sentencia`, `socio`, `telegram_usuario`, `tramite_dgr`, `tramite_dgr_historial`, `usuario`, `verificacion_ala`.

## Migraciones
38 versiones en `backend/alembic/versions/`. Nunca modificar una migración ya aplicada — siempre crear una nueva.

## Tests
924 tests recolectados. Comando:
```bash
cd ~/cfo-inteligente/backend && source venv/bin/activate && \
  python -m pytest tests/ -q -k "not TestStreaming and not test_tasa_respuesta_exitosa" --tb=short
```

## Servidor Atlas (IA local)
- IP Tailscale: `100.71.155.25`
- Ollama: puerto `11434` — modelos `gemma4` (router rápido), `qwen3.6:27b` (generación default)
- vLLM: puerto `8000` — modelo `casperhansen/llama-3.3-70b-instruct-awq` (API key `atlas-vllm-2026`)
- Uso desde backend: `app/services/rag_orchestrator.py` y `app/services/urcdp_rag_service.py`
- Overrides por env: `URCDP_RAG_OLLAMA_URL`, `URCDP_RAG_OLLAMA_API_KEY`

## Comandos
```bash
# Backend
cd ~/cfo-inteligente/backend && source venv/bin/activate && uvicorn app.main:app --reload --port 8002
# Frontend (localhost:5174)
cd ~/cfo-inteligente/frontend && npm run dev
# Build frontend
cd ~/cfo-inteligente/frontend && npm run build
```

## Reglas críticas para agentes
1. **JAMÁS pushear `local-only` (ni worktrees) a `main`.** El motor jurídico no va a producción.
2. **Nunca `git add -A` ni `git add .`** — solo archivos individuales por nombre.
3. **Nunca `git commit` ni `git push` sin orden directa y explícita del usuario.** Reportar el diff y esperar OK.
4. **Tests verdes antes de cualquier commit** que toque backend.
5. **No borrar archivos que no creaste** en la sesión. Si un archivo desconocido aparece, investigar.
6. **No modificar migraciones Alembic existentes.** Crear una nueva.
7. **No leer ni loggear** `.env`, API keys, tokens, passwords.
8. **SQL siempre parametrizado** — nunca f-strings ni concatenación en queries.
9. **Soft delete**: nunca `DELETE FROM`. Siempre `UPDATE SET deleted_at = NOW()`. Filtrar `deleted_at IS NULL`.
10. **Aritmética**: PostgreSQL agrega → Python calcula → Claude narra. Claude nunca suma/resta.
11. **Multi-moneda**: solo `total_pesificado` y `total_dolarizado` son válidos para agregar. Retiros + Distribuciones nunca se cuentan ambos en capital de trabajo.
12. **Commits**: Conventional Commits (`feat:`, `fix:`, `chore:`, `docs:`, `refactor:`).
13. Cuando el orquestador delega: la tarea es **PARA VOS** (el agente). Pegá el resultado **AQUÍ EN EL CHAT**, no en archivos sueltos.

## Corpus jurídico

| Corpus | Tabla | Registros | Embeddings | FTS (GIN tsvector) | RAG |
|---|---|---:|:-:|:-:|:-:|
| Sentencias | `sentencias` | 103.574 | no | sí (`idx_sentencias_texto_completo`) | parcial (via búsqueda) |
| Resoluciones URCDP | `resoluciones_urcdp` | 1.132 | **sí** | verificar | **sí** (`urcdp_rag_service`) |
| Normas | `normas` | 22.130 | no | sí (`normas_articulos`, GIN) | no |
| Doctrina | `doctrina` | 1.061 | no | no | no |
| Aliases jurídicos | `ley_alias` | verificar (tabla no encontrada en BD local actual) | n/a | n/a | n/a |

## Deuda técnica conocida
- `templates_ingresos.py::get_parametric_query` — branch "ingresos de [año]" exige la palabra "mes"; "ingresos de 2024" cae al fallback `_detectar_informe_año`.
- Tests pre-existentes rotos (ignorar / `-k "not ..."`): `test_cfo_streaming_cobertura::test_streaming_retorna_event_stream` (conexión a `cfo_test`), `test_claude_sql_generator::test_business_context_tiene_reglas_criticas`, `test_templates_gastos`/`test_templates_resumen` (falso positivo "deleted_at" matcheando "DELETE"), `test_sql_post_processor::TestConvertirAUsd` (4 tests).
- Página `Normativa` deshabilitada en frontend (ruta + sidebar comentados en `App.jsx` y `Sidebar.jsx`) — el backend `/api/normativa` sí responde.
- Modelo `Doctrina` sin service/endpoint/UI — solo carga de datos.
- Tabla `ley_alias` referenciada por modelo pero no presente en la BD local (verificar consistencia con migraciones).
- Modelo `Doctrina` sin embeddings ni FTS — búsqueda actual sería secuencial.

## Convenciones
- Backend: `snake_case` funciones, `UPPERCASE` enums, imports absolutos (`from app.core.database import get_db`). Montos `NUMERIC(15,2)`, TC `NUMERIC(10,4)`. Services reciben `db: Session` primero. Errores: `HTTPException(status_code, detail)`.
- Frontend: `PascalCase` componentes (`.jsx`), `camelCase` hooks (`.js`). Tailwind utility-first con tokens en `index.css`. Data fetching vía hooks + `axiosClient`. Streaming SSE usa `fetch` nativo.
- Skills en `.claude/skills/` tienen prioridad si entran en conflicto con este archivo.

## Cómo trabajamos
- Un arquitecto humano orquesta, los agentes ejecutan. Una tarea a la vez, aprobación explícita antes de avanzar. 95% investigación, 5% ejecución. Verificar antes de cambiar.
