# ESPECIFICACIÓN DE REQUISITOS DE SOFTWARE (ERS)
## A11y Agent — Plataforma de Auditoría Digital y Accesibilidad Web & Móvil
**Norma de Referencia:** IEEE Std 830-1998 (Práctica recomendada para ERS)  
**Estándares de Accesibilidad & Seguridad:** W3C WCAG 2.0 / 2.1 / 2.2 (Niveles A, AA, AAA), EN 301 549 (V3.2.1), OWASP ASVS 4.0 Nivel 2  
**Versión del Sistema:** v1.2.5  
**Fecha de Emisión:** 27 de noviembre de 2026  
**Autor:** Samuel Camacho Aguirre & Equipo de Ingeniería A11y  
**Estado:** Certificado para Pase a Producción  

---

## 1. INTRODUCCIÓN

### 1.1 Propósito
El presente documento define formalmente los requisitos funcionales, requisitos de seguridad perimetral, requisitos no funcionales y atributos de calidad de la plataforma **A11y Agent v1.2.5**, conforme a los lineamientos internacionales de la norma **IEEE 830-1998**. Este documento sirve como base contractual y técnica para el aseguramiento de la calidad (QA), desarrollo y certificación regulatoria en entornos web y móviles.

### 1.2 Alcance del Sistema
**A11y Agent** es un ecosistema integral de auditoría, remediación y certificación de accesibilidad digital que evalúa de forma determinista y sin falsos positivos el cumplimiento de interfaces web y aplicaciones móviles nativas Android frente a los 4 Principios del W3C (Perceptible, Operable, Comprensible y Robusto) y el estándar europeo de compras públicas EN 301 549.

**Capacidades Principales:**
* **Auditoría Multi-Nivel por URL:** Arquitectura en cascada con 4 capas de tolerancia a fallos: Nivel 1 (Headless Playwright Chromium), Nivel 2 (Multi-Proxy anti-bot con Jina Reader, AllOrigins y CodeTabs), Nivel 3 (Inyección directa de código HTML) y Nivel 4 (Bookmarklet ejecutable en entornos con sesión/login).
* **Auditoría de Apps Móviles Android (.APK):** Descompilación e inspección client-side mediante JSZip de manifests XML, evaluación de jerarquías de vista, áreas de toque (mínimo 48x48 dp) y contraste de color.
* **Modelo TAW & Deduplicación:** Desglose estricto en Problemas (bloqueos automáticos comprobados), Advertencias (evaluación asistida) y No Verificados (pruebas manuales requeridas), eliminando afirmaciones engañosas de puntuaciones externas.
* **Remediación Interactiva de Código:** Comparador de código "Antes / Después" con botón de copiado de corrección para desarrolladores.
* **Publicación Descentralizada de Informes:** Generación de informes inmutables en HTML, JSON y PDF con almacenamiento y visualización estática en GitHub Pages.

### 1.3 Definiciones, Acrónimos y Abreviaturas
* **A11y:** Numerónimo de *Accessibility* (Accesibilidad: 11 letras entre la 'A' y la 'y').
* **WCAG:** *Web Content Accessibility Guidelines* (Pautas de Accesibilidad para el Contenido Web del W3C).
* **EN 301 549:** Estándar europeo de requisitos de accesibilidad para productos y servicios TIC en contratación pública.
* **axe-core:** Motor de reglas deterministas formalmente avalado por W3C para análisis de accesibilidad en el DOM.
* **SSRF:** *Server-Side Request Forgery* (Falsificación de Peticiones del Lado del Servidor).
* **CORS / SOP:** *Cross-Origin Resource Sharing* / *Same-Origin Policy* (Mecanismos de aislamiento del navegador).
* **SRI:** *Subresource Integrity* (Mecanismo de validación criptográfica sha384 de recursos externos).
* **WAI-ARIA:** *Accessible Rich Internet Applications Suite*.

---

## 2. DESCRIPCIÓN GENERAL

### 2.1 Perspectiva del Producto
A11y Agent opera como una arquitectura híbrida de alta disponibilidad compuesta por:
1. **Frontend Descentralizado (GitHub Pages):** Aplicación de página única (SPA) sin estado, completamente operable en el navegador mediante el motor client-side `axe-core 4.9.1` y la biblioteca de descompilación `JSZip 3.10.1`, con hashes de integridad SRI.
2. **Backend Opcional en la Nube (API Render / Playwright):** Servicio REST en contenedor Docker con Chromium headless real para renderizado dinámico de SPAs complejas, cálculo exacto de estilos computados y resolución de cookies.
3. **Portal Estático de Reportes:** Catálogo persistente de auditorías históricas publicadas bajo `/portal.html` y `/reports/`.

```mermaid
flowchart TD
    User["Auditor / Desarrollador Web"] --> Frontend["Frontend SPA A11y Agent (GitHub Pages)"]
    Frontend --> InputSelect{"Tipo de Entrada"}
    InputSelect -- "URL Pública" --> ProxyCascade{"Cascada Anti-Bloqueos"}
    ProxyCascade -- "Modo Cloud" --> RenderAPI["Render API (Playwright Headless)"]
    ProxyCascade -- "Modo Cliente" --> MultiProxy["Multi-Proxy CORS (Jina / AllOrigins)"]
    InputSelect -- "Código HTML Local" --> IframeSandbox["Sandbox Seguro (allow-scripts allow-same-origin)"]
    InputSelect -- "Archivo .APK" --> Decompiler["Descompilador JSZip (XML / Drawables)"]
    InputSelect -- "Intranet / Login" --> Bookmarklet["Bookmarklet de 1 Clic (axe-core in situ)"]
    
    RenderAPI --> AxeCore["Motor Determinista axe-core"]
    MultiProxy --> AxeCore
    IframeSandbox --> AxeCore
    Decompiler --> AndroidRules["Reglas EN 301 549"]
    Bookmarklet --> AxeCore
    
    AxeCore --> Engine["Motor de Puntuación & Deduplicación"]
    AndroidRules --> Engine
    Engine --> Dashboard["Dashboard Interactivo TAW + Remediación"]
    Dashboard --> Export["Exportación HTML / JSON / PDF / GitHub Portal"]
```

### 2.2 Roles de Usuario
* **Auditor de Accesibilidad (AUD):** Profesional de calidad o consultor que analiza sitios web institucionales, compara contra normativas y exporta certificaciones técnicas.
* **Desarrollador de Software (DEV):** Ingeniero frontend o móvil que utiliza el modo de código directo o APK para depurar fallas de accesibilidad y aplicar remediación guiada.
* **Usuario Final con Discapacidad (DIS):** Persona que utiliza la interfaz del agente configurando alto contraste, fuentes de lectura amplia, ampliación tipográfica o navegando exclusivamente con teclado y lector de pantalla (NVDA, JAWS, VoiceOver).
* **Administrador de Plataforma (ADM):** Responsable de la integración continua, monitoreo de despliegues y configuración de la API backend en la nube.

---

## 3. REQUISITOS ESPECÍFICOS

### 3.1 Requisitos Funcionales por Módulo

| Identificador | Módulo | Nombre del Requisito | Prioridad | Criterios de Aceptación (CA) |
| :--- | :--- | :--- | :--- | :--- |
| **RF-WEB-01** | Auditoría Web | Normalización y Validación de URLs | Alta | **CA1:** Acepta dominios sin protocolo autocompletando `https://`.<br>**CA2:** Valida dominios internacionalizados (IDN con tildes y eñes) convirtiéndolos a formato Punycode.<br>**CA3:** Limpia espacios en blanco accidentales al inicio y fin.<br>**CA4:** Detecta extensiones no HTML (.pdf, .zip, .png) mostrando asesoría educativa sobre la norma PDF/UA en lugar de fallar silenciosamente. |
| **RF-WEB-02** | Auditoría Web | Cascada Multi-Nivel Anti-Bloqueos (CORS) | Alta | **CA1:** Ejecuta Nivel 1 (API Headless Cloud) si el backend está configurado y responde en menos de 10s.<br>**CA2:** Si el backend no está disponible, conmuta a Nivel 2 consumiendo proxies CORS de alta disponibilidad con rotación (Jina Reader, AllOrigins, CodeTabs).<br>**CA3:** Implementa `AbortController` con timeout de 12 segundos por proxy.<br>**CA4:** Si todos los proxies fallan por bloqueo WAF estricto (Cloudflare/Akamai), despliega banner orientando al usuario hacia el Nivel 3 (Código HTML) o Nivel 4 (Bookmarklet). |
| **RF-WEB-03** | Auditoría Web | Aislamiento en Sandbox de Iframe | Crítica | **CA1:** La inyección del DOM para análisis se realiza exclusivamente en un elemento `<iframe>` con atributos `sandbox="allow-scripts allow-same-origin allow-forms"`.<br>**CA2:** El iframe se mantiene fuera de la vista visual del usuario para evitar interferencias visuales mientras axe-core ejecuta la evaluación.<br>**CA3:** La creación dinámica del iframe asigna los permisos de sandbox antes de adjuntarlo al DOM. |
| **RF-COD-01** | Código Directo | Auditoría de Fragmentos y Plantillas HTML | Alta | **CA1:** Permite pegar fragmentos de código HTML en un editor con resaltado o cargar archivos locales `.html`.<br>**CA2:** Incluye botón de demostración ("Cargar HTML de Ejemplo") con barreras representativas de los 4 principios WCAG.<br>**CA3:** Procesa el análisis de forma instantánea y local en el cliente sin transferir código a servidores externos. |
| **RF-APK-01** | Auditoría Móvil | Descompilación e Inspección de APK Android | Alta | **CA1:** Permite la carga mediante Drag & Drop de paquetes `.apk` de hasta 150 MB.<br>**CA2:** Utiliza `JSZip` con verificación SRI para extraer en memoria el `AndroidManifest.xml` y los layouts XML en `res/layout/`.<br>**CA3:** Evalúa el cumplimiento del estándar europeo EN 301 549, verificando: presencia de `android:contentDescription`, uso de `android:importantForAccessibility`, contraste de color y tamaño mínimo de áreas de toque (mínimo 48x48 dp).<br>**CA4:** Si el APK contiene XMLs binarios compilados (AXML), orienta al desarrollador sobre la conversión previa con apktool. |
| **RF-BKM-01** | Bookmarklet | Ejecución In-Situ en Páginas Privadas | Media | **CA1:** Proporciona un enlace arrastrable a la barra de marcadores del navegador conteniendo el script minificado de ejecución.<br>**CA2:** Al ejecutarse en una pestaña activa con sesión iniciada, intranet o CAPTCHA, inyecta `axe-core` y genera el panel modal con el reporte completo dentro de la misma página sin violar credenciales de acceso. |
| **RF-REP-01** | Reportes & TAW | Deduplicación y Modelo de Puntuación TAW | Alta | **CA1:** Agrupa los hallazgos por Criterio de Éxito de la WCAG (1.1.1, 1.4.3, 2.1.1, etc.) y selector CSS, eliminando duplicados idénticos.<br>**CA2:** Clasifica los hallazgos en tres categorías inequívocas: **Problemas** (fallas comprobadas), **Advertencias** (aspectos que requieren juicio humano) y **No Verificados**.<br>**CA3:** Calcula la puntuación heurística de 0 a 100 basada en pesos de impacto (Crítico: -15, Alto: -10, Medio: -5, Bajo: -2).<br>**CA4:** No utiliza denominaciones engañosas de certificación oficial de TAW o W3C. |
| **RF-REP-02** | Reportes & TAW | Remediación Guiada de Código | Alta | **CA1:** Muestra el fragmento de código HTML defectuoso (Antes) y el bloque corregido accesible (Después).<br>**CA2:** Proporciona un botón interactivo de un clic para copiar el código corregido al portapapeles.<br>**CA3:** Identifica la técnica oficial de suficiencia o falla del W3C asociada (ej. H37, G18, ARIA5). |
| **RF-EXP-01** | Exportación | Generación de Informes Inmutables | Alta | **CA1:** Permite la descarga instantánea del reporte completo en formato **JSON** estructurado.<br>**CA2:** Permite la descarga del informe autónomo en **HTML** con estilos embebidos listos para auditorías impresas o visualización offline.<br>**CA3:** Exporta a **PDF** de alta fidelidad manteniendo la estructura formal y logotipos institucionales. |
| **RF-EXP-02** | Exportación | Catálogo Público de Auditorías | Media | **CA1:** Mantiene un índice consolidado `reports.json` con metadatos de auditorías ejecutadas.<br>**CA2:** Dispone de un portal público interactivo (`portal.html`) con buscador y filtros por puntuación y fecha. |
| **RF-A11Y-01**| Accesibilidad | Barra de Ajustes Rápidos A11y | Crítica | **CA1:** Botón de **Alto Contraste** que conmuta la interfaz a fondo negro absoluto (`#000000`) y elementos activos en amarillo/blanco con ratio superior a 15:1.<br>**CA2:** Botones de escalado tipográfico **A+ / A-** (niveles 1.15rem y 1.3rem) garantizando ausencia de solapamientos o desbordes (WCAG 1.4.4).<br>**CA3:** Modo de **Lectura Amplia** que optimiza el interlineado y separación de caracteres para personas con dislexia.<br>**CA4:** Modo de **Reducción de Movimiento** que cancela animaciones y transiciones CSS conforme a WCAG 2.3.3.<br>**CA5:** Persistencia automática de las preferencias en el `localStorage` del navegador. |
| **RF-A11Y-02**| Accesibilidad | Anunciador Dinámico ARIA para Lectores de Pantalla | Alta | **CA1:** Dispone de una región viva dedicada `<div id="a11y-live-announcer" class="sr-only" aria-live="polite" aria-atomic="true">`.<br>**CA2:** Emite mensajes audibles al cambiar de pestaña, cargar ejemplos, iniciar análisis, conmutar proxies y finalizar la auditoría con puntaje y número de fallos. |
| **RF-A11Y-03**| Accesibilidad | Navegación Integral por Teclado y Atajos | Alta | **CA1:** Enlace de salto al contenido principal (`.skip-link`) visible al recibir el foco.<br>**CA2:** Anillo de enfoque `:focus-visible` de 3px con desplazamiento de 3px y contraste superior a 3:1 (WCAG 2.2 Criterio 2.4.11 / 2.4.13).<br>**CA3:** Atajos globales de teclado activos: `Alt + 1` (Web), `Alt + 2` (HTML), `Alt + 3` (APK), `Alt + 4` (Bookmarklet), `Alt + A` (Ejecutar auditoría), `Escape` (Cerrar / Restablecer foco). |

---

### 3.2 Requisitos de Seguridad (Segmento No Funcional & Protección Perimetral)

| Identificador | Dominio | Requisito de Seguridad | Criterio de Verificación / Mitigación |
| :--- | :--- | :--- | :--- |
| **RS-SEC-01** | Red & SSRF | Prevención Estricta de Falsificación de Peticiones (SSRF) | **Mitigación:** El backend y el normalizador bloquean categóricamente cualquier intento de auditar direcciones privadas, rangos RFC 1918 (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`), direcciones loopback (`127.0.0.1`, `localhost`), enlaces locales (`169.254.0.0/16`) o metadatos de proveedores cloud (`169.254.169.254`). Se rechaza cualquier esquema no seguro (`file://`, `ftp://`, `gopher://`). |
| **RS-SEC-02** | XSS / Inyección | Aislamiento de Código de Terceros mediante Sandbox de Iframe | **Mitigación:** Ningún HTML de terceros se evalúa en el contexto del documento principal. Todo código inspeccionado se carga dentro de un `<iframe>` aislado con `sandbox="allow-scripts allow-same-origin allow-forms"`. Se prohíbe el permiso `allow-top-navigation`, impidiendo que scripts maliciosos de páginas auditadas redirijan o secuestren la ventana del auditor. |
| **RS-SEC-03** | Integridad | Verificación Criptográfica Subresource Integrity (SRI) | **Mitigación:** Todas las bibliotecas externas cargadas por CDN (`axe-core`, `jszip`) cuentan obligatoriamente con atributos `integrity="sha384-..."` y `crossorigin="anonymous"`. Si un CDN es comprometido, el navegador bloquea la ejecución del script. |
| **RS-SEC-04** | Transporte | Forzado de Canal Seguro HTTPS y Cabeceras HSTS | **Mitigación:** Toda comunicación entre el usuario, GitHub Pages y el backend de Render se canaliza bajo TLS 1.3 con certificados gestionados y cabecera `Strict-Transport-Security: max-age=31556952; includeSubDomains`. |
| **RS-SEC-05** | Privacidad | Privacidad por Diseño (Zero Data Retention de Credenciales) | **Mitigación:** El agente no almacena contraseñas, tokens de sesión ni cookies en ningún almacenamiento persistente del servidor. El bookmarklet se ejecuta exclusivamente en la memoria volátil del navegador del usuario. |
| **RS-SEC-06** | Enlaces | Protección Anti-Reverse Tabnabbing (`rel="noopener"`) | **Mitigación:** Todos los enlaces que abren nuevas pestañas (`target="_blank"`) contienen obligatoriamente el atributo `rel="noopener noreferrer"`, neutralizando ataques de manipulación del objeto `window.opener`. |

---

### 3.3 Requisitos No Funcionales (RNF)

| Identificador | Categoría | Requisito No Funcional | Métrica Verificable |
| :--- | :--- | :--- | :--- |
| **RNF-01** | Accesibilidad | Conformidad WCAG 2.2 Nivel AA / AAA | Cero violaciones detectadas por axe-core en la propia interfaz de A11y Agent. Ratio de contraste de texto normal ≥ 7:1 en temas oscuro y alto contraste (Nivel AAA). |
| **RNF-02** | Rendimiento | Tiempo de Respuesta y Ejecución de Auditoría | Análisis client-side de páginas de hasta 2 MB en menos de 2.5 segundos. Análisis de APK de 50 MB en menos de 4.0 segundos en navegadores modernos. |
| **RNF-03** | Portabilidad | Compatibilidad Multi-Plataforma y Navegadores | Operatividad certificada en Google Chrome (v110+), Mozilla Firefox (v115+), Apple Safari (v16+) y Microsoft Edge (v110+). |
| **RNF-04** | Usabilidad Móvil | Diseño Adaptativo Mobile-First | Área táctil mínima de 44x44 px en todos los botones y pestañas (WCAG 2.5.8). Sin desbordamiento horizontal en pantallas desde 360 px de ancho. |
| **RNF-05** | Disponibilidad | Operación Descentralizada Estática | Disponibilidad del frontend del 99.9% alojado sobre infraestructura distribuida de GitHub Pages con soporte de caché HTTP. |
| **RNF-06** | Mantenibilidad | Paridad de Entornos y Cobertura de Pruebas | Suite de pruebas automatizadas con pytest y Playwright con tasa de aprobación del 100% sobre componentes de seguridad, analizadores y paridad de producción. |

---

## 4. MATRIZ DE TRAZABILIDAD (REQUISITOS VS CASOS DE PRUEBA)

| Requisito ERS | Tipo | Módulo | Caso de Prueba Automatizado | Estado |
| :--- | :--- | :--- | :--- | :--- |
| **RF-WEB-01** | Funcional | URL Web | `test_validate_url_security_schemes` / `test_html_content_validation` | **Aprobado (100%)** |
| **RF-WEB-02** | Funcional | URL Web | `test_cors_fallback_proxies_pipeline` | **Aprobado (100%)** |
| **RF-WEB-03** | Funcional / Seguridad | Sandbox | `test_iframe_sandbox_permissions_in_html` / `test_dynamic_iframe_creation` | **Aprobado (100%)** |
| **RF-COD-01** | Funcional | Código HTML | `test_axe_core_execution_with_onload_and_srcdoc` | **Aprobado (100%)** |
| **RF-APK-01** | Funcional | Móvil APK | `test_phase7_public_reports_and_apk.py` | **Aprobado (100%)** |
| **RF-REP-01** | Funcional | Modelo TAW | `test_phase4_scoring_and_reporters.py` | **Aprobado (100%)** |
| **RF-EXP-01** | Funcional | Exportación | `test_exporters` (JSON / HTML) | **Aprobado (100%)** |
| **RF-EXP-02** | Funcional | Portal | `test_publish_report_to_docs_creates_files` | **Aprobado (100%)** |
| **RF-A11Y-01**| Accesibilidad | Toolbar A11y | `test_tabs_wai_aria_accessibility_pattern` | **Aprobado (100%)** |
| **RS-SEC-01** | Seguridad | SSRF | `test_ip_filtering` / `test_validate_url_security_localhost_blocked` | **Aprobado (100%)** |
| **RS-SEC-03** | Seguridad | Integridad | `test_subresource_integrity_and_config_in_html` | **Aprobado (100%)** |
| **RS-SEC-06** | Seguridad | Enlaces | `test_external_links_have_rel_noopener` | **Aprobado (100%)** |
