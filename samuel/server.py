from __future__ import annotations

import ipaddress
import json
import logging
import os
from collections.abc import Callable
from html import escape as escape_html
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import TYPE_CHECKING, Any, Literal, cast
from urllib.parse import unquote, urlsplit

from samuel import __build_info__
from samuel.adapters.api.auth import APIKeyAuth, AuthRuntimeConfig, DashboardAuth
from samuel.adapters.api.dashboard_handoff import DashboardHandoff
from samuel.adapters.api.rest import RestAPI
from samuel.adapters.api.webhooks import WebhookIngressAdapter
from samuel.adapters.auth.local import LocalIdentityService
from samuel.core.bus import Bus
from samuel.core.config import dashboard_access
from samuel.core.identity import (
    READ_DIAGNOSTICS,
    RUN_OPERATIONS,
    WRITE_CONFIGURATION,
    AuthenticatedActor,
    IdentityError,
)
from samuel.core.permission_diagnostics import (
    PermissionActor,
    PermissionDiagnostic,
    PermissionOperation,
    PermissionOutcome,
)
from samuel.core.ports import IVersionControl
from samuel.core.state import StateStoreError
from samuel.core.webhook_diagnostics import build_webhook_report
from samuel.slices.dashboard.handler import DashboardHandler
from samuel.slices.setup.handler import SetupHandler
from samuel.webhook_probe import read_webhook_configuration

if TYPE_CHECKING:
    from samuel.adapters.gitea.adapter import GiteaAdapter
    from samuel.adapters.github.adapter import GitHubAdapter

log = logging.getLogger(__name__)

_PRODUCT_VERSION_MARKER = "__SAMUEL_PRODUCT_VERSION__"

DASHBOARD_HTML = """\
<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>S.A.M.U.E.L. Dashboard</title>
<script>try{document.documentElement.dataset.theme=localStorage.getItem('samuel-theme')||'dark';}catch(e){document.documentElement.dataset.theme='dark';}</script>
<style>
*{margin:0;padding:0;box-sizing:border-box}
:root{color-scheme:dark;--page:#0f172a;--surface:#1e293b;--surface-strong:#020617;--text:#e2e8f0;--muted:#94a3b8;--faint:#99a9c1;--border:#334155;--border-hover:#475569;--accent:#38bdf8;--ok:#4ade80;--warn:#fcd34d;--err:#fca5a5;--ok-bg:#064e3b;--warn-bg:#532e0b;--err-bg:#641f27;--info-bg:#173755}
html[data-theme="light"]{color-scheme:light;--page:#f1f5f9;--surface:#ffffff;--surface-strong:#e2e8f0;--text:#0f172a;--muted:#475569;--faint:#52647a;--border:#cbd5e1;--border-hover:#94a3b8;--accent:#0369a1;--ok:#166534;--warn:#854d0e;--err:#b91c1c;--ok-bg:#dcfce7;--warn-bg:#fef3c7;--err-bg:#fee2e2;--info-bg:#e0f2fe}
body{font-family:system-ui,-apple-system,sans-serif;background:var(--page);color:var(--text);padding:1.5rem;max-width:1200px;margin:0 auto;transition:background .2s,color .2s}
header{display:flex;justify-content:space-between;align-items:center;margin-bottom:1rem;flex-wrap:wrap;gap:.5rem}
header h1{font-size:1.5rem;color:var(--accent)}
header h1 span{font-size:.75rem;color:var(--faint);font-weight:400;margin-left:.5rem}
.meta{font-size:.75rem;color:var(--faint);text-align:right}
.countdown{font-size:.7rem;color:var(--faint)}
.tabs{display:flex;gap:2px;margin-bottom:1rem;border-bottom:2px solid var(--border);overflow-x:auto}
.tab{background:transparent;color:var(--muted);border:none;padding:.75rem 1.25rem;cursor:pointer;font-size:.875rem;border-bottom:2px solid transparent;margin-bottom:-2px;white-space:nowrap}
.tab.active{color:var(--accent);border-bottom-color:var(--accent)}
.tab:hover{color:var(--text)}
.tab-content{display:none}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(200px,1fr));gap:1rem;margin-bottom:1.5rem}
.card{background:var(--surface);border-radius:8px;padding:1rem;border:1px solid var(--border);transition:border-color .2s}
.card:hover{border-color:var(--border-hover)}
.card h3{font-size:.7rem;color:var(--muted);margin-bottom:.4rem;text-transform:uppercase;letter-spacing:.05em}
.card .val{font-size:1.4rem;font-weight:700}
.ok{color:var(--ok)}.warn{color:var(--warn)}.err,.error,.finding.fail,[role=alert]{color:var(--err)}
a{color:var(--accent)}
button:not(.tab){background:var(--accent);border:1px solid var(--accent);border-radius:5px;padding:.45rem .8rem;font:inherit;font-size:.85rem;font-weight:600;line-height:1.35;color:var(--page);cursor:pointer;max-width:100%}
button:not(.tab):enabled:hover{filter:brightness(.93)}
button:not(.tab):disabled,input:disabled,textarea:disabled,select:disabled{background:var(--page);border-color:var(--border-hover);color:var(--muted);opacity:1;cursor:not-allowed}
:focus-visible,.toggle input:focus-visible+.slider{outline:2px solid var(--accent);outline-offset:3px}
.toggle{flex-shrink:0}.toggle input:enabled+.slider{cursor:pointer}
.toggle input:disabled+.slider{cursor:not-allowed;opacity:.65}
.toggle input:checked+.slider{background:var(--accent)}
.section,.card,.tab-content{min-width:0;overflow-wrap:anywhere}
.section,.tab-content{overflow-x:auto}
.section>summary h2{display:inline}
.section>summary::marker{color:var(--accent)}
details.section[open]>summary{margin-bottom:.75rem}
summary{cursor:pointer}
#tab-settings .section>p,#set-config-mode p,.access-note{font-size:.85rem;line-height:1.5;margin:.4rem 0 .65rem}
.access-note{color:var(--muted)}
.access-note:empty{display:none}
#tab-settings label{line-height:1.5}
#tab-settings .flag-row{gap:.65rem}
#tab-settings button,#set-documentation-extension input[type=checkbox]{justify-self:start}
#tab-settings input:not([type=checkbox]),#tab-settings select{min-width:0;max-width:100%}
#toast{border:1px solid currentColor}
@media(max-width:600px){
 #tab-settings [style*="grid-template-columns"]{grid-template-columns:minmax(0,1fr)!important}
 .section{padding:.8rem}
 .section button:not(.tab){margin-block:.15rem}
}
.section{background:var(--surface);border-radius:8px;padding:1rem;border:1px solid var(--border);margin-bottom:1rem}
.section h2{font-size:1.05rem;color:var(--text);margin-bottom:.75rem}
.health-row{display:flex;justify-content:space-between;padding:.4rem 0;border-bottom:1px solid var(--border);font-size:.85rem}
.health-row:last-child{border-bottom:none}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:.4rem;vertical-align:middle}
.dot.g{background:var(--ok)}.dot.r{background:var(--err)}
table{width:100%;border-collapse:collapse}
th,td{text-align:left;padding:.5rem .75rem;border-bottom:1px solid var(--border)}
th{color:var(--muted);font-size:.7rem;text-transform:uppercase}
td{font-size:.85rem}
.badge{display:inline-block;padding:.125rem .5rem;border-radius:9999px;font-size:.75rem;font-weight:600}
.badge-ok,.badge-passed,.badge-done,.badge-success,#toast.ok{background:var(--ok-bg);color:var(--ok)}
.badge-warn,.badge-blocked,.badge-pending,#toast.warn{background:var(--warn-bg);color:var(--warn)}
.badge-err,.badge-failed,.badge-error,.badge-eval_failed,.badge-aborted,#toast.err{background:var(--err-bg);color:var(--err)}
.badge-info,.badge-ready,.badge-planned,.badge-implemented,.badge-pr_created,.badge-approved,#toast.info{background:var(--info-bg);color:var(--accent)}
.filter-bar{display:flex;gap:.5rem;margin-bottom:1rem;flex-wrap:wrap}
.filter-bar select,.filter-bar input,input,select,textarea{background:var(--surface);color:var(--text);border:1px solid var(--border-hover);padding:.5rem;border-radius:4px;font-size:.8rem}
.filter-bar input{flex:1;min-width:150px}
.warn-item{background:var(--warn-bg);border:1px solid var(--warn);color:var(--warn);border-radius:6px;padding:.75rem;margin-bottom:.5rem;font-size:.85rem}
.warn-item:last-child{margin-bottom:0}
.toggle{position:relative;display:inline-block;width:40px;height:22px;vertical-align:middle}
.toggle input{opacity:0;width:0;height:0}
.toggle .slider{position:absolute;cursor:default;inset:0;background:#475569;border-radius:11px;transition:.2s}
.toggle .slider::before{content:'';position:absolute;height:16px;width:16px;left:3px;bottom:3px;background:#e2e8f0;border-radius:50%;transition:.2s}
.toggle input:checked+.slider::before{transform:translateX(18px)}
.flag-row{display:flex;justify-content:space-between;align-items:center;padding:.6rem 0;border-bottom:1px solid var(--border);font-size:.85rem}
.flag-row:last-child{border-bottom:none}
.setup-form{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:.75rem}
.setup-form .setup-row{grid-column:1/-1}.setup-form small{font-size:.75rem}.setup-form .accounts{max-width:32rem;display:grid;gap:.65rem}.setup-form input[type=checkbox]{width:auto}
.setup-options{min-width:0;border-top:1px solid var(--border);padding-top:.65rem}
.setup-options>summary{font-weight:600}
.setup-options>summary::marker{color:var(--accent)}
.setup-options>label,.setup-options>.setup-form{margin-top:.75rem}
#setup-project-options>label{padding-top:.75rem;border-top:1px solid var(--border)}
#setup-project-options>label>strong{font-size:.9rem;color:var(--text)}
#setup-project-options>details,#setup-manual-labels{margin-top:.45rem}
.setup-provider{border:0;border-bottom:1px solid var(--border);padding:.65rem 0;min-width:0}
.setup-provider .setup-form{align-items:end;grid-template-columns:repeat(2,minmax(0,1fr)) auto}
.setup-provider [role=status]:empty{display:none}
#setup-add-provider{margin-top:.75rem}
@media(max-width:720px){.setup-provider .setup-form{grid-template-columns:1fr}}
#setup-completion{min-width:0}
#setup-intro{line-height:1.55;max-width:80ch;margin-bottom:.75rem}
#tab-setup details,#tab-setup summary,#tab-selfcheck summary{line-height:1.55}
#tab-setup summary,#tab-selfcheck summary{cursor:pointer}
#setup-fields [role="status"]:not(:empty),#diagnostic-action:not(:empty){margin:.5rem 0;font-size:.9rem}
#setup-fields .setup-note{max-width:76ch;margin:.45rem 0}
#setup-ci-diff{overflow:auto;max-width:100%;font-size:.8rem;margin:.5rem 0}
#doctor-report{display:grid;gap:.45rem;margin:.7rem 0 1rem}
#doctor-report .finding{padding:.65rem .9rem;border-left:3px solid var(--border-hover);background:var(--page)}
#doctor-report .finding.fail{border-color:var(--err)}
#doctor-report .finding.ok{border-color:var(--ok)}
#doctor-report .finding.warn{border-color:var(--warn)}
#doctor-report small{color:var(--muted)}
.tabs{flex-wrap:wrap}
@media(max-width:720px){body{padding:.75rem}.tab{padding:.45rem .7rem}.setup-form{grid-template-columns:1fr}}
#setup-navigation[hidden],#settings-open-setup[hidden],#settings-setup-hint[hidden],#tab-setup [hidden]{display:none!important}
.setup-form label{display:flex;flex-direction:column;gap:.25rem;color:var(--muted);font-size:.78rem}
.setup-form input,.setup-form select{width:100%}
.setup-note{font-size:.8rem;color:var(--muted);line-height:1.45;margin-bottom:.75rem}
.empty{color:var(--faint);font-style:italic;padding:1rem;text-align:center}
.auth-overlay{position:fixed;inset:0;background:rgba(2,6,23,.78);display:none;align-items:center;justify-content:center;padding:1rem;z-index:1100}
.auth-dialog{width:min(460px,100%);background:var(--surface);color:var(--text);border:1px solid var(--border-hover);border-radius:8px;padding:1rem;box-shadow:0 20px 50px rgba(0,0,0,.45)}
.auth-dialog h2{font-size:1rem;margin-bottom:.6rem}.auth-dialog p{font-size:.8rem;color:var(--muted);line-height:1.45;margin-bottom:.65rem}.auth-dialog input{width:100%;margin-bottom:.45rem}.auth-actions{display:flex;justify-content:flex-end;gap:.45rem;margin-top:.7rem}.auth-feedback{min-height:1.2rem;font-size:.78rem;color:var(--muted)}
@media(max-width:600px){header{flex-direction:column;align-items:flex-start}.meta{text-align:left}.grid{grid-template-columns:1fr 1fr}}
</style>
</head>
<body>
<header>
 <h1>S.A.M.U.E.L.<span id="product-version">__SAMUEL_PRODUCT_VERSION__</span><span id="build-revision"></span></h1>
 <div class="meta">
  <div>Letztes Update: <span id="last-refresh" data-timezone="UTC">-</span>
   <button id="auto-refresh-btn" onclick="toggleAutoRefresh()" style="margin-left:.5rem">auto-refresh: on</button>
   <button id="theme-toggle" class="theme-toggle" onclick="toggleTheme()" aria-label="Farbschema wechseln">Hell</button>
   <span id="auth-role"></span> <button id="auth-logout" class="theme-toggle" onclick="logoutIdentity()" style="display:none">Abmelden</button>
  </div>
  <div class="countdown">Naechstes Update in <span id="countdown">10</span>s</div>
 </div>
</header>
<div id="toast" role="status" style="position:fixed;top:1rem;right:1rem;padding:.75rem 1rem;border-radius:6px;font-size:.85rem;display:none;z-index:1000;max-width:400px"></div>
<div id="auth-overlay" class="auth-overlay">
 <div class="auth-dialog" role="dialog" aria-modal="true" aria-labelledby="auth-title" aria-describedby="auth-help">
  <h2 id="auth-title">Dashboard-Anmeldung</h2>
  <p id="auth-help">Zugriffsmodus wird geladen.</p>
  <label id="auth-user-label" for="auth-user" style="display:none;font-size:.8rem">Benutzername</label>
  <input id="auth-user" type="text" autocomplete="username" spellcheck="false" style="display:none">
  <label id="auth-key-label" for="auth-key" style="font-size:.8rem">SAMUEL_API_KEY</label>
  <input id="auth-key" type="password" autocomplete="current-password" spellcheck="false" onkeydown="if(event.key==='Enter')submitApiKey()">
  <div id="auth-feedback" class="auth-feedback" role="status" aria-live="polite"></div>
  <div class="auth-actions"><button type="button" onclick="cancelApiKey()">Abbrechen</button><button id="auth-submit" type="button" onclick="submitApiKey()">Anmelden</button></div>
 </div>
</div>
<nav class="tabs">
 <button class="tab active" onclick="showTab('status')">Status</button>
 <button class="tab" onclick="showTab('llm')">LLM &amp; Kosten</button>
 <button class="tab" onclick="showTab('quality')">LLM Quality</button>
 <button class="tab" onclick="showTab('activity')">Activity</button>
 <button class="tab" onclick="showTab('workflow')">Workflow</button>
 <button class="tab" onclick="showTab('problems')">Probleme</button>
 <button class="tab" onclick="showTab('report')">Fehlerbericht</button>
 <button class="tab" onclick="showTab('logs')">Logs</button>
 <button class="tab" onclick="showTab('security')">Security</button>
 <button class="tab" onclick="showTab('compliance')">Compliance</button>
 <button id="setup-navigation" hidden class="tab" onclick="showTab('setup')">Einrichtung</button>
 <button class="tab" onclick="showTab('settings')">Settings</button>
 <button class="tab" onclick="showTab('selfcheck')">Diagnose</button>
</nav>

<!-- TAB: STATUS -->
<div class="tab-content" id="tab-status">
 <p id="s-access-note" role="status" hidden></p>
 <div id="s-status-content">
 <div class="grid">
  <div class="card"><h3>Betrieb</h3><div class="val" id="s-mode">-</div></div>
  <div class="card"><h3>SCM</h3><div class="val" id="s-scm">-</div></div>
  <div class="card"><h3>Dienstzustand</h3><div class="val" id="s-health">-</div></div>
  <div class="card"><h3>LLM</h3><div class="val" id="s-llm">-</div></div>
  <div class="card" title="Issues whose latest run passed after at least one previous failure"><h3>Recovered Issues</h3><div class="val" id="s-recovered">-</div></div>
 </div>
 <div id="status-next" class="section"></div>
 <div class="section"><h2>Automatische Verarbeitung</h2><p id="watch-status"></p><button id="watch-toggle" hidden></button></div>
 <details class="section"><summary>Befehle auf dem Host</summary>
 <p><code>samuel --help</code> · Hilfe zu allen Befehlen</p><p><code>samuel doctor</code> · Projekt prüfen</p>
 <p><code>samuel run 42</code> · Issue 42 einmal starten</p><p><code>samuel watch --once</code> · Markierte Issues einmal scannen und bearbeiten</p>
 <p><code>samuel state status --read-only --json</code> · Zustand der SQLite-Datenbank lesen</p></details>
 <div class="section"><h2>System-Tiles</h2><div class="grid" id="s-tiles" style="grid-template-columns:repeat(auto-fill,minmax(180px,1fr));gap:.5rem"></div></div>
 <div class="section"><h2>Health-Checks</h2><div id="s-health-details">-</div></div>
 <div class="section"><h2>Audit-Schreibpfad</h2><div id="s-audit-writer">-</div></div>
 <div class="section"><h2>Retention</h2><div id="s-retention">-</div></div>
 <div class="section"><h2>Activity (Commands / Events)</h2>
  <table><thead><tr><th>Command/Event</th><th>Count</th><th>Errors</th><th>Avg ms</th></tr></thead>
  <tbody id="s-activity"></tbody></table>
 </div>
 <div class="section"><h2>Score-History (letzte 15 Evals)</h2>
  <table><thead><tr><th>Zeit</th><th>Issue</th><th>Beobachtung</th><th>Legacy-Baseline</th><th>Status</th><th>Hinweis</th></tr></thead>
  <tbody id="s-score-history"></tbody></table>
 </div>
 <div class="section"><h2>Runtime-Anomalien (24h, warn/error)</h2>
  <table><thead><tr><th>Zeit</th><th>Level</th><th>Event</th><th>Issue</th><th>Message</th></tr></thead>
  <tbody id="s-anomalies"></tbody></table>
 </div>
 </div>
</div>

<!-- TAB: LLM & KOSTEN -->
<div class="tab-content" id="tab-llm">
 <div class="grid">
  <div class="card"><h3>Total Calls</h3><div class="val" id="l-calls">-</div></div>
  <div class="card"><h3>Total Tokens</h3><div class="val" id="l-tokens">-</div></div>
  <div class="card"><h3>Total Cost</h3><div class="val" id="l-cost">-</div></div>
  <div class="card"><h3>Konfigurierter Default-Provider</h3><div class="val" id="l-provider">-</div></div>
 </div>
 <div class="section"><h2>Aktuelle LLM-Calls</h2><div id="l-current-calls">Nicht bekannt</div></div>
 <div class="section"><h2>Letzter Call dieser Runtime</h2><div id="l-last-call">Noch kein Call beobachtet</div>
  <p style="font-size:.75rem;color:var(--muted)">Eine erhaltene Antwort ist kein Parser-, Task-, Gate- oder Qualification-PASS. Call-Facts bleiben flüchtig und werden nach Neustart nicht aus alten Budgetreservationen übernommen.</p>
 </div>
 <div id="l-truncations"></div>
 <div class="section" id="l-model-cache"><h2>OpenRouter Modell- und Benchmarkdaten</h2><div class="empty">Laden...</div></div>
 <div class="section"><h2>API-Key-Status</h2>
  <table><thead><tr><th>Provider</th><th>Model</th><th>Status</th><th>Key/URL</th><th>Hinweis</th></tr></thead>
  <tbody id="l-keys"></tbody></table>
 </div>
 <div class="section"><h2>Konfigurierte Routen pro Task</h2>
  <p style="font-size:.75rem;color:var(--muted)">Konfiguration allein belegt weder Nutzung noch Verfügbarkeit. Evaluation besitzt derzeit keinen produktiven LLM-Consumer.</p>
  <div id="l-schedule" style="font-size:.75rem;color:var(--muted);margin-bottom:.5rem">-</div>
  <table><thead><tr><th>Task</th><th>Provider</th><th>Model</th><th>Content max</th><th>Reasoning</th><th>Benchmark</th><th>temp</th><th>timeout</th></tr></thead>
  <tbody id="l-routing"></tbody></table>
 </div>
 <div class="section"><h2>Token Usage per Task</h2>
  <table><thead><tr><th>Task</th><th>Calls</th><th>Tokens</th><th>Cost</th></tr></thead>
  <tbody id="l-tasks"></tbody></table>
 </div>
 <div class="section"><h2>Token-History (letzte 50 Calls) <span style="font-size:.7rem;color:var(--faint);font-weight:400">— hover ueber Details fuer Listen</span></h2>
  <table><thead><tr><th>Zeit</th><th>Provider</th><th>Model</th><th>Task</th><th>in</th><th>out</th><th>reasoning</th><th>cached</th><th>total</th><th>Cost</th><th>Latency ms</th><th>Issue</th><th>Details</th></tr></thead>
  <tbody id="l-history"></tbody></table>
 </div>
 <div class="section"><h2>Quality-Scores (Provider/Model/Task) <span style="font-size:.7rem;color:var(--faint);font-weight:400">— neueste gueltige Score-Serie; Calls nur bei exakter Attribution</span></h2>
  <table><thead><tr><th>Provider</th><th>Model</th><th>Task</th><th>Serie</th><th>Serien-Calls</th><th>Unattrib.</th><th>Andere Serien</th><th>Graded</th><th>Passed</th><th>Failed</th><th>Success %</th><th>Avg Score</th><th>Last</th></tr></thead>
  <tbody id="l-quality"></tbody></table>
 </div>
</div>

<!-- TAB: QUALITY (#153) -->
<div class="tab-content" id="tab-quality">
 <div id="q-warnings"></div>
 <div id="q-series" class="section" style="font-size:.78rem;color:var(--muted)">Aktive Score-Serie wird geladen...</div>
 <div class="section"><h2>Heatmap: Provider/Model &times; Task <span style="font-size:.7rem;color:var(--faint);font-weight:400">— Zelle = Avg-Score nur der angezeigten Serie; keine Legacy-/Policy-/Formelmischung</span></h2>
  <div id="q-heatmap" style="overflow-x:auto"><div class="empty">Laden...</div></div>
 </div>
 <div class="section"><h2>Matrix (Provider/Model/Task) <span style="font-size:.7rem;color:var(--faint);font-weight:400">— letzter Call je Issue; EWMA und Serien-Calls exakt herkunfts-/policy-/formelgebunden</span></h2>
  <table><thead><tr><th>Provider</th><th>Model</th><th>Task</th><th>Serie</th><th>Serien-Calls</th><th>Unattrib.</th><th>Andere Serien</th><th>Graded</th><th>Passed</th><th>Failed</th><th>Success %</th><th>Avg Score</th><th>EWMA</th><th>Last</th></tr></thead>
  <tbody id="q-matrix"></tbody></table>
 </div>
</div>

<!-- TAB: ACTIVITY (#230) -->
<div class="tab-content" id="tab-activity">
 <div class="section">
  <h2>SCM-Activity <span style="font-size:.7rem;color:var(--faint);font-weight:400">— reale Repo-Ereignisse via Webhook (auch manuelle UI-/API-Aktionen). Setzt konfigurierte Gitea-Webhooks voraus.</span></h2>
  <div style="margin-bottom:.5rem">Akteur:
   <select id="act-filter" onchange="renderActivity()" style="background:var(--surface-strong);color:var(--text);border:1px solid var(--border);border-radius:3px;padding:.15rem .3rem;font-size:.8rem">
    <option value="all">Bot &amp; Human</option>
    <option value="human">nur Human</option>
    <option value="bot">nur Bot</option>
   </select>
  </div>
  <table><thead><tr><th>Zeit</th><th>Ereignis</th><th>#</th><th>Titel</th><th>Akteur</th><th>Typ</th><th>Quelle</th></tr></thead>
  <tbody id="act-rows"></tbody></table>
 </div>
</div>

<!-- TAB: WORKFLOW -->
<div class="tab-content" id="tab-workflow">
 <div class="section"><h2>Issue Pipeline <span class="hint" id="w-hint" style="font-size:.7rem;color:var(--faint);font-weight:400">(Zeile klicken für Detail)</span> <span id="w-recovered" style="font-size:.7rem;color:var(--ok);margin-left:.75rem;font-weight:400"></span></h2>
  <table><thead><tr><th>Issue</th><th>Status</th><th>Last Event</th><th>Timestamp</th><th>Runs</th><th>Trend</th></tr></thead>
  <tbody id="w-issues"></tbody></table>
 </div>
 <div class="section" id="w-detail" style="display:none">
  <h2>Issue <span id="wd-num"></span> Detail <button id="wd-close" style="float:right">Schliessen</button></h2>
  <p id="wd-read-status" role="status"></p>
  <div id="wd-summary">
  <div class="grid" style="grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:.5rem;margin-bottom:1rem">
   <div class="card"><h3>Status</h3><div class="val" id="wd-status">-</div></div>
   <div class="card"><h3>Branch</h3><div class="val" id="wd-branch" style="font-size:.9rem">-</div></div>
   <div class="card"><h3>Qualitätsbeobachtung</h3><div class="val" id="wd-score">-</div></div>
   <div class="card"><h3>LLM Calls</h3><div class="val" id="wd-llm-calls">-</div></div>
   <div class="card"><h3>LLM Tokens</h3><div class="val" id="wd-llm-tokens">-</div></div>
   <div class="card"><h3>LLM Cost</h3><div class="val" id="wd-llm-cost">-</div></div>
  </div>
  <div class="card" id="wd-analysis" hidden></div>
  <div class="card" id="wd-approval" role="status" style="margin-bottom:1rem"></div>
  </div>
  <div class="card" id="wd-recovery" role="status" style="margin-bottom:1rem"></div>
  <div id="wd-history">
  <h3 style="font-size:.85rem;color:var(--muted);margin:1rem 0 .5rem;text-transform:uppercase">Pipeline Stages</h3>
  <div id="wd-stages" style="display:flex;flex-wrap:wrap;gap:.5rem;margin-bottom:1rem"></div>
  <h3 style="font-size:.85rem;color:var(--muted);margin:1rem 0 .5rem;text-transform:uppercase">Gate Results</h3>
  <table><thead><tr><th>Gate</th><th>Autorität</th><th>Phase</th><th>Status</th><th>Grund</th></tr></thead>
  <tbody id="wd-gate-results"></tbody></table>
  <h3 style="font-size:.85rem;color:var(--muted);margin:1rem 0 .5rem;text-transform:uppercase">LLM Calls</h3>
  <table><thead><tr><th>Zeit</th><th>Task</th><th>Provider/Model</th><th>Tokens</th><th>Cost</th><th>Latenz</th><th>Guards</th><th>Tools</th><th>Context</th><th>est.&nbsp;Tokens</th></tr></thead>
  <tbody id="wd-llm-detail"></tbody></table>
  <h3 style="font-size:.85rem;color:var(--muted);margin:1rem 0 .5rem;text-transform:uppercase">Test Runs</h3>
  <table><thead><tr><th>Zeit</th><th>Test</th><th>Runner</th><th>Status</th><th>Dauer</th><th>Exit</th></tr></thead>
  <tbody id="wd-test-runs"></tbody></table>
  <h3 style="font-size:.85rem;color:var(--muted);margin:1rem 0 .5rem;text-transform:uppercase">Acceptance Checks</h3>
  <table><thead><tr><th>Zeit</th><th>Tag</th><th>Kriterium</th><th>Status</th><th>Grund</th></tr></thead>
  <tbody id="wd-acceptance-checks"></tbody></table>
  <h3 style="font-size:.85rem;color:var(--muted);margin:1rem 0 .5rem;text-transform:uppercase">Runs <span style="font-size:.7rem;color:var(--faint);text-transform:none;font-weight:400" id="wd-runs-trend"></span></h3>
  <table><thead><tr><th>#</th><th>Start</th><th>Ende</th><th>Score</th><th>Stages</th><th>Status</th><th>PR</th></tr></thead>
  <tbody id="wd-runs"></tbody></table>
  <h3 style="font-size:.85rem;color:var(--muted);margin:1rem 0 .5rem;text-transform:uppercase">Audit Trail</h3>
  <table><thead><tr><th>Zeit</th><th>Level</th><th>Stage</th><th>Event</th><th>Message</th><th>OWASP</th><th>AI Act</th></tr></thead>
  <tbody id="wd-events"></tbody></table>
  </div>
 </div>
 <div class="section"><h2>Branches</h2>
  <table><thead><tr><th>Branch</th><th>Issue</th><th>Status</th></tr></thead>
  <tbody id="w-branches"></tbody></table>
 </div>
</div>

<!-- TAB: PROBLEMS (#429) -->
<div class="tab-content" id="tab-problems">
 <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:.5rem;margin-bottom:.75rem">
  <div class="card"><h3>Errors</h3><div class="val err" id="prob-count-error">-</div></div>
  <div class="card"><h3>Warnings</h3><div class="val warn" id="prob-count-warn">-</div></div>
  <div class="card"><h3>Historisch / ungültig</h3><div class="val" id="prob-count-historical">-</div></div>
 </div>
 <div class="filter-bar">
  <select id="prob-level"><option value="">Alle Level</option><option value="error">Error</option><option value="warn">Warn</option></select>
  <select id="prob-cat"><option value="">Alle Kategorien</option></select>
  <input type="text" id="prob-issue" inputmode="numeric" placeholder="Issue, z.B. 429">
  <label style="font-size:.8rem;color:var(--muted);display:flex;align-items:center;gap:.3rem"><input type="checkbox" id="prob-history"> Historische/ungültige anzeigen</label>
  <label style="font-size:.8rem;color:var(--muted);display:flex;align-items:center;gap:.3rem"><input type="checkbox" id="prob-debug"> Debug-Details</label>
 </div>
 <div class="section" style="max-height:600px;overflow:auto">
  <table><thead><tr><th>Zuletzt</th><th>Status</th><th>Level</th><th>Typ</th><th>Issue</th><th>Problem / Ursache / Auswirkung</th><th>Nächste Schritte</th><th>Datei</th><th class="prob-debug-col" style="display:none">Details</th></tr></thead>
  <tbody id="prob-body"></tbody></table>
 </div>
</div>

<div class="tab-content" id="tab-report">
 <section class="section">
  <h2>Fehlerbericht</h2>
  <p id="report-status" role="status"></p>
  <p class="setup-note">Für die Aufrufverfolgung unter Einrichtung → Systemeinstellungen DEBUG wählen und den Dienst neu starten. Anschließend wieder INFO wählen und neu starten. Die Auswahl im Tab Logs filtert nur die Anzeige.</p>
  <div class="filter-bar">
   <button id="report-refresh" type="button">Neu laden</button>
   <label id="report-choice" hidden>Versuch <select id="report-attempt"></select></label>
   <button id="report-save" type="button" disabled>Als Textdatei speichern</button>
  </div>
  <p id="report-notice" role="status"></p>
  <pre id="report-preview" tabindex="0" aria-label="Vorschau" style="overflow:auto;max-height:45vh;white-space:pre"></pre>
  <p class="setup-note">Prüfe die Vorschau. Die Datei enthält ausschließlich diese Angaben. Beschreibe beim Anhängen separat deine Schritte, das erwartete und das beobachtete Ergebnis. Es erfolgt kein Versand.</p>
 </section>
</div>

<!-- TAB: LOGS -->
<div class="tab-content" id="tab-logs">
 <p class="setup-note">Die Tabelle zeigt Audit- und Freigabeereignisse. Den lokalen Auszug aus dem Systemprotokoll findest du unter Fehlerbericht. Die Projektprüfung mit Fehlern und Abhilfe findest du unter Diagnose. Das Hostprotokoll kannst du mit dem vom Installer ausgegebenen Befehl lesen. Den Detailgrad stellst du in der Einrichtung unter Systemeinstellungen ein.</p>
 <div class="grid" style="grid-template-columns:repeat(3,1fr);gap:.5rem;margin-bottom:.75rem">
  <div class="card"><h3>Errors</h3><div class="val err" id="log-count-error">-</div></div>
  <div class="card"><h3>Warnings</h3><div class="val warn" id="log-count-warn">-</div></div>
  <div class="card"><h3>Info</h3><div class="val ok" id="log-count-info">-</div></div>
 </div>
 <div class="filter-bar">
  <select id="log-cat"><option value="">Alle Kategorien</option></select>
  <select id="log-level"><option value="">Alle Level</option><option value="error">Error</option><option value="warn">Warn</option><option value="info">Info</option><option value="debug">Debug</option></select>
  <input type="text" id="log-search" placeholder="Textsuche...">
 </div>
 <div class="section" style="max-height:500px;overflow-y:auto">
  <table><thead><tr><th style="width:1.5rem"></th><th>Zeit</th><th>Level</th><th>Category</th><th>Event</th><th>Message</th><th>Issue</th></tr></thead>
  <tbody id="log-body"></tbody></table>
 </div>
</div>

<!-- TAB: SECURITY -->
<div class="tab-content" id="tab-security">
 <div id="sec-tamper-banner" style="display:none;background:var(--err-bg);color:var(--err);border-radius:8px;padding:1rem;margin-bottom:1rem"></div>
 <div class="grid">
  <div class="card"><h3>Auditereignisse</h3><div class="val" id="sec-total">-</div></div>
  <div class="card"><h3>OWASP-zugeordnet</h3><div class="val" id="sec-classified">-</div></div>
  <div class="card"><h3>Kategorien mit Ereignissen</h3><div class="val" id="sec-risks">-</div></div>
 </div>
 <p>Die Zähler zeigen OWASP-Zuordnungen von Auditereignissen, auch aus normalen Abläufen. Eine Zuordnung ist kein bestätigter Sicherheitsbefund. Konkrete Prüfgründe stehen im Schranken-Protokoll und bei den Sicherheits- und Integritätsereignissen.</p>
 <div class="section"><h2>Branch-Protection <span style="font-size:.7rem;color:var(--faint);font-weight:400">(Default-Branch auf SCM)</span></h2>
  <div id="sec-branch-protection"><div class="empty">Laden...</div></div>
 </div>
 <div class="section"><h2>OWASP Agentic AI Top 10 <span style="font-size:.7rem;color:var(--faint);font-weight:400">(Zeile klicken fuer Recent-Events)</span></h2>
  <table><thead><tr><th>ID</th><th>Category</th><th>Events</th><th>Last</th></tr></thead>
  <tbody id="sec-owasp"></tbody></table>
  <div id="sec-owasp-recent" style="margin-top:.75rem"></div>
 </div>
 <div class="section"><h2>Schranken-Protokoll (letzte 30)</h2>
  <table><thead><tr><th>Zeit</th><th>Issue</th><th>Step</th><th>Gate/Event</th><th>Action</th><th>OWASP</th><th>Detail</th></tr></thead>
  <tbody id="sec-barrier"></tbody></table>
 </div>
 <div class="section"><h2>OpenTelemetry gen_ai.* Calls (letzte 30)</h2>
  <table><thead><tr><th>Zeit</th><th>system</th><th>model</th><th>input</th><th>output</th><th>total</th><th>duration_ms</th><th>finish</th><th>task</th></tr></thead>
  <tbody id="sec-otel"></tbody></table>
 </div>
 <div class="section"><h2>Sicherheits- und Integritätsereignisse</h2>
  <table><thead><tr><th>Zeit</th><th>Klasse</th><th>Quelle / Komponente</th><th>Detail / Auswirkung / Maßnahme</th><th>Run / Issue</th></tr></thead>
  <tbody id="sec-tamper"></tbody></table>
 </div>
</div>

<!-- TAB: COMPLIANCE (#252) -->
<div class="tab-content" id="tab-compliance">
 <div class="section"><h2>OWASP Top-10 Agentic AI</h2>
  <p style="font-size:.8rem;color:var(--muted);margin-bottom:.5rem">Risiko-Kategorien wie sie im Audit-Trail (Spalte OWASP) und Workflow-Detail erscheinen. <a href="https://owasp.org/www-project-agentic-ai-top-10/" target="_blank" style="color:var(--accent)">OWASP-Referenz</a></p>
  <table><thead><tr><th>ID</th><th>Name</th><th>Key</th><th>Beschreibung</th></tr></thead>
  <tbody id="comp-owasp"></tbody></table>
 </div>
 <div class="section"><h2>EU AI Act — Relevante Artikel</h2>
  <p style="font-size:.8rem;color:var(--muted);margin-bottom:.5rem">Artikel-Nummern aus VO (EU) 2024/1689 wie sie im Audit-Trail (Spalte AI Act) erscheinen. Ob ein Artikel <span class="badge badge-ok">Pflicht</span> oder <span class="badge badge-warn">freiwillig</span> ist, haengt von der Risikoklasse des ueberwachten Deployments ab — nicht von SAMUEL selbst.</p>
  <div id="aiact-riskclass" style="font-size:.8rem;margin-bottom:.5rem;color:var(--text)"></div>
  <table><thead><tr><th>Artikel</th><th>Verpflichtung</th><th>Beschreibung</th></tr></thead>
  <tbody id="comp-aiact"></tbody></table>
 </div>
 <div class="section"><h2>Framework-Mappings</h2>
  <p>Technische Zuordnungen zu bestehenden Controls und Evidence. Keine automatische Konformitätsaussage oder zusätzliche Freigabe. CRA-Meldungen, SBOM und externe Bewertungen bleiben Betreiberaufgaben.</p>
  <div id="comp-frameworks"></div>
 </div>
 <div class="section"><h2>LLM-Code-Kennzeichnung (Art. 50)</h2>
  <p style="font-size:.8rem;color:var(--muted);margin-bottom:.5rem">Steuert die <strong>externe</strong> Sichtbarkeit: Inline-Marker im generierten Code (<code>llm: &lt;modell&gt; &lt;datum&gt;</code>) und der von GitHub gerenderte <code>Co-Authored-By</code>-Trailer. Die <strong>Audit-Ebene</strong> (<code>AI-Generated-By</code>-Trailer + <code>LLMCallCompleted</code>-Events) bleibt unabhaengig davon immer aktiv.</p>
  <div id="aiact-attribution" style="font-size:.8rem;color:var(--text)"></div>
 </div>
</div>

<!-- TAB: SETUP (#402) -->
<div class="tab-content" id="tab-setup">
 <div class="section">
  <h2>Ersteinrichtung</h2>
  <p id="setup-intro">Hinterlege zuerst den Zugriff auf dein Git-Repository. Wähle den Anbieter, gib Serveradresse, Repository und Zugangsdaten ein und klicke auf <strong>„Repository prüfen“</strong>. Verbinde anschließend deinen Modellanbieter.</p>
  <p class="setup-note">Bereits gespeicherte Zugangsdaten bleiben bei leerer Eingabe erhalten.</p>
  <button id="setup-resume-host" type="button" hidden>Zum Betrieb zurückkehren</button>
  <button id="setup-refresh" type="button" hidden onclick="loadSetupWizard()">Betriebsstart erneut prüfen</button>
 <div id="setup-status" class="setup-note">Status wird geladen...</div>
 </div>
 <div class="section" id="setup-completed" hidden><h2>Mit S.A.M.U.E.L. arbeiten</h2>
  <button type="button" id="setup-switch-account" hidden onclick="logoutIdentity()">Abmelden und Konto wechseln</button>
  <p>Die Projektprüfung zeigt offene Voraussetzungen. Die Modellprüfung sendet eine kurze Anfrage pro unterschiedlicher Route und kann Anbieterkosten verursachen.</p>
  <button type="button" onclick="checkInstalledProject(this)">Projekt und Modellzugänge prüfen</button> <button type="button" onclick="openInstalledSettings()">LLM-Konfiguration bearbeiten</button>
  <p>Ein vorhandenes Issue kannst du auf dem Host mit <code>samuel run ISSUE</code> (Docker) oder über den beim Installieren angezeigten CLI-Pfad aufrufen. Ersetze ISSUE durch die Issue-Nummer. Dauerbetrieb als Admin unter <strong>Status → Automatische Verarbeitung</strong> aktivieren und am Issue <code>ready-for-agent</code> setzen.</p>
 </div>
 <fieldset id="setup-fields" disabled style="border:0;padding:0;margin:0;min-width:0">
 <details class="section" id="setup-repository" open><summary><h2>1. Repository und Arbeitskopie</h2></summary>
  <div class="setup-form">
   <label>Provider<select id="setup-scm-provider"><option value="gitea">Gitea</option><option value="github">GitHub</option></select></label>
   <label>Server/API-URL<input id="setup-scm-url" type="url" placeholder="https://gitea.example.org"><small>Gitea-Serveradresse oder GitHub-API-Adresse.</small></label>
   <label>Repository<input id="setup-scm-repo" placeholder="owner/repository"><small>Eigentümer und Projektname wie in der Repository-Adresse.</small></label>
   <div class="accounts setup-row">
    <label>Benutzer im Repository (optional, wenn der Token allein genügt)<input id="setup-scm-user" autocomplete="off"><small>SCM-Konto für den Git-Zugriff. Ein eigenes Bot-Konto macht Änderungen von S.A.M.U.E.L. im Projekt erkennbar.</small></label>
     <label>Repository-Token<input id="setup-scm-token" type="password" autocomplete="new-password"><small>Verwende einen projektgebundenen Token des Repository-Kontos. Für Gitea braucht der Bot write:issue, write:repository und read:user. Lege das Ablaufdatum im SCM fest und ersetze den Schlüssel vor Ablauf in der Einrichtung.</small></label>
   <label>Bot-Benutzer (optional)<input id="setup-scm-bot-user"><small>Leer lassen, wenn S.A.M.U.E.L. unter dem oben genannten Konto im Repository arbeitet.</small></label>
   </div>
   <div class="setup-row"><button id="setup-check-repository" type="button" onclick="checkSetupSection(this,'check-repository')">Repository prüfen</button>
    <div id="setup-repository-feedback" role="status"></div></div>
   <p id="setup-error-scm" role="alert" tabindex="-1" hidden></p>
   <label id="setup-project-root-label">Lokaler Projektordner<input id="setup-project-root" placeholder="/srv/projekte/mein-projekt"><small>Pfad der Arbeitskopie, in der S.A.M.U.E.L. das Repository liest und Tests vorbereitet. Im Projektordner zeigt <code>git rev-parse --show-toplevel</code> den vollständigen Pfad.</small></label>
   <p id="setup-error-project" role="alert" tabindex="-1" hidden></p>
   <p id="setup-managed-location" class="setup-row setup-note" hidden>Der Installer klont das Repository auf dem Dockerhost nach <code>/srv/samuel/project</code>. S.A.M.U.E.L. verwendet diese Arbeitskopie im Container unter <code>/projects/codebase</code>. Bei gewählter lokaler Ausführung und erkanntem pytest-Projekt richtet der Installer beim verwalteten Erststart die mitgelieferte Python-Prüfumgebung ein.</p>
   <div id="setup-project-preparation" style="display:none">
    <label>Vorhandener dedizierter Checkout auf diesem Docker-Host<input id="setup-project-host" placeholder="/srv/projects/meine-codebasis" oninput="if(this.value&&!setupValue('setup-project-root'))document.getElementById('setup-project-root').value='/projects/codebase'"></label>
    <label>Vollständiger Commit dieses Checkouts<input id="setup-project-revision" placeholder="40 oder 64 Hexzeichen" maxlength="64" spellcheck="false"></label>
    <p class="setup-note">Diese Angaben bereiten ausschließlich die einzelne Projektbindung vor. Das Dashboard prüft keinen Hostpfad und legt keinen Checkout oder Mount an. Der anschließende Operator-Start zeigt die Angaben zur ausdrücklichen Bestätigung und prüft Quelle, Origin, Revision und Rechte unabhängig. Ohne diese Prüfung bleibt die Projektbereitschaft offen. Zum Verwerfen einer noch unregistrierten Vorbereitung das Hostpfadfeld leeren und speichern.</p>
   </div>
   <details class="setup-row setup-options" id="setup-project-options"><summary>Weitere Projekteinstellungen (optional)</summary>
    <label id="setup-managed-branch" hidden><strong>Branch (optional, leer für Standardbranch)</strong><input id="setup-project-branch" placeholder="Standardbranch des Repositorys"></label>
    <label id="setup-label-choice" class="setup-row" hidden><strong>Workflow-Labels (optional)</strong><span><input type="checkbox" id="setup-create-labels"> Fehlende Workflow-Labels im gewählten Repository anlegen</span><small>„Repository prüfen“ zeigt, welche Labels fehlen. Zum Anlegen braucht das SCM-Konto Schreibzugriff auf Labels.</small></label>
    <div id="setup-manual-labels" hidden>
     <button id="btn-sync-labels" onclick="syncLabels()">Labels auf SCM synchronisieren</button>
     <div id="labels-result" style="margin-top:.75rem;font-size:.8rem;color:var(--muted)"></div>
    </div>
    <label class="setup-row"><strong>Prüfweg für das Projekt (optional)</strong><select id="setup-local-project-execution"><option value="false">Ohne lokale Projekttests und Importe (Standard)</option><option value="true">Eingerichtete Projekttests und Importe lokal ausführen</option></select><small>Ohne lokale Ausführung bleiben geeignete Datei-, Inhalts- und fachliche Prüfungen möglich. Pflichtnachweise und die verlangte PR-CI bleiben verbindlich. Wähle lokale Ausführung, wenn Testbefehl, Pakete und Dienste für dein Projekt eingerichtet sind. Änderungen gelten nach dem Neustart und erfordern für laufende Aufträge einen neuen freigegebenen Plan.</small></label>
    <details id="setup-runner-help" data-manual-setup><summary>Wie prüft S.A.M.U.E.L. mein Projekt?</summary>
     <p>Unter Diagnose zeigt „Projekt erneut prüfen“, ob der lokale Test-Runner verfügbar ist. Für pytest-Projekte erkennt S.A.M.U.E.L. die Projektmarker und Python-Testdateien. Für andere Testbefehle kannst du <code>test_cmd</code> mit dem Platzhalter <code>{test}</code> in <code>config/eval.json</code> hinterlegen.</p>
     <p>Mit „Ohne lokale Projekttests und Importe“ verarbeitet S.A.M.U.E.L. geeignete Aufträge ohne den Kundencode lokal zu testen oder zu importieren. Nach dem Neustart gelten die verfügbaren statischen und fachlichen Prüfwege. Ein zwingender Funktionstest braucht einen eingerichteten Ausführungsweg.</p>
     <p data-native-only>Für eingerichtete lokale Tests benötigt der gewählte Testbefehl die Projektabhängigkeiten und die passende Testumgebung.</p>
     <p data-oci-only>Für eine manuelle Containerbindung müssen Hostpfad, Origin und Revision des sauberen Checkouts zusammenpassen. Der Host prüft sie bei der Registrierung. Eine abweichende Prüfumgebung richtest du auf dem Dockerhost mit <code>samuel-container toolchain</code> ein.</p>
    </details>
    <label><strong>CI-Prüfung für Pull Requests</strong><input id="setup-scm-required-status-context" placeholder="CI / lint-and-test (pull_request)"><small>Übernimm den Namen, den deine CI am PR-Commit meldet. Zum Zusammenführen muss die verlangte Prüfung an genau diesem Commit erfolgreich sein.</small></label>
    <details class="setup-row" id="setup-ci-proposal" hidden><summary>CI für ein Python-Projekt vorbereiten (optional)</summary>
     <p>Für Projekte mit pytest und ohne vorhandene Actions-CI. Der Runner braucht Git, Python, pytest und die Testabhängigkeiten des Projekts. Bei externer CI verwende deren Prüfnamen in den Projekteinstellungen.</p>
     <label>Runner-Label aus dem Repository<input id="setup-ci-runner" placeholder="z. B. ubuntu-latest" oninput="resetCiPreview()"></label>
     <button type="button" onclick="prepareCi(this,false)">Vorlage und Änderungen anzeigen</button>
     <pre id="setup-ci-diff"></pre><button id="setup-ci-create" type="button" hidden onclick="prepareCi(this,true)">Als Pull Request vorschlagen</button>
     <p id="setup-ci-result" role="status"></p>
    </details>
   </details>
   <details class="setup-row setup-options" id="setup-system-options"><summary id="setup-system-title">Systemeinstellungen (optional)</summary>
    <p class="setup-note" id="setup-access" hidden></p>
    <div class="setup-form">
     <label>Dashboard-Port auf dem Host<input id="setup-dashboard-port" type="number" readonly><small id="setup-port-help"></small></label>
     <label>Detailgrad des Laufzeitprotokolls<select id="setup-log-level"><option>INFO</option><option>WARNING</option><option>ERROR</option><option>CRITICAL</option><option>DEBUG</option></select><small>Für die Fehlersuche DEBUG wählen. Nach der Untersuchung auf INFO zurückstellen. Änderungen gelten ab dem nächsten Dienststart.</small></label>
     <label>Zeitzone (IANA)<input id="setup-timezone" value="UTC" placeholder="Europe/Berlin" spellcheck="false"></label>
    </div>
   </details>
  </div>
 </details>
 <details class="section" id="setup-model" open><summary><h2>2. Modellanbieter verbinden</h2></summary>
  <p id="setup-error-llm" role="alert" tabindex="-1" hidden></p>
  <p class="setup-note">Der erste Anbieter wird beim Abschluss zum Standard. Speichere jeden gewünschten Zugang einzeln. Die Modelle wählst du später in der LLM-Konfiguration.</p>
  <fieldset class="setup-provider">
   <div class="setup-form">
    <label>Modellanbieter (Pflicht)<select id="setup-llm-provider" onchange="changeSetupProvider(this)"><option value="deepseek">DeepSeek</option><option value="gemini">Gemini</option><option value="openai">OpenAI</option><option value="claude">Claude</option><option value="openrouter">OpenRouter</option><option value="ollama">Ollama</option><option value="lmstudio">LM Studio</option><option value="manual">Manuell</option></select></label>
    <label id="setup-cloud-key">API-Key (Pflicht)<input id="setup-llm-api-key" type="password" autocomplete="new-password"></label>
    <label id="setup-local-url" hidden>Serveradresse (optional)<input id="setup-llm-base-url" type="url" placeholder="Standardadresse des Anbieters"></label>
    <button id="setup-provider-save" type="button" onclick="checkSetupSection(this,'add-provider')">Zugang prüfen und speichern</button>
   </div>
   <p role="status" id="setup-model-feedback"></p>
  </fieldset>
  <template id="setup-extra-template">
   <fieldset class="setup-provider">
    <div class="setup-form">
     <label>Modellanbieter (optional)<select onchange="changeSetupProvider(this)"><option value="">Anbieter wählen</option><option value="deepseek">DeepSeek</option><option value="gemini">Gemini</option><option value="openai">OpenAI</option><option value="claude">Claude</option><option value="openrouter">OpenRouter</option></select></label>
     <label>API-Key (Pflicht)<input type="password" autocomplete="new-password"></label>
     <button type="button" onclick="checkSetupSection(this,'add-provider')">Zugang prüfen und speichern</button>
    </div>
    <p role="status"></p>
   </fieldset>
  </template>
  <div id="setup-extra-rows"></div>
  <button type="button" id="setup-add-provider" onclick="addSetupProvider()">Weitere hinzufügen</button>
  <p class="setup-note">Für jeden neuen Cloud-Zugang ist ein API-Key erforderlich. Beim Abschluss wird das voreingestellte Modell des ersten Anbieters geprüft. Dabei können Kosten entstehen.</p>
  <p id="setup-providers-saved" role="status"></p>
 </details>
 </fieldset>
 <details class="section" id="setup-operator-account" hidden><summary><h2>3. Weitere Konten (optional)</h2></summary>
  <p class="setup-note" id="setup-account-help">Für die tägliche Arbeit empfehlen wir ein <strong>Operator-Konto</strong> mit eingeschränkten Rechten. Wähle <strong>Admin</strong> nur, wenn eine weitere Person die Installation verwalten soll. Damit legst du ein weiteres Administratorkonto an. Das bestehende Konto bleibt unverändert.</p>
  <p id="setup-operator-status"></p>
  <label>Benutzername <input id="identity-new-username" autocomplete="off"></label>
  <label>Initialpasswort <input type="password" id="identity-new-password" autocomplete="new-password"></label>
  <label>Kontoprofil <select data-identity-profile="new"><option value="operator">Operator</option><option value="administrator">Admin</option></select></label>
  <button type="button" onclick="createIdentityUser()">Konto anlegen</button></details>
 <fieldset class="section" id="setup-completion" disabled><h2>Einrichtung prüfen und abschließen</h2>
  <div id="setup-legacy-key" class="setup-form"><label>Eigener Dashboard-API-Key (optional)<input id="setup-dashboard-api-key" type="password" autocomplete="new-password" placeholder="sonst sicher erzeugt"></label></div>
  <label data-manual-setup style="display:flex;align-items:center;gap:.4rem;font-size:.8rem;margin:.75rem 0"><input id="setup-allow-unverified" type="checkbox"> Mit offenem SCM- oder CI-Befund speichern (optional). Die Diagnose zeigt ihn weiter an.</label>
  <button id="setup-save" onclick="saveSetupWizard()">Prüfen und speichern</button>
  <div id="setup-result" role="status" tabindex="-1" aria-live="polite" style="margin-top:.75rem;font-size:.82rem"></div>
  <div id="setup-new-key" class="warn-item" style="display:none;margin-top:.75rem"></div>
 </fieldset>

</div>

<!-- TAB: SETTINGS -->
<div class="tab-content" id="tab-settings">
 <div class="section"><h2>Operator-Konfiguration</h2><div id="set-config-mode"><div class="empty">Laden...</div></div>
  <button type="button" id="settings-host-mode" hidden onclick="changeSettingsMode(this)"></button>
  <span id="settings-host-result" role="status"></span>
 </div>
 <div class="section"><h2>Releaseupdate vorbereiten</h2>
  <p class="setup-note">Nur Prüfung und Download der gebundenen Releaseartefakte. Kein Update, Neustart oder Workflowstart. Die privilegierte Ausführung erfolgt anschließend über den angezeigten lokalen Operatoraufruf mit ausdrücklicher Bestätigung.</p>
  <label>Zielversion <input id="update-version" maxlength="80" placeholder="Kanonische Releaseversion"></label>
  <button id="update-prepare" type="button" onclick="loadUpdatePreview(true)">Release prüfen und vorbereiten</button>
  <button type="button" onclick="loadUpdatePreview(false)">Lokalen Status laden</button>
  <pre id="update-status" aria-live="polite" style="white-space:pre-wrap;margin-top:.75rem">Noch nicht geladen.</pre>
 </div>
 <div class="section"><h2>Projektprüfung</h2>
  <p id="settings-doctor-status" aria-live="polite"></p>
  <button type="button" onclick="showTab('selfcheck')">Befunde und Abhilfe ansehen</button>
 </div>
 <div class="section"><h2>Documentation Extension</h2><p id="settings-doc-note" class="access-note"></p><div id="set-documentation-extension"><div class="empty">Laden...</div></div></div>
 <div class="section"><h2>Feature Flags</h2><p id="settings-flags-note" class="access-note"></p><a id="settings-flags-edit" href="#settings-host-mode" hidden>Zum Bearbeiten der Admin-Einstellungen</a><div id="set-flags"><div class="empty">Laden...</div></div></div>
 <div class="section"><h2>Dead-Letter-Queue</h2>
  <p style="font-size:.8rem;color:var(--muted);margin-bottom:.5rem">Events, deren Handler abgestuerzt sind (#334). Re-Publish via CLI <code>samuel dlq replay &lt;id&gt;</code>.</p>
  <div id="set-dlq"><div class="empty">Laden...</div></div>
 </div>
 <div class="section"><h2>LLM Default &amp; Fallback</h2><p id="settings-default-note" class="access-note"></p><div id="set-llm-global"><div class="empty">Laden...</div></div></div>
 <div class="section"><h2>LLM Task Configuration</h2><p id="settings-tasks-note" class="access-note"></p><div id="set-llm-config"><div class="empty">Laden...</div></div></div>
 <div class="section"><h2>Identitäten und Sitzungen</h2><div id="set-identity"><div class="empty">Laden...</div></div></div>
 <div class="section"><h2>Modellzugänge</h2><p>Als Admin kannst du einen Modellzugang unter Einrichtung hinzufügen oder ersetzen. Aufgaben und Fallbacks lassen sich hier unter LLM Task Configuration ändern.</p><button id="settings-open-setup" hidden type="button" onclick="showTab('setup')">Zur Einrichtung</button><span id="settings-setup-hint" hidden>Zum Bearbeiten der Einrichtung melde dich als Admin an.</span><div id="set-api-keys"><div class="empty">Laden...</div></div></div>
 <div class="section" id="set-warnings-section" style="display:none"><h2>Transfer-Warnungen (DSGVO)</h2><div id="set-warnings"></div></div>
</div>

<!-- TAB: SELF-CHECK -->
<div class="tab-content" id="tab-selfcheck">
 <div class="section"><h2>Projektprüfung</h2>
  <div id="doctor-report" aria-live="polite"></div>
  <dialog id="doctor-credential"><form method="dialog"><h3>Branchschutz prüfen</h3>
   <p id="doctor-target"></p><label>Temporärer Repository-Admin-Token <input type="password" id="doctor-token" autocomplete="off"></label>
   <p>Der Token wird einmalig für den Lesezugriff auf den Branchschutz verwendet. <span id="doctor-token-help"></span></p>
   <button value="check">Jetzt prüfen</button> <button value="cancel">Abbrechen</button></form></dialog>
  <button type="button" onclick="runDiagnostic(this,'doctor')">Projekt erneut prüfen</button>
  <button type="button" onclick="runDiagnostic(this,'providers')">Modellzugänge live prüfen</button> <small>Prüft die Erreichbarkeit mit einer kurzen Modellanfrage. Ein größerer Auftrag kann ein höheres Anbieterlimit benötigen. Es können Kosten entstehen.</small>
  <p id="diagnostic-action" role="status"></p>
 </div>
 <details class="section"><summary>Technische Diagnose und Webhook</summary>

  <p>Für den Start per Issue-Nummer ist keine Webhook-Zustellung nötig. Für ereignisgesteuerte Verarbeitung benötigt das SCM einen aktiven Hook, der den Receiver erreicht.</p>
  <button type="button" onclick="loadSystemDiagnostics()">Vorhandene Befunde neu laden</button>
  <div id="set-diagnostics" aria-live="polite"></div>
  <h3>Webhook-Diagnose</h3>
  <p>Die Ansicht liest vorhandene Beobachtungen. Die Schaltfläche liest ausschließlich Hook-Metadaten aus dem SCM und sendet kein Testereignis.</p>
  <button type="button" onclick="loadWebhookDiagnostics(true)">SCM-Hook-Metadaten lesen</button>
  <div id="set-webhook" aria-live="polite"></div>
 </details>
</div>

<script>
let currentTab=sessionStorage.getItem('tab')||'status';
const REFRESH_INTERVAL=10;
let cd=REFRESH_INTERVAL;
let autoRefresh=(sessionStorage.getItem('autoRefresh')||'on')==='on';
let allLogs=[];
let allProblems=[];
function fmtTime(value){
 if(!value)return '-';
 const raw=String(value);
 if(!/^\\d{4}-\\d{2}-\\d{2}[T ]/.test(raw))return raw;
 if(!/(Z|[+-]\\d{2}:\\d{2})$/.test(raw))return raw+' [Zeitzone unbekannt]';
 const date=new Date(raw.replace(' ','T'));
 if(!Number.isFinite(date.getTime()))return raw;
 const zone=document.getElementById('last-refresh')?.dataset?.timezone||'UTC';
 const options={year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit',second:'2-digit',hourCycle:'h23',timeZoneName:'shortOffset'};
 try{return new Intl.DateTimeFormat('de-DE',{...options,timeZone:zone}).format(date)+' ['+zone+']';}
 catch(e){return new Intl.DateTimeFormat('de-DE',{...options,timeZone:'UTC'}).format(date)+' [UTC; konfigurierte Zeitzone nicht verfügbar]';}
}
const ts=()=>fmtTime(new Date().toISOString());
const esc=s=>{const d=document.createElement('div');d.textContent=s;return d.innerHTML};
const fmt=n=>typeof n==='number'?n.toLocaleString('de-DE'):(n||'-');

function applyTheme(theme){
 const normalized=theme==='light'?'light':'dark';
 document.documentElement.dataset.theme=normalized;
 try{localStorage.setItem('samuel-theme',normalized);}catch(e){}
 const button=document.getElementById('theme-toggle');
 if(button){button.textContent=normalized==='light'?'Dunkel':'Hell';button.setAttribute('aria-pressed',normalized==='light'?'true':'false');}
}
function toggleTheme(){applyTheme(document.documentElement.dataset.theme==='light'?'dark':'light');}

// #359: Compliance-Legende lazy-cachen, damit Click-Expand auf OWASP-/AI-Act-
// Codes im Audit-Trail und Schranken-Protokoll ohne Roundtrip pro Klick laeuft.
let complianceCache=null;
async function ensureLegend(){
 if(complianceCache)return complianceCache;
 try{
  const r=await apiFetch('/api/v1/dashboard/compliance/legend');
  const j=await r.json();const d=j.data||j;
  complianceCache={owasp:d.owasp||[],ai_act:d.ai_act||[],ai_act_risk_class:d.ai_act_risk_class||''};
 }catch(e){complianceCache={owasp:[],ai_act:[],ai_act_risk_class:''};}
 return complianceCache;
}
// Match by full OWASP-key (uncontrolled_behavior), or by short ID (A05),
// or by versioned ID (A05:2021). Returns "" when nothing matches.
function owaspDesc(v){
 if(!v||!complianceCache)return '';
 const key=String(v).trim();
 const idShort=key.split(':')[0];
 for(const r of complianceCache.owasp){
  if(r.key===key||r.id===key||r.id===idShort)return r.description||r.name||'';
 }
 return '';
}
function aiActDesc(v){
 if(!v||!complianceCache)return '';
 const key=String(v).trim();
 for(const r of complianceCache.ai_act){
  if(r.article===key||('Art. '+r.article)===key)return r.description||r.title||'';
 }
 return '';
}
// #371: obligation-Lookup pro Artikel — required (Limited-Risk-Pflicht) vs
// voluntary (freiwillig angewandter High-Risk-Standard).
function aiActObligation(v){
 if(!v||!complianceCache)return '';
 const key=String(v).trim();
 for(const r of complianceCache.ai_act){
  if(r.article===key||('Art. '+r.article)===key)return r.obligation||'';
 }
 return '';
}
// #371: obligation -> Badge-HTML. Gruen = gesetzliche Pflicht, gelb = freiwillig.
function obligationBadge(o){
 const v=String(o||'').trim();
 if(v==='required')return '<span class="badge badge-info">Pflicht</span>';
 if(v==='voluntary')return '<span class="badge badge-info">freiwillig</span>';
 return '';
}
// #373: Deployment-Risikoklasse -> lesbares Label fuer die Compliance-Tab-Anzeige.
function riskClassLabel(rc){
 const v=String(rc||'').trim();
 if(v==='high_risk')return 'High Risk (Annex III)';
 if(v==='limited_risk')return 'Limited Risk';
 if(v==='minimal_risk')return 'Minimal Risk';
 return v||'unbekannt';
}

function apiHeaders(){
 if(authMode==='local_identity')return {};
 const k=sessionStorage.getItem('apiKey')||'';
 return k?{'X-API-Key':k}:{};
}
function cookieValue(name){
 const prefix=name+'=';
 for(const item of document.cookie.split(';')){const value=item.trim();if(value.startsWith(prefix))return decodeURIComponent(value.slice(prefix.length));}
 return '';
}
let authMode='unknown';
let currentActor=null;
let actorCookie='';
let leavingSession=false;
function endDashboardSession(){
 if(leavingSession)return;
 leavingSession=true;
 sessionStorage.setItem('loginNotice','Sitzung beendet. Melde dich erneut an. Nicht gespeicherte Änderungen bitte erneut eingeben.');
 window.location.reload();
}
window.addEventListener('focus',()=>{if(currentActor?.authentication==='session'&&cookieValue('samuel_csrf')!==actorCookie)endDashboardSession();});
let authModePromise=null;
async function ensureAuthMode(){
 if(authModePromise)return authModePromise;
 if(authMode!=='unknown')return authMode;
 authModePromise=fetch('/api/v1/auth/mode').then(async response=>{
  if(!response.ok)throw new Error('access mode unavailable');
  const data=await response.json();authMode=data.access_mode||'unknown';
  const local=authMode==='local_identity';
  const user=document.getElementById('auth-user'),userLabel=document.getElementById('auth-user-label');
  const keyLabel=document.getElementById('auth-key-label'),help=document.getElementById('auth-help');
  if(user)user.style.display=local?'block':'none';if(userLabel)userLabel.style.display=local?'block':'none';
  if(keyLabel)keyLabel.textContent=local?'Passwort':'SAMUEL_API_KEY';
  if(help)help.textContent=local?'Mit einer lokalen S.A.M.U.E.L.-Identität anmelden.':'Der API-Key gilt nur für diesen Browser-Tab und wird beim Schließen verworfen.';
  if(help&&location.protocol==='http:'&&!['127.0.0.1','localhost','[::1]'].includes(location.hostname)){
   help.textContent+=' Achtung: HTTP überträgt Anmeldedaten, Sitzung und gespeicherte Zugänge unverschlüsselt. Für den Betrieb HTTPS verwenden.';
  }
  const marker=local&&cookieValue('samuel_csrf');
  if(marker){
   const session=await fetch('/api/v1/auth/session');
   if(session.ok){
    const actor=(await session.json()).actor;
    if(cookieValue('samuel_csrf')===marker)updateActor(actor);
   }
  }
  return authMode;
 }).finally(()=>{authModePromise=null;});
 return authModePromise;
}
function setupNavigation(allowed){
 document.getElementById('setup-navigation').hidden=!allowed;
 document.getElementById('settings-open-setup').hidden=!allowed;
 document.getElementById('settings-setup-hint').hidden=allowed||authMode!=='local_identity';
 if(!allowed&&currentTab==='setup')showTab('status');
}
function updateActor(actor){
 currentActor=actor||null;
 actorCookie=actor?.authentication==='session'?cookieValue('samuel_csrf'):'';
 if(authMode==='local_identity')setupNavigation(Boolean(actor?.roles?.includes('administrator')));
 const role=document.getElementById('auth-role');
 if(role)role.textContent=(actor?.roles||[]).map(r=>r==='administrator'?'Admin':r==='operator'?'Operator':r).join(', ');
 const button=document.getElementById('auth-logout');
 if(button)button.style.display=authMode==='local_identity'&&currentActor?'inline-block':'none';
}
let authPromptPromise=null;
let authDialogResolve=null;
async function validateApiKey(key){
 const mode=await ensureAuthMode();
 const candidate=String(key||'');
 if(!candidate)return false;
 if(mode==='local_identity'){
  const username=String((document.getElementById('auth-user')||{}).value||'').trim();
  if(!username)return false;
  const res=await fetch('/api/v1/auth/login',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({username:username,password:candidate})});
  if(res.ok){const data=await res.json();sessionStorage.removeItem('loginNotice');updateActor(data.actor);showToast('Anmeldung erfolgreich','ok');return true;}
  updateActor(null);showToast('Anmeldung fehlgeschlagen','err');return false;
 }
 const normalized=candidate.trim();
 const res=await fetch('/api/v1/auth/check',{headers:{'X-API-Key':normalized}});
 if(res.ok){
  sessionStorage.setItem('apiKey',normalized);
  showToast('API-Key akzeptiert','ok');
  return true;
 }
 sessionStorage.removeItem('apiKey');
 showToast('API-Key ungueltig oder nicht mehr gueltig','err');
 return false;
}
function closeApiKeyDialog(result){
 const overlay=document.getElementById('auth-overlay');
 const input=document.getElementById('auth-key');
 if(overlay)overlay.style.display='none';
 if(input)input.value='';
 const resolve=authDialogResolve;authDialogResolve=null;
 if(resolve)resolve(result);
}
async function submitApiKey(){
 const input=document.getElementById('auth-key');
 const feedback=document.getElementById('auth-feedback');
 const button=document.getElementById('auth-submit');
 const candidate=input?input.value:'';
 if(!candidate){if(feedback){feedback.textContent='Bitte das Zugangsdatenfeld ausfüllen.';feedback.style.color='var(--warn)';}return;}
 if(button)button.disabled=true;
 if(feedback){feedback.textContent='Zugangsdaten werden geprüft …';feedback.style.color='var(--muted)';}
 try{
  if(await validateApiKey(candidate)){if(feedback)feedback.textContent='Anmeldung erfolgreich.';closeApiKeyDialog(true);}
  else if(feedback){feedback.textContent='Zugangsdaten sind falsch oder nicht mehr gültig.';feedback.style.color='var(--err)';}
 }catch(err){
  sessionStorage.removeItem('apiKey');
  if(feedback){feedback.textContent='Prüfung nicht möglich: '+String(err);feedback.style.color='var(--err)';}
 }finally{if(button)button.disabled=false;}
}
function cancelApiKey(){closeApiKeyDialog(false);}
function requestApiKey(){
 if(authPromptPromise)return authPromptPromise;
 authPromptPromise=ensureAuthMode().then(()=>new Promise(resolve=>{
  authDialogResolve=resolve;
  const overlay=document.getElementById('auth-overlay');
  const feedback=document.getElementById('auth-feedback');
  const input=document.getElementById('auth-key');
  if(feedback){feedback.textContent=sessionStorage.getItem('loginNotice')||'';feedback.style.color='var(--muted)';}
  if(overlay)overlay.style.display='flex';
  const user=document.getElementById('auth-user');
  if(authMode==='local_identity'&&user)setTimeout(()=>user.focus(),0);else if(input)setTimeout(()=>input.focus(),0);
 })).finally(()=>{authPromptPromise=null;});
 return authPromptPromise;
}
async function apiFetch(url,opts){
 opts=opts||{};
 await ensureAuthMode();
 const readOnly=['GET','HEAD'].includes(String(opts.method||'GET').toUpperCase());
 const sessionMarker=authMode==='local_identity'?cookieValue('samuel_csrf'):'';
 if(authMode==='local_identity'&&currentActor&&actorCookie!==sessionMarker){
  endDashboardSession();throw new Error('Sitzung gewechselt. Bitte erneut anmelden.');
 }
 const send=()=>{
  const headers=Object.assign({},opts.headers||{},apiHeaders());
  if(authMode==='local_identity'&&String(opts.method||'GET').toUpperCase()!=='GET')headers['X-CSRF-Token']=cookieValue('samuel_csrf');
  return fetch(url,Object.assign({},opts,{headers:headers}));
 };
 let res=await send();
 if(sessionMarker&&cookieValue('samuel_csrf')!==sessionMarker&&url!=='/api/v1/auth/logout'){
  endDashboardSession();throw new Error('Sitzung gewechselt.');
 }
 if(res.status===401){
  if(authMode==='local_identity'&&currentActor){endDashboardSession();return res;}
  sessionStorage.removeItem('apiKey');
  updateActor(null);
  if(await requestApiKey()&&(readOnly||authMode!=='local_identity')){
   res=await send();
  }
 }
 return res;
}
async function logoutIdentity(){
 if(authMode!=='local_identity')return;
 const response=await apiFetch('/api/v1/auth/logout',{method:'POST'});
 if(response.ok){updateActor(null);window.location.reload();}
}
function showToast(msg,kind){
 const el=document.getElementById('toast');
 el.textContent=msg;
 el.className=['ok','err','warn'].includes(kind)?kind:'info';el.style.display='block';
 setTimeout(()=>{el.style.display='none';},5000);
}

function showTab(name){
 if(name==='setup'&&document.getElementById('setup-navigation').hidden)name='status';
 if(currentTab==='workflow'&&name!=='workflow')closeWorkflowDetail();
 currentTab=name;sessionStorage.setItem('tab',name);
 document.querySelectorAll('.tab-content').forEach(t=>t.style.display='none');
 const el=document.getElementById('tab-'+name);if(el)el.style.display='block';
 document.querySelectorAll('.tab').forEach(b=>b.classList.remove('active'));
 {const btns=document.querySelectorAll('.tab');btns.forEach(b=>{if(b.getAttribute('onclick')==="showTab('"+name+"')")b.classList.add('active');});}
 cd=REFRESH_INTERVAL;
 return loadTabData(name);
}

function toggleAutoRefresh(){
 autoRefresh=!autoRefresh;
 sessionStorage.setItem('autoRefresh',autoRefresh?'on':'off');
 document.getElementById('auto-refresh-btn').textContent='auto-refresh: '+(autoRefresh?'on':'off');
 cd=REFRESH_INTERVAL;
}

async function loadTabData(tab){
 try{
  if(tab==='status')await loadStatus();
  else if(tab==='llm')await loadLLM();
  else if(tab==='quality')await loadQuality();
  else if(tab==='activity')await loadActivity();
  else if(tab==='workflow')await loadWorkflow();
  else if(tab==='problems')await loadProblems();
  else if(tab==='report')await loadSystemReport();
  else if(tab==='logs')await loadLogs();
  else if(tab==='security')await loadSecurity();
  else if(tab==='compliance')await loadCompliance();
  else if(tab==='setup')await loadSetupWizard();
  else if(tab==='settings'){if(await loadSettings(true)===false)return;}
  else if(tab==='selfcheck')await loadSelfCheck();
  document.getElementById('last-refresh').textContent=ts();
 }catch(e){console.error('Tab load failed:',tab,e)}
}

let setupHostControl=false;
let setupRuntimeMode='';
let setupTransition=false;

async function transitionSetup(operation,out){
 const send=()=>apiFetch('/api/v1/setup/host-transition',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({operation})});
 const response=await send(),receipt=await response.json();

 if(!response.ok)throw new Error(receipt.error||'Hostübergabe abgewiesen.');
 setupTransition=true;
 out.textContent=operation==='setup'?'Die Installation bereitet das Speichern vor …':'Die Installation übernimmt die geprüften Werte …';
 try{
  for(let retry=0;retry<150;retry++){
   await new Promise(resolve=>setTimeout(resolve,2000));
   let state;
   try{
    const r=await fetch('/api/v1/setup/status',{credentials:'same-origin',cache:'no-store'});
    if(!r.ok)continue;
    state=await r.json();
   }catch{continue;}
   if(state.host_result===receipt.request+' failed')throw new Error('Hostübergabe fehlgeschlagen. Auf dem Host sudo cat /var/lib/samuel-installer/control-host.log ausführen.');
   if(state.host_result===receipt.request+' done'&&state.configuration?.mode===(operation==='start'?'production':'setup')){
    setupRuntimeMode=state.configuration.mode;return;
   }
  }
  throw new Error('Zeitüberschreitung. Die Einrichtung erneut öffnen und den Dienstzustand prüfen.');
 }finally{setupTransition=false;}
}
async function submitSetup(action,payload,out){
 const write=setupHostControl&&!['check-repository','check-model'].includes(action);
 if(write&&setupRuntimeMode==='production')await transitionSetup('setup',out);
 let response;
 try{
  response=await apiFetch('/api/v1/setup/'+action,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});
  // Read the body before a host handoff can interrupt the service.
  if(write)await response.clone().text();
 }finally{
  if(write&&setupRuntimeMode==='setup')await transitionSetup('start',out);
 }
 return response;
}
let setupLoaded=false;
let setupWritable=false;
let setupStartFollowing=false;
function setupValue(id){return document.getElementById(id).value.trim()}
async function checkInstalledProject(button){
 await showTab('selfcheck');
 await runDiagnostic(button,'doctor');
 await runDiagnostic(button,'models');
}
async function openInstalledSettings(){
 await showTab('settings');
 document.getElementById('set-llm-config')?.scrollIntoView();
}
async function loadSetupWizard(){
 if(setupTransition)return;
 setupWritable=false;
 document.getElementById('setup-fields').disabled=document.getElementById('setup-completion').disabled=true;
 document.getElementById('setup-save').disabled=true;
 const r=await apiFetch('/api/v1/setup/status');
 const status=document.getElementById('setup-status');
 if(r.status===403){status.textContent=authMode==='local_identity'?'Dein Konto hat kein Leserecht für die Einrichtung.':'Einrichtung ohne bestehenden API-Key ist nur ueber localhost erlaubt.';return}
 if(r.status===401){status.textContent=authMode==='local_identity'?'Bitte erneut am Dashboard anmelden.':'Zur Aenderung ist der bestehende Dashboard-API-Key erforderlich.';return}
 if(!r.ok){status.textContent='Setup-Status konnte nicht geladen werden.';return}
 const d=await r.json(),v=d.values||{},configuration=d.configuration||{};
 setupHostControl=d.host_control===true;setupRuntimeMode=configuration.mode;
 setupWritable=(configuration.writable===true||setupHostControl)&&d.can_configure!==false;
 const resume=document.getElementById('setup-resume-host');
 resume.hidden=!(setupHostControl&&configuration.mode==='setup');
 resume.onclick=async()=>{try{await transitionSetup('start',status);await loadSetupWizard();}catch(e){status.textContent=e.message;}};
 document.getElementById('setup-fields').disabled=document.getElementById('setup-completion').disabled=!setupWritable;
 status.textContent=d.first_run?'Ersteinrichtung ist noch nicht abgeschlossen.':'Grundkonfiguration ist vorhanden; leere Geheimnisfelder bleiben unveraendert.';
 document.getElementById('setup-providers-saved').textContent='Vorhandene Zugänge · '+((v.configured_providers||[]).join(', ')||'keine');
 const requiredSource=v.scm_required_status_context_source==='configured'?'konfiguriert':(v.scm_required_status_context_source==='shipped_default'?'ausgelieferter Default':'ungueltig');
 status.textContent+=' Required-Check-Soll: '+(v.scm_required_status_context||'-')+' (Quelle: '+requiredSource+').';
 status.textContent+=setupWritable?' Schreibmodus aktiv; gespeicherte Änderungen benötigen einen Neustart.':' Konfiguration eingefroren: Produktionsdienst stoppen; mit derselben Konfiguration das lokale Dashboard ausdrücklich mit --configuration-mode setup starten; prüfen und speichern; Setup beenden; Produktionsruntime neu erzeugen; gespeicherte/wirksame Werte und Produktions-Freeze prüfen. Details: Installationsanleitung Abschnitt 4.3.';
 const project=d.project||{};
 const managed=d.managed_project===true && project.registered!==true;
 if(d.can_configure===false)status.textContent='Dein Konto kann das Projekt ansehen. Für die Einrichtung mit einem Admin-Konto anmelden.';
 const failedStart=d.managed_start_result?managedStartFailure(d):'';
 const waitingForStart=(managed&&d.managed_start_pending)||d.managed_start_result?.status==='running';
 const retry=managed&&d.managed_start_retry===true&&!waitingForStart&&setupWritable;
 document.getElementById('setup-refresh').hidden=!(waitingForStart||(failedStart&&!retry));
 if(waitingForStart||(failedStart&&!retry)){
  setupWritable=false;document.getElementById('setup-fields').disabled=document.getElementById('setup-completion').disabled=true;resume.hidden=true;
  const out=document.getElementById('setup-result');
  if(failedStart){status.textContent=failedStart;out.textContent=failedStart;}
  else if(out.dataset.managedStartUnconfirmed===(d.managed_start_request||'-'))status.textContent=out.textContent;
  else{
   status.textContent='Einrichtung bereits übergeben. Der Installer prüft den Betriebsstart.';
   followManagedStart(out,d.managed_start_request);
  }
 }
 if(managed&&setupWritable){
  status.textContent=retry?'Der Betriebsstart ist vor der Registrierung fehlgeschlagen. Angaben prüfen und mit „Prüfen und starten“ erneut übergeben.':'Mit „Prüfen und starten“ übergibst du die Einrichtung an den Dockerhost.';
  if(retry)document.getElementById('setup-result').textContent=d.managed_start_result?.reason||'';
 }
 const inProduction=!waitingForStart && !failedStart && configuration.mode==='production' && (project.registered===true||(!d.oci_project_registration&&!d.first_run&&d.llm_configured));
 document.getElementById('setup-completed').hidden=!inProduction;
 document.getElementById('setup-intro').hidden=!setupWritable||inProduction||(!managed&&!d.first_run);
 document.getElementById('setup-fields').hidden=false;
 const accounts=document.getElementById('setup-operator-account');
 accounts.hidden=!d.can_manage_accounts;
 if(inProduction){
  document.getElementById('setup-manual-labels').hidden=true;
  const response=await apiFetch('/api/v1/dashboard/health');
  const health=response.ok?await response.json():{};
  const report=health.qualification?.doctor, maintenance=configuration.session?.phase==='maintenance';
  const complete=health.operation==='ready';
  document.getElementById('setup-switch-account').hidden=!complete||!d.can_manage_accounts;
  status.textContent=complete?'Einrichtung abgeschlossen. Du kannst als Admin weiterarbeiten oder das Konto wechseln.':
   (maintenance?'Betriebsstart ausstehend. Das Installationsprotokoll auf dem Dockerhost prüfen.':
    'Dienst gestartet. '+doctorMessage(report)+(health.healthy?'':' Dienstprüfung offen.')+' Wähle „Projekt und Modellzugänge prüfen“.');
 }
 if(inProduction&&setupHostControl&&document.getElementById('setup-switch-account').hidden)status.textContent+=' Beim Speichern startet der Dienst im Leerlauf mit den geänderten Werten neu.';
 if(d.can_configure===false&&!failedStart)status.textContent='Zum Bearbeiten melde dich als Admin an.';
 document.getElementById('setup-managed-branch').hidden=!managed;
 document.getElementById('setup-manual-labels').hidden=managed||!setupWritable||d.first_run;
 document.getElementById('setup-managed-location').hidden=!managed;
 document.getElementById('setup-label-choice').hidden=!setupWritable;
 document.querySelectorAll('[data-manual-setup]').forEach(el=>el.hidden=managed);
 document.querySelectorAll('[data-oci-only]').forEach(el=>el.hidden=!d.oci_project_registration);
 document.querySelectorAll('[data-native-only]').forEach(el=>el.hidden=Boolean(d.oci_project_registration));
 document.getElementById('setup-legacy-key').hidden=authMode==='local_identity';
 document.getElementById('setup-project-root-label').hidden=managed;
 document.getElementById('setup-save').textContent=managed?'Prüfen und starten':'Prüfen und speichern';
 if(project.remediation)status.textContent+=' '+project.detail+' '+project.remediation;
 if(project.reason_code==='project_origin_mismatch')status.textContent+=' Die Arbeitskopie und das gewählte Repository gehören nicht zusammen.';
 document.getElementById('setup-project-root').readOnly=project.registered===true;
 document.getElementById('setup-project-preparation').style.display=!managed&&d.oci_project_registration===true&&project.registered!==true?'':'none';
 const preparation=d.project_preparation||{},request=preparation.request||{};
 if(!managed&&project.registered!==true&&preparation.status==='prepared')status.textContent+=' Projektangaben vorbereitet; Hostprüfung und ausdrückliche Operatorregistrierung stehen aus.';
 if(preparation.status==='invalid')status.textContent+=' Gespeicherte Projektvorbereitung ungültig; vor dem Operator-Start prüfen.';
 document.getElementById('setup-project-host').disabled=project.registered===true;
 document.getElementById('setup-project-revision').disabled=project.registered===true;
 status.className=d.first_run?'warn-item':'section';
 document.getElementById('setup-save').disabled=!setupWritable||document.querySelectorAll('.setup-provider[disabled]').length>0;
 if(!setupLoaded){
  const access=document.getElementById('setup-access');
  access.textContent=d.dashboard_access||'';access.hidden=!access.textContent;
  document.getElementById('setup-port-help').textContent=d.oci_project_registration?'Der Hostinstaller bindet diesen Port. Bei der Installation mit --port wählbar.':'Diesen Port legt der Startbefehl des laufenden Dashboards mit --port fest.';
  const fields={
   'setup-scm-provider':v.scm_provider,'setup-scm-url':v.scm_url,'setup-scm-repo':v.scm_repo,
   'setup-scm-required-status-context':v.scm_required_status_context,
   'setup-local-project-execution':v.local_project_execution,
   'setup-scm-user':v.scm_user,'setup-scm-bot-user':v.scm_bot_user,
   'setup-log-level':v.log_level,'setup-project-root':v.project_root||request.container_target,'setup-dashboard-port':d.dashboard_host_port||v.dashboard_port,'setup-timezone':v.timezone,
   'setup-project-host':request.host_source,'setup-project-revision':request.initial_revision,
   'setup-llm-provider':v.llm_provider,'setup-llm-base-url':v.llm_base_url
  };
  Object.entries(fields).forEach(([id,value])=>{if(value!==undefined&&value!==null)document.getElementById(id).value=value});
  setupLoaded=true;
  updateSetupProvider();
 }
}
function resetCiPreview(){
 const create=document.getElementById('setup-ci-create');
 create.hidden=true;delete create.dataset.preview;
 document.getElementById('setup-ci-diff').textContent='';
 document.getElementById('setup-ci-result').textContent='';
}
async function prepareCi(button,create){
 const submit=document.getElementById('setup-ci-create'),out=document.getElementById('setup-ci-result');
 const payload={scm_provider:setupValue('setup-scm-provider'),scm_url:setupValue('setup-scm-url'),
  scm_token:setupValue('setup-scm-token'),scm_repo:setupValue('setup-scm-repo'),
  ci_runner:setupValue('setup-ci-runner'),ci_preview:create?submit.dataset.preview:''};
 if(create&&!payload.ci_preview)return;
 button.disabled=true;
 try{
  const r=await submitSetup('propose-ci',payload,out);
  const data=await r.json();
  resetCiPreview();
  if(!r.ok){out.textContent=(data.errors||[data.error||'Vorschlag fehlgeschlagen']).join(' · ');return;}
  const p=data.proposal;
  document.getElementById('setup-ci-diff').textContent=p.diff;
  if(p.pr_number){
   out.textContent='Vorschlag im Repository · '+p.pr_state+' · ';
   const link=document.createElement('a');link.textContent='Pull Request #'+p.pr_number;
   if((p.pr_url||'').startsWith('https://')||(p.pr_url||'').startsWith('http://')){link.href=p.pr_url;link.rel='noopener noreferrer';link.target='_blank';}
   out.appendChild(link);return;
  }
  submit.dataset.preview=p.preview;submit.hidden=false;
  out.textContent='Neue Datei auf einem eigenen Branch. Ziel ist '+p.base+' bei '+p.revision.slice(0,12)+'.';
 }catch{out.textContent='Verbindung unterbrochen. Prüfe den Vorschlagsbranch im Repository und wiederhole die Vorschau.';}
 finally{button.disabled=false;}
}
function addSetupProvider(){
 const rows=document.getElementById('setup-extra-rows');
 rows.append(document.getElementById('setup-extra-template').content.cloneNode(true));
 updateSetupProvider();
}
function updateSetupProvider(){
 const provider=setupValue('setup-llm-provider');
 const local=provider==='ollama'||provider==='lmstudio',manual=provider==='manual';
 document.getElementById('setup-cloud-key').hidden=local||manual;
 document.getElementById('setup-local-url').hidden=!local;
 document.getElementById('setup-provider-save').hidden=manual;
 const rows=document.getElementById('setup-extra-rows');
 const available=rows.querySelector('select').options.length-1-(local||manual?0:1);
 document.getElementById('setup-add-provider').disabled=rows.childElementCount>=available;
}
function changeSetupProvider(select){
 const row=select.closest('.setup-provider');
 row.querySelector('input[type=password]').value='';
 row.querySelector('[role=status]').textContent='';
 if(select.id==='setup-llm-provider'){
  document.getElementById('setup-llm-base-url').value='';
  updateSetupProvider();
 }
}
for(let i=0;i<3;i++)addSetupProvider();
async function checkSetupSection(button,action){
 const repository=action==='check-repository';
 const row=repository?null:button.closest('.setup-provider');
 const out=row?row.querySelector('[role=status]'):document.getElementById('setup-repository-feedback');
 const status=document.getElementById('setup-status');
 out.className='err';
 const payload=repository?{
  scm_provider:setupValue('setup-scm-provider'),scm_url:setupValue('setup-scm-url'),
  scm_token:setupValue('setup-scm-token'),scm_repo:setupValue('setup-scm-repo'),
  scm_required_status_context:setupValue('setup-scm-required-status-context')||undefined
 }:{};
 if(row){
  const select=row.querySelector('select'),provider=select.value;
  if(!provider){out.textContent='Wähle zuerst einen Anbieter.';return;}
  if(Array.from(document.querySelectorAll('.setup-provider select')).some(other=>other!==select&&other.value===provider)){
   out.textContent='Dieser Anbieter ist bereits in einer anderen Zeile ausgewählt.';return;
  }
  payload.llm_provider=provider;
  if(provider==='ollama'||provider==='lmstudio')payload.llm_base_url=setupValue('setup-llm-base-url');
  else{
   payload.llm_api_key=row.querySelector('input[type=password]').value.trim();
   if(!payload.llm_api_key){out.textContent='Gib den API-Key für diesen Anbieter ein.';return;}
  }
  document.querySelectorAll('.setup-provider').forEach(group=>group.disabled=true);
  document.getElementById('setup-save').disabled=true;
 }
 button.disabled=true;out.className='';out.textContent='Zugang wird geprüft …';
 try{
  const response=await submitSetup(action,payload,out);
  const data=await response.json();
  if(!response.ok){out.className='err';const message=(data.errors||[data.error||'Prüfung fehlgeschlagen']).join(' · ');out.textContent=message;status.textContent=message;return;}
  if(repository){
   resetCiPreview();document.getElementById('setup-ci-proposal').hidden=data.probe?.python_ci_available!==true;
   const missing=data.probe?.missing_labels;
   out.className=missing?.length||data.probe?.ci_runner?.status==='warn'?'warn':'ok';
   out.textContent='Repository erreichbar.'+(Array.isArray(missing)?(missing.length?' Fehlende Workflow-Labels · '+missing.join(', ')+'. Unter „Weitere Projekteinstellungen“ kannst du sie anlegen lassen.':' Alle vorgesehenen Workflow-Labels sind vorhanden.'):' Labelbestand nicht geprüft.');
   const probe=data.probe||{};
   if(probe.python_ci_available)out.textContent+=' Eine CI-Vorlage findest du unter „Weitere Projekteinstellungen“.';
   if(Array.isArray(probe.workflow_files))out.textContent+=probe.workflow_files.length?' Vorhandene CI-Dateien · '+probe.workflow_files.join(', '):' Keine Actions-Datei gefunden. Bei externer CI deren Prüfnamen eintragen.';
   if(probe.branch_rule)out.textContent+=' Branchschutz ('+(probe.default_branch||'Standardbranch')+') · '+({present:'Regel vorhanden. Doctor prüft die Merge-Vorgaben.',unconfirmed:'Regel nicht bestätigt. Vor dem Merge im Repository prüfen.',unreadable:'Regel mit diesem Zugang nicht auslesbar.'}[probe.branch_rule]);
   document.getElementById('setup-error-scm').hidden=true;
   const runner=probe.ci_runner;
   if(runner){
    const line=document.createElement('p');line.className=runner.status==='fail'?'err':runner.status==='ok'?'ok':'warn';
    if(runner.status==='fail')out.className='warn';
    line.textContent=runner.name+' · '+({ok:'OK',warn:'Hinweis',fail:'Handlung erforderlich'}[runner.status])+' · '+runner.detail+' '+(runner.fix||'');
    out.appendChild(line);
   }


  }else{
   const key=row.querySelector('input[type=password]');
   key.value='';
   out.className='ok';out.textContent=payload.llm_provider+' · Zugang gespeichert.';
   await loadSetupWizard();
  }
  status.textContent=out.textContent;
 }catch{out.className='err';out.textContent='Prüfung unterbrochen. Verbindung prüfen und erneut versuchen.';status.textContent=out.textContent;}
 finally{
  button.disabled=false;
  if(row){
   document.querySelectorAll('.setup-provider').forEach(group=>group.disabled=false);
   document.getElementById('setup-save').disabled=!setupWritable;
  }
 }
}
async function saveSetupWizard(acknowledgeCiRunner=false){
 const button=document.getElementById('setup-save'),out=document.getElementById('setup-result'),keyBox=document.getElementById('setup-new-key');
 out.className='err';
 if(!setupWritable){out.textContent='Nicht gespeichert: Konfiguration ist im Produktionsmodus eingefroren.';return;}
 button.disabled=true;document.getElementById('setup-fields').disabled=document.getElementById('setup-completion').disabled=true;out.className='';out.textContent='Repository und Modellzugang werden geprüft …';keyBox.style.display='none';
 for(const section of ['project','scm','llm'])document.getElementById('setup-error-'+section).hidden=true;
 const payload={
  scm_provider:setupValue('setup-scm-provider'),scm_url:setupValue('setup-scm-url'),scm_repo:setupValue('setup-scm-repo'),
  scm_required_status_context:setupValue('setup-scm-required-status-context'),
  local_project_execution:setupValue('setup-local-project-execution')==='true',
  scm_user:setupValue('setup-scm-user'),scm_bot_user:setupValue('setup-scm-bot-user')||setupValue('setup-scm-user'),scm_token:setupValue('setup-scm-token'),
  project_root:setupValue('setup-project-root'),log_level:setupValue('setup-log-level'),dashboard_port:setupValue('setup-dashboard-port'),timezone:setupValue('setup-timezone'),
  project_host_source:document.getElementById('setup-project-host').disabled?'':setupValue('setup-project-host'),
  managed_start:document.getElementById('setup-managed-branch').hidden===false,sync_project_labels:document.getElementById('setup-label-choice').hidden===false&&document.getElementById('setup-create-labels').checked===true,project_branch:setupValue('setup-project-branch'),
  project_initial_revision:document.getElementById('setup-project-revision').disabled?'':setupValue('setup-project-revision'),
  llm_provider:setupValue('setup-llm-provider'),llm_base_url:setupValue('setup-llm-base-url'),
  llm_api_key:setupValue('setup-llm-api-key'),dashboard_api_key:setupValue('setup-dashboard-api-key'),
  acknowledge_ci_runner:acknowledgeCiRunner===true,
  allow_unverified:document.getElementById('setup-allow-unverified').checked
 };
 try{
  const r=await submitSetup('configure',payload,out);
  const d=await r.json();
  if(!r.ok){
   if(r.status===401||r.status===403||d.code==='configuration_frozen'||(d.configuration&&d.configuration.writable!==true))setupWritable=false;
   out.className=d.setup_persisted?'warn':'err';
   out.textContent=(d.setup_persisted?'Gespeichert, Betrieb noch nicht gestartet: ':'Nicht gespeichert: ')+(d.errors||[d.error||'unbekannter Fehler']).join(' | ')+'. Bitte die angegebenen Werte korrigieren.';
   let feedback=out;
   if(d.section==='account'){document.getElementById('setup-operator-account').open=true;feedback=document.getElementById('setup-operator-status');feedback.textContent=d.error;document.getElementById('identity-new-username').focus();}
   if(['project','scm','llm'].includes(d.section)){
    document.getElementById(d.section==='llm'?'setup-model':'setup-repository').open=true;
    feedback=document.getElementById('setup-error-'+d.section);feedback.textContent=out.textContent;feedback.hidden=false;
   }
   if(d.section==='scm'&&d.probes?.scm?.valid&&d.probes.scm.ci_runner?.status==='fail'){
    const proceed=document.createElement('button');proceed.type='button';
    proceed.textContent='Einrichtung mit offenem CI-Nachweis fortsetzen';
    proceed.onclick=()=>saveSetupWizard(true);feedback.appendChild(document.createElement('br'));feedback.appendChild(proceed);
   }
   feedback.focus({preventScroll:true});feedback.scrollIntoView({block:'nearest'});showToast(d.setup_persisted?'Betriebsstart ausstehend':'Setup nicht gespeichert','err');return
  }
  const effective=d.api_key||payload.dashboard_api_key;
  if(effective&&authMode==='legacy_api_key')sessionStorage.setItem('apiKey',effective);
  if(d.api_key&&authMode==='legacy_api_key'){keyBox.textContent='Neuer Dashboard-API-Key (nur jetzt sichtbar): '+d.api_key+' — bitte sicher speichern.';keyBox.style.display='block'}
  const probes=Object.entries(d.probes||{}).map(([name,p])=>name+': '+(p.valid?'OK':'FEHLER')+' ('+(p.detail||'-')+')').join(' · ');
  out.className=Object.values(d.probes||{}).some(p=>p.valid===false)?'err':'ok';
  out.textContent='Gespeichert. Neustart erforderlich, damit SCM/LLM-Adapter und Zeitzone die neue Konfiguration übernehmen.'+(d.project_preparation_cleared?' Die unregistrierte Projektvorbereitung wurde verworfen.':'')+(d.project_prepared?' Die Projektbindung ist nur vorbereitet. Beim ausgegebenen Operator-Production-Start die Hostprüfung und Registrierung ausdrücklich bestätigen.':'')+(probes?' '+probes:'');
  if(setupHostControl)out.textContent='Konfiguration gespeichert und im gestarteten Dienst wirksam. '+probes;
  if(d.native_dashboard_restart)out.textContent='Konfiguration gespeichert. Beende das Setup-Dashboard im Terminal mit Strg+C. Starte dort denselben Dashboard-Befehl mit --configuration-mode production. Host, Port und Konfigurationspfad beibehalten. Öffne danach Diagnose → Projekt erneut prüfen.';
  if(payload.managed_start){out.className='';out.textContent='Projekt geprüft. Der Installer startet den Betrieb. Das Dashboard ist nach dem Neustart unter derselben Adresse erreichbar.';}
  if(d.probes?.execution?.detail)out.textContent+=' '+d.probes.execution.detail;
  if(d.project_preparation_cleared){['setup-project-host','setup-project-root','setup-project-revision'].forEach(id=>document.getElementById(id).value='');}
  ['setup-scm-token','setup-llm-api-key','setup-dashboard-api-key'].forEach(id=>document.getElementById(id).value='');
  showToast('Setup sicher gespeichert','ok');
  if(payload.managed_start){
   document.getElementById('setup-refresh').hidden=false;
   setupWritable=false;button.disabled=true;
   await followManagedStart(out);
  }else{await loadSetupWizard()}
 }catch(e){out.textContent='Netzwerkfehler: '+e;out.focus({preventScroll:true});out.scrollIntoView({block:'nearest'});showToast('Setup fehlgeschlagen','err')}
 finally{button.disabled=!setupWritable;document.getElementById('setup-fields').disabled=document.getElementById('setup-completion').disabled=!setupWritable}
}

async function followManagedStart(out,request=''){
 if(setupStartFollowing)return;
 setupStartFollowing=true;
 try{
  const progress='Einstellungen gespeichert. Der Dockerhost prüft das Projekt und startet den Betrieb im Hintergrund.';
  document.getElementById('setup-status').textContent=out.textContent=progress;
  let attempts=0,losses=0;
  // Allow slow observed starts, but do not wait forever for a lost installer.
  while(currentTab==='setup'&&attempts<180&&losses<30){
   await new Promise(resolve=>setTimeout(resolve,attempts++ < 6 ? 3000 : 10000));
   if(currentTab!=='setup')return;
   if(attempts===20)out.textContent='Der Start dauert noch an. Der Fortschritt steht im Installationsprotokoll auf dem Dockerhost. Dieses Fenster prüft den Betriebsstatus weiter.';
   losses++;
   try{
    const response=await apiFetch('/api/v1/setup/status',{cache:'no-store',signal:AbortSignal.timeout(10000)});
    if(!response.ok){if(response.status===403){managedStartUnconfirmed(out,request,'Betriebsstatus mit einem berechtigten Konto prüfen.');return;}continue;}
    const state=await response.json();
    if(!state||typeof state!=='object')continue;
    losses=0;
    if(!request&&/^[0-9a-f]{64}$/.test(state.managed_start_request||''))request=state.managed_start_request;
    if(state.managed_start_retry===true&&(!request||request===state.managed_start_request)){await loadSetupWizard();return;}
    const failure=managedStartFailure(state,request);
    if(failure){
     out.textContent=failure;document.getElementById('setup-status').textContent=failure;
     document.getElementById('setup-refresh').hidden=false;
     return;
    }
    if(request&&state.managed_start_request&&state.managed_start_request!==request)continue;
    if(state.managed_start_result?.status==='running'||state.configuration?.session?.phase==='maintenance'){
     if(attempts<20)document.getElementById('setup-status').textContent=out.textContent=progress;
     continue;
    }
    if(state.configuration?.mode!=='production'||!state.project?.registered||!state.project.passed)continue;
    const health=await apiFetch('/api/v1/dashboard/health',{cache:'no-store',signal:AbortSignal.timeout(10000)});if(!health.ok)continue;
    const data=await health.json();
    const observed=data.data||data;
    if(observed.healthy===true&&currentTab==='setup'){
     out.textContent='Betrieb gestartet. Das Projekt ist registriert.';await loadSetupWizard();return;
    }
   }catch{/* Compose restarts the service during handoff. */}
  }
  if(currentTab==='setup')managedStartUnconfirmed(out,request,'Installationsprotokoll auf dem Dockerhost prüfen. Bei unterbrochenem Start denselben Installer erneut ausführen. Bis zur Klärung bleibt die Einrichtung gesperrt.');
 }finally{setupStartFollowing=false;}
}
function managedStartUnconfirmed(out,request,detail){
 out.textContent='Abschluss nicht bestätigt. '+detail;
 out.dataset.managedStartUnconfirmed=request||'-';
 document.getElementById('setup-status').textContent=out.textContent;
}
function managedStartFailure(state,request=state.managed_start_request){
 const result=state.managed_start_result;
 if(!/^[0-9a-f]{64}$/.test(request||'')||state.managed_start_request!==request||result?.kind!=='installation'||result.request!==request||result.status!=='failed')return '';
 return 'Installation fehlgeschlagen: '+result.reason+' ('+result.code+'). Auf dem Dockerhost das Installationsprotokoll prüfen. Bei unterbrochener Übergabe denselben Installer erneut ausführen.';
}

async function checkFirstRun(){
 try{
  const r=await apiFetch('/api/v1/setup/status');
  if(!r.ok)return;
  const d=await r.json();setupNavigation(authMode!=='local_identity'||d.can_manage_accounts===true);if(d.can_configure!==false&&d.configuration?.writable&&(d.first_run||(d.managed_project&&!d.project?.registered))&&currentTab!=='setup')showTab('setup');
 }catch(e){}
}

function auditWriterLabel(status){
 return ({written:'Letzter Write erfolgreich',degraded:'Hauptpfad gestört, Ersatzpfad genutzt',loss_detected:'Ereignisverlust festgestellt',stale:'Veraltete Beobachtung',unknown:'Nicht aktuell geprüft'})[status]||'Nicht aktuell geprüft';
}
function renderAuditWriter(writer){
 const status=writer.status||'unknown';
 const cls=status==='loss_detected'?'err':status==='written'?'ok':'warn';
 let html='<div class="health-row"><span>JSONL-Schreibbeobachtung</span><span class="'+cls+'">'+esc(auditWriterLabel(status))+'</span></div>';
 (writer.writers||[]).forEach(row=>{
  const facts=row.summary||{};const failure=facts.last_failure||{};
  html+='<div class="health-row"><span>'+esc((facts.writer_id||'').slice(0,19))+' · '+esc(fmtTime(row.checked_at))+'</span><span>'+esc(auditWriterLabel(row.status))+'</span></div>';
  html+='<div class="health-row"><span>Letzter Vorgang: '+esc(facts.last_write||'not_checked')+'</span><span>Ersatzpfad '+fmt(facts.fallback_events||0)+' · verloren '+fmt(facts.lost_events||0)+' · unbestätigte Shutdowns '+fmt(facts.unconfirmed_shutdowns||0)+'</span></div>';
  if(failure.state)html+='<div class="health-row"><span>Letzter Befund</span><span>'+esc(failure.state)+' · '+esc(failure.primary_error||'')+' · '+esc(failure.fallback_error||'')+'</span></div>';
 });
 return html+'<p class="muted">Schreibbeobachtung und frühere Verluste. Kettenintegrität separat mit audit verify prüfen; erfolgreiche Writes belegen keine Vollständigkeit.</p>';
}

async function loadStatus(){
 const[status,health]=await Promise.all([
  apiFetch('/api/v1/dashboard/status'),apiFetch('/api/v1/dashboard/health')
 ]);
 const note=document.getElementById('s-access-note'),content=document.getElementById('s-status-content');
 const unavailable=!status.ok||!health.ok;
 note.hidden=!unavailable;content.hidden=unavailable;
 if(unavailable){
  note.textContent=status.status===403||health.status===403?'Für die Statusansicht ist eine Rolle mit Leserecht erforderlich.':'Der Status lässt sich gerade nicht laden.';
  return;
 }
 const[sr,hr]=await Promise.all([status.json(),health.json()]);
 const hd=hr.data||hr;
 const build=sr.build||{};
 const productVersion=document.getElementById('product-version');
 if(productVersion&&(build.product_version||sr.product_version))productVersion.textContent=build.product_version||sr.product_version;
 const buildRevision=document.getElementById('build-revision');
 if(buildRevision){
  const revision=build.revision||'';
  buildRevision.textContent=revision?' · '+revision.slice(0,12)+(build.dirty?' dirty':''):'';
  buildRevision.title=revision?('Build-Revision: '+revision+(build.dirty?' (dirty)':'')):'Build-Revision nicht verfügbar';
 }
 const modeEl=document.getElementById('s-mode');
 const watch=hd.watch,watchStatus=document.getElementById('watch-status'),toggle=document.getElementById('watch-toggle');
 if(watchStatus&&toggle){
  const labels={manual:'Manueller Betrieb',starting:'Dienst startet',running:'Aktiv · wartet auf markierte Issues',scanning:'Scan läuft',scan_failed:'Letzter Scan mit Fehler · Diagnose und Logs prüfen',busy:'Ein anderer Watch-Prozess läuft',stopping:'Wird nach dem aktiven Arbeitsschritt beendet',error:'Dienst gestört · Logs prüfen'};
  watchStatus.textContent=watch?(labels[watch.state]||'Dienstzustand erneut prüfen')+(watch.last_scan?' · Letzter Scan '+fmtTime(watch.last_scan):''):'Im Betriebsdashboard verfügbar.';
  toggle.hidden=!watch||!currentActor?.roles?.includes('administrator');
  if(watch){toggle.textContent=watch.enabled?'Automatik ausschalten':'Issues mit ready-for-agent automatisch bearbeiten';
   toggle.onclick=async()=>{toggle.disabled=true;try{
    const response=await apiFetch('/api/v1/dashboard/watch',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({enabled:!watch.enabled})});
    if(response.ok)await loadStatus();else watchStatus.textContent=(await response.json()).error||'Startart konnte nicht geändert werden.';
   }catch{watchStatus.textContent='Dienstverbindung prüfen.';}finally{toggle.disabled=false;}};
  }
 }
 const ready=hd.operation==='ready';
 modeEl.textContent=({ready:'Bereit',setup:'Einrichtung offen',pending:'Übernahme ausstehend',check:'Prüfung erforderlich'})[hd.operation]||'Prüfung erforderlich';
 modeEl.className='val '+(ready?'ok':'warn');
 const scm=document.getElementById('s-scm');
 const observed=hd.technical_health?.current?hd.checks?.scm:undefined;
 scm.textContent=observed===true?'Repository erreichbar':observed===false?'Repositoryprüfung fehlgeschlagen':'Noch nicht geprüft';
 scm.className='val '+(observed===true?'ok':observed===false?'err':'warn');
 const next=document.getElementById('status-next');
 if(ready){
  next.innerHTML='<strong>Bereit für den ersten Auftrag.</strong> Auf dem Dockerhost: <code>samuel run ISSUE</code>. Bei manueller Installation den installierten CLI-Pfad verwenden. ISSUE durch die Nummer im Zielrepository ersetzen.';
 }else{
  next.innerHTML='<button onclick="showTab(\\'selfcheck\\')">Projektprüfung öffnen</button>';
 }
 const healthy=hd.healthy;
 const hEl=document.getElementById('s-health');
 hEl.textContent=healthy?'OK':'Fehler';hEl.className='val '+(healthy?'ok':'err');
 document.getElementById('s-audit-writer').innerHTML=renderAuditWriter(hd.audit_writer||{status:sr.audit_writer||'unknown'});
 const checks=hd.checks||{};
 const llmOk=checks.llm;
 const lEl=document.getElementById('s-llm');
 if(llmOk===undefined){lEl.textContent='N/A';lEl.className='val warn'}
 else{lEl.textContent=llmOk?'OK':'Fehler';lEl.className='val '+(llmOk?'ok':'err')}
 // #277: Recovered Issues — Self-Healing-Indikator
 const recEl=document.getElementById('s-recovered');
 if(recEl){const rc=sr.recovered_count||0;recEl.textContent=fmt(rc);recEl.className='val '+(rc>0?'ok':'');}
 const hDiv=document.getElementById('s-health-details');hDiv.innerHTML='';
 for(const[k,v]of Object.entries(checks)){
  hDiv.innerHTML+='<div class="health-row"><span><span class="dot '+(v?'g':'r')+'"></span>'+esc(k)+'</span><span>'+(v?'OK':'FAIL')+'</span></div>';
 }
 const retention=hd.retention||{};const rDiv=document.getElementById('s-retention');rDiv.innerHTML='';
 if(retention.status!=='available'){
  rDiv.innerHTML='<div class="health-row"><span>Status</span><span class="warn">Nicht geprüft</span></div>';
 }else{
  const stopped=retention.retention_emergency_stop===true;
  rDiv.innerHTML+='<div class="health-row"><span>Not-Aus</span><span class="'+(stopped?'warn':'ok')+'">'+(stopped?'Aktiv':'Freigegeben')+'</span></div>';
  rDiv.innerHTML+='<div class="health-row"><span>Pending Review</span><span>'+fmt(retention.pending_review_count||0)+'</span></div>';
  (retention.categories||[]).forEach(c=>{
   const binding=[c.category_digest,c.profile_role_digest,c.evidence_digest].filter(Boolean).join(' · ');
   const grant=[c.grant_cutoff_utc,c.activated_at].filter(Boolean).map(fmtTime).join(' / ');
   rDiv.innerHTML+='<div class="health-row"><span>'+esc(c.category)+' · '+esc(c.effective_mode)+'</span><span title="'+esc(binding)+'">'+esc(binding)+(grant?' · '+esc(grant):'')+'</span></div>';
  });
  const last=retention.last_execution;
  rDiv.innerHTML+='<div class="health-row"><span>Letzte Wirkung</span><span>'+(last?(esc(last.category)+' · '+fmt(last.deleted_count)+' · '+esc(fmtTime(last.executed_at))+' · '+esc(last.plan_digest)):'Keine')+'</span></div>';
 }
 const m=sr.metrics||{};
 const counts=m.counts||{},errors=m.errors||{},tms=m.total_ms||{};
 const keys=new Set([...Object.keys(counts),...Object.keys(errors)]);
 const tb=document.getElementById('s-activity');tb.innerHTML='';
 [...keys].forEach(k=>{const c=counts[k]||0,e=errors[k]||0,a=c?(tms[k]||0)/c:0;
  tb.innerHTML+='<tr><td>'+esc(k)+'</td><td>'+c+'</td><td class="'+(e?'err':'')+'">'+e+'</td><td>'+a.toFixed(1)+'</td></tr>';
 });
 if(!keys.size)tb.innerHTML='<tr><td colspan="4" class="empty">Keine Events</td></tr>';
 const tilesDiv=document.getElementById('s-tiles');tilesDiv.innerHTML='';
 (sr.tiles||[]).forEach(t=>{
  const cls=t.kind==='ok'?'ok':t.kind==='warn'?'warn':t.kind==='err'?'err':'';
  tilesDiv.innerHTML+='<div class="card"><h3>'+esc(t.label||'-')+'</h3><div class="val '+cls+'" style="font-size:1rem">'+esc(String(t.value||'-'))+'</div><div style="font-size:.7rem;color:var(--muted);margin-top:.25rem">'+esc(t.detail||'')+'</div></div>';
 });
 const resume=sr.resume||{};
 const resumeState=resume.enabled?'aktiv':(resume.reconcile_required?'Reconcile':'deaktiviert');
 const resumeClass=resume.reconcile_required||Number(resume.blocked||0)>0?'err':Number(resume.pending||0)>0?'warn':resume.enabled?'ok':'';
 tilesDiv.innerHTML+='<div class="card"><h3>Restart-Resume</h3><div class="val '+resumeClass+'" style="font-size:1rem">'+esc(resumeState)+'</div><div style="font-size:.7rem;color:var(--muted);margin-top:.25rem">pending '+fmt(resume.pending||0)+' · blocked '+fmt(resume.blocked||0)+'</div></div>';
 const sh=document.getElementById('s-score-history');sh.innerHTML='';
 const hist=sr.score_history||[];
 if(hist.length){hist.forEach(h=>{
  const passive=h.non_binding===true;
  const cls=passive?'warn':(h.passed?'ok':'err');
  const status=passive?'NICHT BINDEND':(h.passed?'LEGACY PASS':'LEGACY FAIL');
  sh.innerHTML+='<tr><td style="font-size:.75rem">'+esc(fmtTime(h.timestamp||'-'))+'</td><td>'+(h.issue?'#'+esc(String(h.issue)):'-')+'</td><td>'+(h.score!=null?String(h.score):'-')+'</td><td>'+(h.baseline!=null?String(h.baseline):'-')+'</td><td class="'+cls+'">'+status+'</td><td style="font-size:.75rem">'+esc(h.reason||h.label||'-')+'</td></tr>';
 });}else{sh.innerHTML='<tr><td colspan="6" class="empty">Keine Eval-Events</td></tr>';}
 const an=document.getElementById('s-anomalies');an.innerHTML='';
 const anoms=sr.anomalies||[];
 if(anoms.length){anoms.forEach(a=>{
  const cls=a.level==='error'?'err':'warn';
  an.innerHTML+='<tr><td style="font-size:.75rem">'+esc(fmtTime(a.timestamp||'-'))+'</td><td class="'+cls+'">'+esc(a.level||'-')+'</td><td>'+esc(a.event||'-')+'</td><td>'+(a.issue?'#'+esc(String(a.issue)):'-')+'</td><td style="font-size:.8rem">'+esc(a.message||'-')+'</td></tr>';
 });}else{an.innerHTML='<tr><td colspan="5" class="empty">Keine Anomalien in den letzten 24h</td></tr>';}
}

async function loadLLM(){
 const d=await apiFetch('/api/v1/dashboard/llm').then(r=>r.json());
 const data=d.data||d;
 document.getElementById('l-calls').textContent=fmt(data.total_calls||0);
 document.getElementById('l-tokens').textContent=fmt(data.total_tokens||0);
 const cost=data.total_cost||0;
 document.getElementById('l-cost').textContent=typeof cost==='number'?cost.toFixed(4)+' EUR':String(cost);
 document.getElementById('l-provider').textContent=data.provider||'-';
 const activity=data.activity||{};
 const callText=c=>[c.task||'default',(c.provider||'?')+'/'+(c.model||'?')+(c.model_source==='request'?' (angefordert)':''),c.issue?'Issue #'+c.issue:'ohne Issue',c.correlation_id?'Run '+c.correlation_id:'ohne Run-Bindung','Start '+fmtTime(c.started_at)].join(' · ');
 const activeCalls=activity.calls||[];
 document.getElementById('l-current-calls').textContent=activity.status==='running'?activeCalls.map(callText).join(' | '):activity.status==='idle'?'idle — kein Call in dieser Runtime aktiv':'Nicht bekannt — keine aktuellen Runtime-Call-Facts';
 const lastCall=activity.last_call;
 document.getElementById('l-last-call').textContent=lastCall?callText(lastCall)+' · '+(lastCall.outcome||'unknown')+' · Ende '+fmtTime(lastCall.finished_at)+(lastCall.error_class?' · '+lastCall.error_class:''):'Noch kein Call in dieser Runtime beobachtet';
 renderModelCacheStatus(document.getElementById('l-model-cache'),data.model_cache||{});
 const trunc=document.getElementById('l-truncations');
 const truncs=data.truncations||[];
 if(truncs.length){
  const rows=truncs.slice(-5).reverse().map(t=>'<div><strong>'+(t.issue?'#'+esc(String(t.issue)):'ohne Issue')+'</strong> · '+esc(t.task||'default')+' · '+esc(t.provider||'-')+'/'+esc(t.model||'-')+' · '+esc(t.stop_reason||'length')+(t.content_max_tokens?' · Content-Limit '+fmt(t.content_max_tokens):'')+'</div>').join('');
  trunc.innerHTML='<div class="section" style="border-color:var(--err)"><h2 style="color:var(--err)">Ausgabe abgeschnitten</h2><p style="font-size:.8rem;margin-bottom:.4rem">Mindestens ein Provider beendete die Antwort am Tokenlimit. Teilantworten dürfen nicht als vollständiges Ergebnis behandelt werden.</p>'+rows+'</div>';
 }else{trunc.innerHTML='';}
 const kb=document.getElementById('l-keys');kb.innerHTML='';
 const keys=data.api_keys||[];
 if(keys.length){keys.forEach(k=>{
  const cls=k.status==='configured'?'ok':k.status==='missing'?'err':k.status==='url_only'?'warn':'';
  const ref=k.env_key?('$'+k.env_key):(k.url||'-');
  kb.innerHTML+='<tr><td>'+esc(k.provider||'-')+'</td><td>'+esc(k.model||'-')+'</td><td class="'+cls+'">'+esc(k.status||'-')+'</td><td style="font-size:.75rem">'+esc(ref)+'</td><td style="font-size:.75rem;color:var(--muted)">'+esc(k.note||'')+'</td></tr>';
 });}else{kb.innerHTML='<tr><td colspan="5" class="empty">Keine Provider-Konfig</td></tr>';}
 const sched=data.routing_schedule||{};
 const schedDiv=document.getElementById('l-schedule');
 if(sched.enabled){
  const activeCount=(sched.tasks||[]).filter(x=>x.active_now).length;
  schedDiv.textContent='Day/Night-Routing konfiguriert — '+(sched.tasks||[]).length+' Task-Zeitplan/-pläne · aktuell '+(activeCount?'Nacht-Route aktiv ('+activeCount+')':'Tag-Routen aktiv');
  schedDiv.style.color='var(--warn)';
 }else{schedDiv.textContent='Day/Night-Routing verfügbar, aber kein Task-Zeitplan konfiguriert';schedDiv.style.color='var(--faint)';}
 const rb=document.getElementById('l-routing');rb.innerHTML='';
 const routing=data.routing||[];
 if(Array.isArray(routing)&&routing.length){
  routing.forEach(r=>{
   const q=r.model_quality||{};const reason=q.reasoning||{};const suit=q.suitability||{};
   const guide=r.reasoning_guidance||{};const feedback=r.reasoning_feedback||{};
   let reasonText='kein Reasoning-Modell';
   if(guide.mode==='provider_default')reasonText='Provider-Default · 0 ist nicht „aus“';
   else if(guide.mode==='explicit_max_tokens')reasonText='explizit '+fmt(guide.reasoning_reserve||0)+' · Gesamt '+fmt(guide.effective_max_tokens||0);
   else if(guide.reasoning_reserve>0&&['unsupported_provider','not_reasoning'].includes(guide.mode)){
    reasonText='Reserve wird nicht angewendet';
    if(guide.validation==='refresh_required')reasonText+=' · Modelldaten aktualisieren';
   }
   else if(reason.is_reasoning)reasonText='Reasoning-Modell';
   const reasonWarn=guide.validation&&guide.validation!=='ok'&&guide.validation!=='not_applicable';
   const reasonDetail=[guide.semantics,guide.recommendation,feedback.note].filter(Boolean).join(' ');
   let quality='<span class="warn">keine Daten</span>';
   if(suit.available){const cls=suit.status==='suitable'?'ok':'warn';const label=suit.status==='overqualified'?'überqualifiziert':(suit.status==='below_threshold'?'unterqualifiziert':'geeignet');quality='<span class="'+cls+'">'+esc(label)+' · '+Number(suit.score).toFixed(1)+' '+esc(suit.index||'')+' / Schwelle '+Number(suit.threshold).toFixed(1)+'</span>';}
   rb.innerHTML+='<tr><td>'+esc(r.task||'-')+'</td><td>'+esc(r.provider||'-')+'</td><td>'+esc(r.model||'-')+'</td><td>'+(r.max_tokens!=null?fmt(r.max_tokens):'-')+'</td><td class="'+(reasonWarn?'warn':'')+'" title="'+esc(reasonDetail)+' · Erkennung: '+esc(reason.source||'unbekannt')+'">'+esc(reasonText)+'<br><span style="font-size:.68rem;color:var(--muted)">'+esc(guide.configuration_source||'')+(feedback.reasoning_samples?' · gemessen Ø '+esc(String(feedback.average_reasoning_tokens))+' / max '+esc(String(feedback.max_reasoning_tokens)):'')+'</span></td><td>'+quality+'</td><td>'+(r.temperature!=null?Number(r.temperature).toFixed(2):'-')+'</td><td>'+(r.timeout!=null?fmt(r.timeout):'-')+'</td></tr>';
  });
 }else{rb.innerHTML='<tr><td colspan="8" class="empty">Keine Routing-Daten</td></tr>';}
 const tb=document.getElementById('l-tasks');tb.innerHTML='';
 const tasks=data.by_task||[];
 if(Array.isArray(tasks)&&tasks.length){
  tasks.forEach(t=>{tb.innerHTML+='<tr><td>'+esc(t.task||t.name||'-')+'</td><td>'+fmt(t.calls||0)+'</td><td>'+fmt(t.tokens||0)+'</td><td>'+(t.cost!=null?Number(t.cost).toFixed(4):'-')+'</td></tr>';});
 }else if(typeof tasks==='object'&&!Array.isArray(tasks)){
  for(const[k,v]of Object.entries(tasks)){tb.innerHTML+='<tr><td>'+esc(k)+'</td><td>'+fmt(v.calls||0)+'</td><td>'+fmt(v.tokens||0)+'</td><td>'+(v.cost!=null?Number(v.cost).toFixed(4):'-')+'</td></tr>';}
 }
 if(!tb.innerHTML)tb.innerHTML='<tr><td colspan="4" class="empty">Keine LLM-Daten</td></tr>';
 const hb=document.getElementById('l-history');hb.innerHTML='';
 const hist=data.history||[];
 if(hist.length){hist.forEach(h=>{
  const guards=Array.isArray(h.guards)?h.guards:[];
  const tools=Array.isArray(h.tools_loaded)?h.tools_loaded:[];
  const ctx=Array.isArray(h.context_sections)?h.context_sections:[];
  const est=h.prompt_tokens_est;
  const parts=[];
  if(guards.length)parts.push('G:'+guards.length);
  if(tools.length)parts.push('T:'+tools.length);
  if(ctx.length)parts.push('C:'+ctx.length);
  if(est!=null)parts.push('~'+fmt(est)+'t');
  const binding=h.prompt_binding||{};
  if(binding.classification)parts.push(binding.classification);
  const tip='Prompt: '+JSON.stringify(binding)+'\\n'+'guards: '+(guards.join(', ')||'-')+'\\ntools_loaded: '+(tools.join(', ')||'-')+'\\ncontext_sections: '+(ctx.join(', ')||'-')+'\\nprompt_tokens_est: '+(est!=null?est:'-');
  const detailCell='<td title="'+esc(tip)+'" style="font-size:.75rem;color:var(--muted);cursor:help">'+(parts.length?esc(parts.join(' '))+'</td>':'<span class="empty">-</span></td>');
  hb.innerHTML+='<tr><td>'+esc(fmtTime(h.timestamp||'-'))+'</td><td>'+esc(h.provider||'-')+'</td><td>'+esc(h.model||'-')+'</td><td>'+esc(h.task||'-')+'</td><td>'+(h.input_tokens!=null?fmt(h.input_tokens):'-')+'</td><td>'+(h.output_tokens!=null?fmt(h.output_tokens):'-')+'</td><td>'+(h.reasoning_tokens!=null?fmt(h.reasoning_tokens):'-')+'</td><td>'+(h.cached_tokens!=null?fmt(h.cached_tokens):'-')+'</td><td>'+(h.tokens!=null?fmt(h.tokens):'-')+'</td><td>'+(h.cost!=null?Number(h.cost).toFixed(4):'-')+'</td><td>'+(h.latency_ms!=null?fmt(h.latency_ms):'-')+'</td><td>'+(h.issue?'#'+esc(String(h.issue)):'-')+'</td>'+detailCell+'</tr>';
 });}else{hb.innerHTML='<tr><td colspan="13" class="empty">Keine LLM-Calls im Audit-Log</td></tr>';}
 const qb=document.getElementById('l-quality');qb.innerHTML='';
 const qual=data.quality||[];
 if(qual.length){qual.forEach(q=>{
  const sr=q.success_rate_pct;const cls=sr==null?'':sr>=80?'ok':sr>=50?'warn':'err';
  qb.innerHTML+='<tr><td>'+esc(q.provider||'-')+'</td><td>'+esc(q.model||'-')+'</td><td>'+esc(q.task||'-')+'</td><td style="font-size:.7rem">'+esc(qualitySeriesLabel(q))+'</td><td>'+fmt(q.calls||0)+'</td><td>'+fmt(q.unattributed_calls||0)+'</td><td>'+fmt(q.other_series_calls||0)+'</td><td>'+fmt(q.graded||0)+'</td><td>'+fmt(q.passed||0)+'</td><td>'+fmt(q.failed||0)+'</td><td class="'+cls+'">'+(sr!=null?sr+'%':'-')+'</td><td>'+(q.avg_score!=null?Number(q.avg_score).toFixed(2):'-')+'</td><td style="font-size:.75rem">'+esc(fmtTime(q.last_ts))+'</td></tr>';
 });}else{qb.innerHTML='<tr><td colspan="13" class="empty">Keine Quality-Korrelation moeglich</td></tr>';}
}

function renderModelCacheStatus(target,cache){
 if(!target)return;
 const labels={fresh:'aktuell',stale:'veraltet',upgrade_required:'altes Schema – Aktualisierung erforderlich',missing:'fehlt',unreadable:'nicht lesbar'};
 const status=cache.status||'missing';
 const cls=status==='fresh'?'ok':'warn';
 const fetched=cache.fetched_at?fmtTime(new Date(Number(cache.fetched_at)*1000).toISOString()):'nie';
 const benchmarkTime=cache.benchmark_fetched_at?fmtTime(new Date(cache.benchmark_fetched_at*1000).toISOString()):'';
 const benchmark=benchmarkTime?fmt(cache.benchmark_count||0)+' Modelle · Stand '+benchmarkTime:'noch nicht abgerufen';
 target.innerHTML='<h2>OpenRouter Modell- und Benchmarkdaten</h2><p class="'+cls+'">Modellkatalog · '+esc(labels[status]||status)+' · '+fmt(cache.count||0)+' Modelle · Stand '+esc(fetched)+'</p><button onclick="refreshOpenRouterCache()">Modelldaten aktualisieren</button>'+
  '<p>Benchmarks · '+esc(benchmark)+'</p><button onclick="refreshOpenRouterCache(true)">Benchmarkdaten aktualisieren</button> <small>Kostenloser OpenRouter-API-Key erforderlich.</small>';
}

async function refreshOpenRouterCache(benchmarks=false){
 const endpoint=benchmarks?'/api/v1/dashboard/llm/benchmarks/refresh':'/api/v1/dashboard/llm/models/refresh';
 try{
  const r=await apiFetch(endpoint,{method:'POST'});
  const data=await r.json();
  if(!r.ok||data.error)throw new Error(data.error||('HTTP '+r.status));
  showToast(benchmarks?'Benchmarkdaten aktualisiert.':'Modelldaten aktualisiert.','ok');
  window.__modelRefreshError=false;
  await loadLLM();
  await refreshVisibleModelSuggestions();
  return data;
 }catch(err){
  if(!benchmarks){
   window.__modelRefreshError=true;
   await refreshVisibleModelSuggestions();
  }
  showToast(String(err),'err');
  return null;
 }
}

function qScoreColor(v){
 if(v==null)return 'var(--border)';
 const pct=v*100;
 if(pct>=80)return '#065f46';
 if(pct>=60)return '#3f6212';
 if(pct>=40)return '#854d0e';
 if(pct>=20)return '#7c2d12';
 return '#7f1d1d';
}
function qualitySeriesLabel(q){
 return String(q.evidence_origin||'unbound_worktree')+' / '+String(q.scoring_policy_version||'legacy')+' / '+String(q.formula_version||'legacy');
}
async function loadQuality(){
 const d=await apiFetch('/api/v1/dashboard/quality').then(r=>r.json());
 const data=d.data||d;
 const wEl=document.getElementById('q-warnings');
 const warns=data.param_warnings||[];
 if(warns.length){
  let wh='<div class="section" style="border-left:3px solid var(--warn)"><h2 style="color:var(--warn)">Param-Size-Warnungen (min '+esc(String(data.min_params_b))+'B)</h2><ul style="margin:.3rem 0 0 1rem;font-size:.8rem">';
  warns.forEach(w=>{
   const why=w.reason==='unknown_size'?'Groesse unbekannt (nicht aus Modellname ableitbar)':('nur '+esc(String(w.params_b))+'B < '+esc(String(w.min_b))+'B');
   wh+='<li>'+esc(w.provider||'-')+'/'+esc(w.model||'-')+': '+why+'</li>';
  });
  wh+='</ul></div>';wEl.innerHTML=wh;
 }else{wEl.innerHTML='';}
 const series=data.selected_series||{};const attribution=data.attribution||{};
 const seriesEl=document.getElementById('q-series');
 seriesEl.innerHTML='<strong>Aktive Score-Serie:</strong> '+esc(qualitySeriesLabel(series))+' &middot; Serien-Calls '+fmt(attribution.series_calls||0)+' &middot; unattribuiert '+fmt(attribution.unattributed_calls||0)+' &middot; anderen Serien zugeordnet '+fmt(attribution.other_series_calls||0);
 const hm=data.heatmap||{tasks:[],rows:[]};
 const hEl=document.getElementById('q-heatmap');
 if((hm.rows||[]).length){
  let h='<table><thead><tr><th>Provider/Model</th>';
  (hm.tasks||[]).forEach(t=>{h+='<th>'+esc(t)+'</th>';});
  h+='</tr></thead><tbody>';
  hm.rows.forEach(r=>{
   h+='<tr><td>'+esc(r.provider||'-')+'/'+esc(r.model||'-')+'</td>';
   (r.cells||[]).forEach(c=>{
    const txt=c==null?'-':Math.round(c*100)+'%';
    h+='<td style="text-align:center;background:'+qScoreColor(c)+';color:'+(c==null?'var(--text)':'#fff')+'">'+txt+'</td>';
   });
   h+='</tr>';
  });
  h+='</tbody></table>';hEl.innerHTML=h;
 }else{hEl.innerHTML='<div class="empty">Noch keine Quality-Daten (LLM-Calls + Evals noetig)</div>';}
 const mb=document.getElementById('q-matrix');mb.innerHTML='';
 const rows=data.matrix||[];
 if(rows.length){rows.forEach(q=>{
  const sr=q.success_rate_pct;
  mb.innerHTML+='<tr><td>'+esc(q.provider||'-')+'</td><td>'+esc(q.model||'-')+'</td><td>'+esc(q.task||'-')+'</td><td style="font-size:.7rem">'+esc(qualitySeriesLabel(q))+'</td><td>'+(q.calls||0)+'</td><td>'+(q.unattributed_calls||0)+'</td><td>'+(q.other_series_calls||0)+'</td><td>'+(q.graded||0)+'</td><td>'+(q.passed||0)+'</td><td>'+(q.failed||0)+'</td><td>'+(sr!=null?sr+'%':'-')+'</td><td>'+(q.avg_score!=null?q.avg_score:'-')+'</td><td>'+(q.ewma_score!=null?q.ewma_score:'-')+'</td><td style="font-size:.7rem;color:var(--faint)">'+esc(fmtTime(q.last_ts))+'</td></tr>';
 });}else{mb.innerHTML='<tr><td colspan="14" class="empty">Keine Daten</td></tr>';}
}

// #230: SCM-Activity-Stream mit Bot/Human-Filter (client-seitig auf Cache).
let activityCache=[];
function renderActivity(){
 const f=(document.getElementById('act-filter')||{}).value||'all';
 const tb=document.getElementById('act-rows');if(!tb)return;
 const rows=activityCache.filter(r=>f==='all'||r.actor_type===f);
 if(!rows.length){tb.innerHTML='<tr><td colspan="7" class="empty">Keine SCM-Aktivitaet (Webhook konfiguriert?)</td></tr>';return;}
 let h='';
 rows.forEach(r=>{
  const tcls=r.actor_type==='bot'?'var(--accent)':'var(--warn)';
  const num=r.number?'#'+esc(String(r.number)):'-';
  const cell=r.url?'<a href="'+esc(r.url)+'" target="_blank" style="color:var(--accent)">'+num+'</a>':num;
  h+='<tr><td style="font-size:.75rem;color:var(--muted)">'+esc(fmtTime(r.ts))+'</td><td>'+esc(r.label||r.event||'-')+'</td><td>'+cell+'</td><td style="max-width:24rem;overflow:hidden;text-overflow:ellipsis">'+esc(r.title||'-')+'</td><td>'+esc(r.actor||'-')+'</td><td style="color:'+tcls+'">'+esc(r.actor_type||'-')+'</td><td style="font-size:.75rem;color:var(--faint)">'+esc(r.source||'-')+'</td></tr>';
 });
 tb.innerHTML=h;
}
async function loadActivity(){
 const d=await apiFetch('/api/v1/dashboard/activity').then(r=>r.json());
 const data=d.data||d;
 activityCache=data.activity||[];
 renderActivity();
}

async function loadWorkflow(){
 const d=await apiFetch('/api/v1/dashboard/workflow').then(r=>r.json());
 const data=d.data||d;
 const issues=data.issues||[];
 const recovered=data.recovered_count||0;
 const recBadge=document.getElementById('w-recovered');
 if(recBadge){recBadge.textContent=recovered>0?('Recovered: '+recovered):'';}
 const ib=document.getElementById('w-issues');ib.innerHTML='';
 if(issues.length){
  issues.forEach(i=>{const cls='badge badge-'+(i.status||'info');const num=i.number||0;
   const runs=i.runs_count!=null?fmt(i.runs_count):'-';
   const trend=i.trend||'';
   const trCol=trend==='recovered'?'var(--ok)':trend==='regressed'?'var(--err)':trend==='failed'?'var(--err)':'var(--muted)';
   const trLabel=trend==='recovered'?'failed -> passed':trend==='regressed'?'passed -> failed':trend||'-';
   ib.innerHTML+='<tr data-issue="'+esc(String(num))+'" style="cursor:pointer"><td>#'+esc(String(num||'-'))+'</td><td><span class="'+cls+'">'+esc(i.status||'-')+'</span></td><td>'+esc(i.last_event||'-')+'</td><td>'+esc(fmtTime(i.timestamp||'-'))+'</td><td>'+runs+'</td><td style="color:'+trCol+'">'+esc(trLabel)+'</td></tr>';
  });
 }else{ib.innerHTML='<tr><td colspan="6" class="empty">Keine Issues</td></tr>';}
 const branches=data.branches||[];
 const bb=document.getElementById('w-branches');bb.innerHTML='';
 if(branches.length){
  branches.forEach(b=>{bb.innerHTML+='<tr><td>'+esc(b.name||'-')+'</td><td>'+(b.issue?'#'+esc(String(b.issue)):'-')+'</td><td>'+esc(b.status||'-')+'</td></tr>';});
 }else{bb.innerHTML='<tr><td colspan="3" class="empty">Keine Branches</td></tr>';}
}
document.getElementById('w-issues').addEventListener('click',e=>{
 const tr=e.target.closest('tr[data-issue]');if(!tr)return;
 const n=parseInt(tr.dataset.issue||'0',10);if(!n)return;
 loadWorkflowDetail(n);
});
let workflowSelection=null;
function closeWorkflowDetail(){
 workflowSelection=null;
 document.getElementById('w-detail').style.display='none';
}
document.getElementById('wd-close').addEventListener('click',closeWorkflowDetail);
function renderPlanApproval(approval){
 const a=approval||{};
 const titles={accepted:'Angenommen',not_materialized:'Nicht übernommen',not_recorded:'Keine menschliche Freigabe gespeichert',no_active_plan:'Kein aktiver Plan',unknown:'Nicht prüfbar'};
 const status=Object.hasOwn(titles,a.status)?a.status:'unknown';
 const last=a.last_delivery;
 return '<h3>Menschliche Planfreigabe: '+esc(titles[status])+'</h3><p>'+esc(a.message||'Planfreigabe derzeit nicht prüfbar.')+'</p>'+
  (a.reason_code?'<p>Grund: '+esc(a.reason_code)+'</p>':'')+
  (a.plan_comment_id?'<p>Plan-Kommentar #'+esc(String(a.plan_comment_id))+' · '+esc(a.contract_hash||'')+'</p>':'')+
  (last?'<p>Letzte nicht übernommene Labelzustellung ('+esc(fmtTime(last.observed_at))+'): '+esc(last.message||'')+' ['+esc(last.reason_code||'')+']</p>':'')+
  '<p><strong>Nächster Schritt:</strong> '+esc(a.next_action||'Evidence und Webhookdiagnose prüfen; keine Freigabe erzwingen.')+'</p>'+
  '<p class="hint">Ein status:approved-Label allein bestätigt keine erfolgreiche Planfreigabe.</p>';
}
async function loadRecovery(view){
 const panel=document.getElementById('wd-recovery');
 panel.textContent='Weiteres Vorgehen wird geladen …';
 let d;
 try{
  const response=await apiFetch('/api/v1/issues/'+view.issue+'/recovery');
  d=await response.json();
  if(view!==workflowSelection)return;
  if(!response.ok){panel.textContent=d.error||'Weiteres Vorgehen konnte nicht geladen werden.';return;}
 }catch(err){
  if(view===workflowSelection)panel.textContent='Weiteres Vorgehen konnte nicht geladen werden.';
  return;
 }
 view.recovery=d;
 const labels={end:'Versuch beenden',replan:'Neu planen',resume:'Technischen Abschluss fortsetzen'};
 panel.innerHTML='<h3>Weiteres Vorgehen</h3><p>'+esc(d.error||d.next_action||'')+'</p>'+
  (d.attempt?'<p>Versuch: '+esc(d.attempt)+' · '+esc(d.stage||'')+'</p>':'')+
  (d.reason?'<p>Grund: '+esc(d.reason)+'</p>':'')+
  (d.terminal_details||[]).map(detail=>'<p>'+esc(detail)+'</p>').join('')+
  ((d.blockers||[]).length?'<p>'+esc(d.blockers.join(', '))+'</p>':'')+
  ((d.actions||[]).includes('replan')?
   '<p>Neu planen beendet den bisherigen Versuch. Der neue Plan benötigt eine neue menschliche Freigabe. Bisherige Ergebnisse und Verbrauch bleiben erhalten.</p>'+
   '<p>Bei „Neu planen“ erhält das Planungsmodell die Begründung als verbindliche Vorgabe. Beschreibe die fachliche Korrektur oder schreibe „Auftrag unverändert“. Keine Betriebsdetails oder Zugangsdaten eingeben.</p>':'')+
  ((d.actions||[]).some(a=>a!=='resume')?'<label>Begründung <input id="wr-reason" maxlength="1000"></label>':'');
 (d.actions||[]).forEach(action=>{
  if(!Object.hasOwn(labels,action))return;
  const button=document.createElement('button');button.textContent=labels[action];
  button.addEventListener('click',()=>runRecovery(view,action));panel.appendChild(button);
 });
}
async function runRecovery(view,action){
 if(view!==workflowSelection||!view.recovery||!(view.recovery.actions||[]).includes(action))return;
 const reason=(document.getElementById('wr-reason')||{}).value||'';
 if(action!=='resume'&&!reason.trim()){showToast('Bitte eine Begründung eingeben.','err');return;}
 const version=view.recovery.version;view.recovery=null;
 document.querySelectorAll('#wd-recovery button').forEach(b=>b.disabled=true);
 try{
  const response=await apiFetch('/api/v1/issues/'+view.issue+'/recovery',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({action,version,reason})});
  const d=await response.json();
  if(view!==workflowSelection)return;
  if(!response.ok){showToast((d.error||'Aktion nicht bestätigt.'),'err');}
  else{showToast(action==='replan'?'Neuer Planungsversuch gestartet. Ergebnis unten prüfen.':'Aktion abgeschlossen.','ok');}
 }catch(e){if(view!==workflowSelection)return;showToast('Antwort nicht bestätigt. Zustand wird neu gelesen; nicht blind wiederholen.','err');}
 await loadRecovery(view);
 if(view===workflowSelection)await loadWorkflow();
}
function loadWorkflowDetail(n){
 const view={issue:n,recovery:null};
 workflowSelection=view;
 const panel=document.getElementById('w-detail');
 document.getElementById('wd-num').textContent='#'+n;
 document.getElementById('wd-read-status').textContent='Workflowdetails werden geladen …';
 document.getElementById('wd-summary').hidden=true;
 document.getElementById('wd-history').hidden=true;
 panel.style.display='block';panel.scrollIntoView({behavior:'smooth',block:'nearest'});
 return Promise.all([loadWorkflowData(view),loadRecovery(view)]);
}
async function loadWorkflowData(view){
 const status=document.getElementById('wd-read-status');
 let d;
 try{
  const response=await apiFetch('/api/v1/dashboard/workflow/'+view.issue);
  if(view!==workflowSelection)return;
  if(!response.ok){status.textContent=response.status===404?'Keine Audit-Events für dieses Issue.':'Workflowdetails konnten nicht geladen werden.';return;}
  d=await response.json();
  if(view!==workflowSelection)return;
 }catch(err){
  if(view===workflowSelection)status.textContent='Workflowdetails konnten nicht geladen werden.';
  return;
 }
 status.textContent='';
 document.getElementById('wd-summary').hidden=false;
 document.getElementById('wd-history').hidden=false;
 document.getElementById('wd-approval').innerHTML=renderPlanApproval(d.plan_approval);
 if(d.plan_approval?.plan_url){
  const link=document.createElement('a');
  link.href=d.plan_approval.plan_url;
  link.textContent='Aktuellen Plan im Issue öffnen';
  document.getElementById('wd-approval').appendChild(link);
 }
 document.getElementById('wd-status').textContent=d.status||'-';
 document.getElementById('wd-branch').textContent=d.branch||'-';
 const sc=d.score||{};const sv=sc.value;const passed=sc.passed;
 const scoreStatus=sc.non_binding===true?' · NICHT BINDEND':(passed===true?' · LEGACY PASS':passed===false?' · LEGACY FAIL':'');
 document.getElementById('wd-score').textContent=(sv!=null?sv:'-')+(sc.baseline!=null?(' / '+sc.baseline):'')+scoreStatus;
 const llm=d.llm||{};
 document.getElementById('wd-llm-calls').textContent=fmt(llm.calls||0);
 document.getElementById('wd-llm-tokens').textContent=fmt(llm.tokens||0);
 document.getElementById('wd-llm-cost').textContent=(llm.cost!=null?Number(llm.cost).toFixed(4):'0.0000')+' EUR';
 const ldb=document.getElementById('wd-llm-detail');ldb.innerHTML='';
 const ldetail=Array.isArray(llm.calls_detail)?llm.calls_detail:[];
 if(ldetail.length){ldetail.slice().reverse().forEach(c=>{
  const guards=Array.isArray(c.guards)?c.guards.join(', '):'';
  const tools=Array.isArray(c.tools_loaded)?c.tools_loaded.join(', '):'';
  const ctx=Array.isArray(c.context_sections)?c.context_sections.join(', '):'';
  const est=c.prompt_tokens_est!=null?fmt(c.prompt_tokens_est):'-';
  const binding=c.prompt_binding||{};
  const pm=esc(c.provider||'-')+(c.model?' / '+esc(c.model):'')+'<details><summary>Prompt: '+esc(binding.classification||'unbekannt')+'</summary><small>'+esc(binding.source||'')+'<br>'+esc(binding.content_sha256||'')+'<br>Aufruf: '+esc(binding.effective_messages_sha256||'')+'<br>Vertrag: '+esc(binding.runtime_contract||'unbekannt')+'</small></details>';
  ldb.innerHTML+='<tr><td style="font-size:.75rem">'+esc(fmtTime(c.timestamp||'-'))+'</td><td>'+esc(c.task||'-')+'</td><td style="font-size:.8rem">'+pm+'</td><td>'+fmt(c.tokens||0)+'</td><td>'+(c.cost!=null?Number(c.cost).toFixed(4):'-')+'</td><td>'+(c.latency_ms!=null?fmt(c.latency_ms)+'ms':'-')+'</td><td style="font-size:.75rem;color:var(--muted)">'+esc(guards||'-')+'</td><td style="font-size:.75rem;color:var(--muted)">'+esc(tools||'-')+'</td><td style="font-size:.75rem;color:var(--muted)">'+esc(ctx||'-')+'</td><td>'+est+'</td></tr>';
 });}else{ldb.innerHTML='<tr><td colspan="10" class="empty">Keine LLM-Calls</td></tr>';}
 const sb=document.getElementById('wd-stages');sb.innerHTML='';
 const analysis=document.getElementById('wd-analysis');
 if(analysis){
  const pc=d.plan_context||{}, pre=d.pre_check||{};
  const selected=Array.isArray(pc.selection)?pc.selection:[];
  const notes=[...(pre.skeleton_warnings||[]),...(pre.blocking_failures||[]),...(d.report_gaps||[])];
  const planStage=(d.stages||{}).plan||{};
  const scopeBlocked=planStage.event==='PlanBlocked'&&String(planStage.reason||'').includes('scope_guard');
  const outcome=scopeBlocked?'Änderungsumfang nicht belegt':pre.overall_pass==null?'noch keine Vorprüfung':pre.overall_pass?'Vorprüfung bestanden':'Vorprüfung fehlgeschlagen';
  analysis.hidden=!notes.length&&!selected.length&&pre.overall_pass==null;
  analysis.innerHTML='<h3>Projektanalyse · '+esc(outcome)+'</h3>'+
   (pre.retry_attempt?'Korrekturversuch '+esc(String(pre.retry_attempt))+' · ':'')+
   (pre.skeleton_checks===0?'Keine prüfbaren Strukturangaben':pre.skeleton_checks!=null?esc(String(pre.skeleton_checks))+' geprüfte Bezüge':'')+
   notes.map(n=>'<p>'+esc(String(n))+'</p>').join('')+
   (selected.length?'<details><summary>Quellen und Verfahren</summary>'+selected.map(s=>'<p>'+esc(s.path)+' · '+esc(s.reason)+' · '+esc(s.method)+'</p>').join('')+'</details>':'');
 }
 const stages=d.stages||{};
 ['plan','implement','llm','gates','quality','eval','healing','pr','review'].forEach(s=>{
  const st=stages[s]||{status:'pending',count:0,fail_count:0};
  const tone=st.status==='done'?'ok':st.status==='failed'?'err':st.status==='blocked'?'warn':'info';
  const file=st.file?' · '+esc(st.file):'';
  const reason=st.reason?'<div style="font-size:.7rem;margin-top:.2rem;max-width:28rem;white-space:normal">'+esc(st.event||'')+(st.event?': ':'')+esc(st.reason)+file+'</div>':'';
  sb.innerHTML+='<div class="badge-'+tone+'" style="padding:.4rem .8rem;border-radius:4px;font-size:.8rem"><strong>'+esc(s)+': '+esc(st.status)+(st.count?' ('+st.count+(st.fail_count?'/'+st.fail_count+'!':'')+')':'')+'</strong>'+reason+'</div>';
 });
 const grb=document.getElementById('wd-gate-results');grb.innerHTML='';
 const gateResults=Array.isArray(d.gate_results)?d.gate_results:[];
 if(!gateResults.length){grb.innerHTML='<tr><td colspan="5" class="empty">Keine Gate Results</td></tr>';}
 else{gateResults.forEach(g=>{
  const state=g.status||'error';
  const labels={passed:'PASS',failed:'FAIL',error:'ERROR',missing_evidence:'MISSING EVIDENCE',not_applicable:'N/A',skipped_precondition:'SKIP',manual_pending:'MANUAL PENDING',not_evaluated:'NOT EVALUATED'};
  const cls=state==='passed'?'ok':state==='not_applicable'||state==='skipped_precondition'||state==='manual_pending'?'warn':'err';
  grb.innerHTML+='<tr><td>'+esc(g.gate||'-')+'</td><td>'+esc(g.authority||'-')+'</td><td>'+esc(g.phase||'-')+'</td><td><span class="'+cls+'">'+esc(labels[state]||state)+'</span></td><td>'+esc(g.reason||'-')+'</td></tr>';
 });}
 const tb=document.getElementById('wd-test-runs');tb.innerHTML='';
 const truns=Array.isArray(d.test_runs)?d.test_runs:[];
 if(!truns.length){tb.innerHTML='<tr><td colspan="6" class="empty">Keine Test-Runs</td></tr>';}
 else{truns.slice().reverse().forEach(t=>{
  const status=t.passed?'<span class="ok">PASS</span>':'<span class="err">FAIL</span>';
  const dur=t.duration_ms!=null?fmt(t.duration_ms)+'ms':'-';
  const exit=t.exit_code!=null?String(t.exit_code):'-';
  tb.innerHTML+='<tr><td>'+esc(fmtTime(t.timestamp||'-'))+'</td><td>'+esc(t.test_name||'-')+'</td><td>'+esc(t.runner||'-')+'</td><td>'+status+'</td><td>'+dur+'</td><td>'+esc(exit)+'</td></tr>';
 });}
 const acb=document.getElementById('wd-acceptance-checks');acb.innerHTML='';
 const checks=Array.isArray(d.acceptance_checks)?d.acceptance_checks:[];
 if(!checks.length){acb.innerHTML='<tr><td colspan="5" class="empty">Keine Acceptance Checks</td></tr>';}
 else{checks.slice().reverse().forEach(c=>{
  const state=c.status||'failed';
  const status=c.current===false?'<span style="color:var(--faint)">Historisch: '+esc(state)+'</span>':state==='passed'?'<span class="ok">PASS</span>':state==='manual_pending'?'<span class="warn">MANUAL PENDING</span>':'<span class="err">FAIL</span>';
  acb.innerHTML+='<tr><td>'+esc(fmtTime(c.timestamp||'-'))+'</td><td>'+esc(c.tag||'-')+'</td><td>'+esc(c.arg||'-')+'</td><td>'+status+'</td><td>'+esc(c.reason||'-')+'</td></tr>';
 });}
 const rb=document.getElementById('wd-runs');if(rb){rb.innerHTML='';
  const runs=Array.isArray(d.runs)?d.runs:[];
  if(!runs.length){rb.innerHTML='<tr><td colspan="7" class="empty">Keine Runs</td></tr>';}
  else{runs.forEach((rn,idx)=>{
   const score=rn.score!=null?Number(rn.score).toFixed(2):'-';
   let scoreCell=score;
   if(idx>0&&runs[idx-1].score!=null&&rn.score!=null){
    const delta=rn.score-runs[idx-1].score;
    const col=delta>0?'var(--ok)':delta<0?'var(--err)':'var(--muted)';
    const sign=delta>0?'+':'';
    scoreCell+=' <span style="font-size:.7rem;color:'+col+'">('+sign+delta.toFixed(2)+')</span>';
   }
   const stages=fmt(rn.stages_done||0)+(rn.stages_failed?'/'+rn.stages_failed+'!':'');
   const fs=rn.final_status||'-';
   const sCol=fs==='pr_created'?'var(--ok)':fs==='blocked'||fs==='aborted'||fs==='eval_failed'?'var(--err)':'var(--muted)';
   const pr=rn.pr_number?'#'+esc(String(rn.pr_number)):'-';
   rb.innerHTML+='<tr><td>'+(idx+1)+'</td><td style="font-size:.75rem">'+esc(fmtTime(rn.start_ts))+'</td><td style="font-size:.75rem">'+esc(fmtTime(rn.end_ts))+'</td><td>'+scoreCell+'</td><td>'+stages+'</td><td style="color:'+sCol+'">'+esc(fs)+'</td><td>'+pr+'</td></tr>';
  });}
 }
 const rt=document.getElementById('wd-runs-trend');
 if(rt){const tr=d.trend||'';
  if(tr==='recovered'){rt.textContent='(Trend: failed -> passed)';rt.style.color='var(--ok)';}
  else if(tr==='regressed'){rt.textContent='(Trend: passed -> failed)';rt.style.color='var(--err)';}
  else if(tr==='failed'){rt.textContent='(Trend: still failing)';rt.style.color='var(--err)';}
  else if(tr==='passed'){rt.textContent='(Trend: passed)';rt.style.color='var(--ok)';}
  else{rt.textContent='';}
 }
 const eb=document.getElementById('wd-events');eb.innerHTML='';
 const evs=d.events||[];
 if(!evs.length){eb.innerHTML='<tr><td colspan="7" class="empty">Keine Events</td></tr>';return;}
 // #359: OWASP- + AI-Act-Zellen als click-expand markieren; jede Event-Zeile
 // bekommt eine zusaetzliche, initial versteckte Info-Zeile mit data-trail-info-for.
 // Tabelle hat 7 Spalten -> colspan="7" auf der Info-Zeile.
 const reversed=evs.slice().reverse();
 reversed.forEach((e,idx)=>{const lvl=(e.level||'').toLowerCase();
  const cls=lvl==='error'?'err':lvl==='warn'?'warn':'';
  const ow=e.owasp||'';
  const ai=e.ai_act||'';
  const owCell=ow?'<td class="trail-info-cell" data-trail-idx="'+idx+'" data-trail-kind="owasp" style="cursor:pointer;border-bottom:1px dotted var(--muted)" title="Klick fuer Erklaerung">'+esc(ow)+' &#9432;</td>':'<td>-</td>';
  const aiCell=ai?'<td class="trail-info-cell" data-trail-idx="'+idx+'" data-trail-kind="ai_act" style="cursor:pointer;border-bottom:1px dotted var(--muted)" title="Klick fuer Erklaerung">'+esc(ai)+' &#9432;</td>':'<td>-</td>';
  eb.innerHTML+='<tr><td>'+esc(fmtTime(e.timestamp||'-'))+'</td><td class="'+cls+'">'+esc(e.level||'-')+'</td><td>'+esc(e.category||'-')+'</td><td>'+(e.current===false?'Historisch · ':'')+esc(e.event||'-')+'</td><td>'+esc(e.message||'-')+'</td>'+owCell+aiCell+'</tr>'+
   '<tr class="trail-info-row" data-trail-info-for="'+idx+'" style="display:none"><td colspan="7" data-trail-info-content style="font-size:.75rem;background:var(--surface);padding:.5rem .75rem;color:var(--text)"></td></tr>';
 });
}

async function loadProblems(){
 const d=await apiFetch('/api/v1/dashboard/problems').then(r=>r.json());
 const data=d.data||d;
 allProblems=Array.isArray(data.problems)?data.problems:[];
 const counts=data.counts||{};
 document.getElementById('prob-count-error').textContent=fmt(counts.error||0);
 document.getElementById('prob-count-warn').textContent=fmt(counts.warn||0);
 document.getElementById('prob-count-historical').textContent=fmt(counts.historical||0);
 const cats=new Set();allProblems.forEach(p=>cats.add(p.category||'system'));
 const sel=document.getElementById('prob-cat');const cur=sel.value;
 sel.innerHTML='<option value="">Alle Kategorien</option>';
 [...cats].sort().forEach(c=>{sel.innerHTML+='<option value="'+esc(c)+'">'+esc(c)+'</option>';});
 sel.value=cur;
 filterProblems();
}
function filterProblems(){
 const level=document.getElementById('prob-level').value.toLowerCase();
 const category=document.getElementById('prob-cat').value.toLowerCase();
 const issue=document.getElementById('prob-issue').value.trim().replace(/^#/,'');
 const history=document.getElementById('prob-history').checked;
 const debug=document.getElementById('prob-debug').checked;
 document.querySelectorAll('.prob-debug-col').forEach(el=>{el.style.display=debug?'table-cell':'none';});
 const tb=document.getElementById('prob-body');tb.innerHTML='';
 let shown=0;
 const statusLabels={active:'aktiv',stale:'veraltet',resolved:'behoben',invalid_test_data:'ungültige alte Testdaten'};
 const typeLabels={scm_git:'Git/SCM',environment:'Umgebung',llm_provider:'LLM/Provider',configuration:'Konfiguration',security:'Sicherheit',workflow:'Workflow',product:'Samuel'};
 allProblems.forEach(p=>{
  if(level&&String(p.level||'').toLowerCase()!==level)return;
  if(category&&String(p.category||'').toLowerCase()!==category)return;
  const problemIssues=Array.isArray(p.issues)?p.issues.map(String):(p.issue?[String(p.issue)]:[]);
  if(issue&&!problemIssues.includes(issue))return;
  if(!history&&String(p.status||'active')!=='active')return;
  shown++;
  const lvl=String(p.level||'').toLowerCase();
  const cls=lvl==='error'?'err':'warn';
  const files=Array.isArray(p.files)&&p.files.length?p.files.join(', '):(p.file||'-');
  const debugText=[p.event,p.logger+(p.line?':'+p.line:''),p.exception,p.correlation_id].filter(Boolean).join(' · ');
  const steps=Array.isArray(p.next_steps)?p.next_steps.map(s=>'• '+s).join('\\n'):'-';
  const occurrences=Array.isArray(p.instances)?p.instances.slice(-20):[];
  const occurrenceDetails=occurrences.length?'<details><summary>Vorkommnisse (letzte '+esc(String(occurrences.length))+') · Korrelation belegt keine Kausalität</summary><ul>'+occurrences.map(i=>'<li>'+esc([fmtTime(i.timestamp),i.issue?'Issue #'+i.issue:'ohne Issue',i.correlation_id?'Korrelation '+i.correlation_id:'Korrelation unbekannt',i.line?'Zeile '+i.line:'',i.reason||'Diagnose unbekannt'].filter(Boolean).join(' · '))+(Array.isArray(i.related)&&i.related.length?'<details><summary>Weitere Meldungen derselben Korrelation (Ausschnitt, keine Kausalkette)</summary><ul>'+i.related.map(r=>'<li>'+esc([fmtTime(r.timestamp),r.event,r.gate?'Gate '+r.gate:'',Array.isArray(r.files)?r.files.join(', '):'',r.line?'Zeile '+r.line:'',r.reason].filter(Boolean).join(' · '))+'<br>'+esc(r.title||'')+'<br>Was tun: '+esc(Array.isArray(r.next_steps)?r.next_steps.join(' '):'Befund im Audit prüfen.')+'</li>').join('')+'</ul></details>':'')+'</li>').join('')+'</ul></details>':'';
  const summary='<strong>'+esc(p.title||p.reason||'-')+'</strong>'+(Number(p.count||1)>1?' <span class="badge">'+esc(String(p.count))+'×</span>':'')+'<br>Diagnose: '+esc(p.reason||'Nicht belegt')+(p.exception?' · Klasse: '+esc(p.exception):'')+'<br><span style="color:var(--muted)">Einordnung: '+esc(p.cause||'-')+'<br>Auswirkung: '+esc(p.impact||'-')+'</span>'+occurrenceDetails;
  const issueText=problemIssues.length?problemIssues.map(i=>'#'+i).join(', '):'-';
  tb.innerHTML+='<tr><td style="font-size:.75rem">'+esc(fmtTime(p.last_seen||p.timestamp))+'</td><td>'+esc(statusLabels[p.status]||p.status||'aktiv')+'</td><td class="'+cls+'">'+esc(lvl||'-')+'</td><td>'+esc(typeLabels[p.problem_type]||p.problem_type||p.category||'-')+'</td><td>'+esc(issueText)+'</td><td>'+summary+'</td><td style="white-space:pre-line;font-size:.75rem">'+esc(steps)+'</td><td style="font-size:.75rem">'+esc(files)+'</td><td class="prob-debug-col" style="display:'+(debug?'table-cell':'none')+';font-size:.7rem;color:var(--muted)">'+esc(debugText||'-')+'</td></tr>';
 });
 if(!shown)tb.innerHTML='<tr><td colspan="9" class="empty">Keine passenden aktiven Probleme</td></tr>';
}
document.getElementById('prob-level').addEventListener('change',filterProblems);
document.getElementById('prob-cat').addEventListener('change',filterProblems);
document.getElementById('prob-issue').addEventListener('input',filterProblems);
document.getElementById('prob-history').addEventListener('change',filterProblems);
document.getElementById('prob-debug').addEventListener('change',filterProblems);

let reportRequest=0;
const reportEl=id=>document.getElementById('report-'+id);
async function loadSystemReport(attempt=''){
 const request=++reportRequest;
 const list=reportEl('attempt'),preview=reportEl('preview'),save=reportEl('save');
 save.disabled=true;
 preview.textContent='';
 reportEl('notice').textContent='';
 reportEl('status').textContent='Systemprotokoll wird gelesen …';
 try{
  const response=await apiFetch('/api/v1/dashboard/system-report'+(attempt?'?attempt='+encodeURIComponent(attempt):''));
  if(!response.ok)throw new Error();
  const d=await response.json();
  if(request!==reportRequest)return;
  if(d.unavailable)throw new Error();
  reportEl('status').textContent='Wirksam im Dashboard-Dienst · '+d.level+' · Aufrufverfolgung '+(d.monitoring?'aktiv':'aus')+
   (Number.isFinite(d.bytes)?' · '+(d.bytes/1048576).toFixed(2)+' von 500 MiB':'');
  const notes=[];
  if(d.trace_failed)notes.push(d.trace_error+' · Aufrufverfolgung gestört.');
  if(d.write_failed)notes.push(d.write_error+' · Schreibfehler. Einträge können fehlen.');
  if(d.read_failed)notes.push(d.error+' · Lesefehler. Protokoll nicht verfügbar.');
  if(d.partial)notes.push('Begrenzter Ausschnitt. Ältere oder beschädigte Einträge fehlen.');
  reportEl('choice').hidden=!d.details;
  if(!attempt){
   list.replaceChildren(new Option('Versuch auswählen',''));
   for(const [id,last] of d.attempts){
    const [ms,code,outcome]=last.split(' ');
    list.add(new Option(new Date(Number(ms)).toISOString()+' · '+id+' · '+code+' '+outcome,id));
   }
  }
  if(!d.details)notes.push('Ohne Diagnoserecht enthält die Datei nur den Dienststand.');
  else if(!d.attempts.length||attempt&&!d.report)notes.push('Keine passenden Aufzeichnungen im aktuellen Ausschnitt.');
  reportEl('notice').textContent=notes.join(' ');
  preview.textContent=d.details?d.report:['S.A.M.U.E.L.',d.revision,d.level].join('\\n');
  save.disabled=!preview.textContent;
 }catch(e){
  if(request!==reportRequest)return;
  reportEl('choice').hidden=true;
  reportEl('status').textContent='Systemprotokoll nicht verfügbar. Anmeldung und Dienst prüfen.';
 }
}
document.getElementById('report-refresh').onclick=()=>loadSystemReport();
document.getElementById('report-attempt').onchange=e=>loadSystemReport(e.target.value);
document.getElementById('report-save').onclick=()=>{
 const content=reportEl('preview').textContent;
 if(!content||leavingSession)return;
 const a=document.createElement('a');
 a.href=URL.createObjectURL(new Blob([content],{type:'text/plain;charset=utf-8'}));
 a.download='samuel-fehlerbericht.txt';
 a.click();
 setTimeout(()=>URL.revokeObjectURL(a.href),1000);
};

async function loadLogs(){
 const d=await apiFetch('/api/v1/dashboard/logs').then(r=>r.json());
 const data=d.data||d;
 allLogs=data.entries||[];
 if(!Array.isArray(allLogs))allLogs=[];
 const lc=data.level_counts||{};
 document.getElementById('log-count-error').textContent=fmt(lc.error||0);
 document.getElementById('log-count-warn').textContent=fmt(lc.warn||0);
 document.getElementById('log-count-info').textContent=fmt(lc.info||0);
 const cats=new Set();allLogs.forEach(l=>cats.add(l.category||'unknown'));
 const sel=document.getElementById('log-cat');const cur=sel.value;
 sel.innerHTML='<option value="">Alle Kategorien</option>';
 [...cats].sort().forEach(c=>{sel.innerHTML+='<option value="'+esc(c)+'">'+esc(c)+'</option>';});
 sel.value=cur;
 filterLogs();
}
function filterLogs(){
 const cat=document.getElementById('log-cat').value.toLowerCase();
 const lvl=document.getElementById('log-level').value.toLowerCase();
 const txt=document.getElementById('log-search').value.toLowerCase();
 const tb=document.getElementById('log-body');tb.innerHTML='';
 let shown=0;
 allLogs.forEach((l,idx)=>{
  if(cat&&(l.category||'').toLowerCase()!==cat)return;
  if(lvl&&(l.level||'').toLowerCase()!==lvl)return;
  const str=JSON.stringify(l).toLowerCase();
  if(txt&&!str.includes(txt))return;
  if(++shown>200)return;
  const lc=(l.level||'').toLowerCase();
  const cls=lc==='error'?'err':lc==='warn'||lc==='warning'?'warn':'';
  const meta=l.meta&&typeof l.meta==='object'?l.meta:{};
  const hasMeta=Object.keys(meta).length>0;
  const toggle=hasMeta?'<span class="log-toggle" style="cursor:pointer;color:var(--muted);user-select:none">&#9654;</span>':'';
  const resolved=l.resolved_at?' <span style="background:var(--ok-bg);color:var(--ok);padding:1px 6px;border-radius:3px;font-size:.7rem" title="Behoben am '+esc(fmtTime(l.resolved_at))+'">RESOLVED</span>':'';
  tb.innerHTML+='<tr class="log-row" data-meta-idx="'+idx+'"'+(hasMeta?' style="cursor:pointer"':'')+'>'+
   '<td>'+toggle+'</td>'+
   '<td>'+esc(fmtTime(l.timestamp||'-'))+'</td>'+
   '<td class="'+cls+'">'+esc(l.level||'-')+'</td>'+
   '<td>'+esc(l.category||'-')+'</td>'+
   '<td>'+esc(l.event||'-')+'</td>'+
   '<td>'+esc(l.message||'-')+resolved+'</td>'+
   '<td>'+(l.issue?'#'+esc(String(l.issue)):'-')+'</td></tr>'+
   '<tr class="log-meta-row" data-meta-for="'+idx+'" style="display:none"><td></td>'+
   '<td colspan="6" style="background:var(--page);font-size:.75rem"><pre style="white-space:pre-wrap;margin:0;color:var(--text)">'+esc(JSON.stringify(meta,null,2))+'</pre></td></tr>';
 });
 if(!shown)tb.innerHTML='<tr><td colspan="7" class="empty">Keine passenden Einträge unter den '+allLogs.length+' geladenen Audit- und Freigabeereignissen.</td></tr>';
}
document.getElementById('log-cat').addEventListener('change',filterLogs);
document.getElementById('log-level').addEventListener('change',filterLogs);
document.getElementById('log-search').addEventListener('input',filterLogs);
document.getElementById('log-body').addEventListener('click',e=>{
 const row=e.target.closest('tr.log-row');if(!row)return;
 const idx=row.dataset.metaIdx;if(idx==null)return;
 const meta=document.querySelector('tr.log-meta-row[data-meta-for="'+idx+'"]');
 if(!meta)return;
 const open=meta.style.display!=='none';
 meta.style.display=open?'none':'table-row';
 const tog=row.querySelector('.log-toggle');if(tog)tog.innerHTML=open?'&#9654;':'&#9660;';
});

// #359: Click-Expand fuer OWASP/AI-Act-Codes im Audit-Trail (Workflow-Detail).
// Lazy-laedt die Compliance-Legende beim ersten Klick und togglet die info-row.
document.getElementById('wd-events').addEventListener('click',async e=>{
 const cell=e.target.closest('.trail-info-cell');if(!cell)return;
 const idx=cell.dataset.trailIdx;if(idx==null)return;
 const row=document.querySelector('.trail-info-row[data-trail-info-for="'+idx+'"]');
 if(!row)return;
 const open=row.style.display!=='none';
 if(open){row.style.display='none';return;}
 // Beide Beschreibungen auf einmal zeigen — egal welche Zelle in der Zeile geklickt wurde
 await ensureLegend();
 const evRow=cell.closest('tr');
 const cells=evRow.querySelectorAll('.trail-info-cell');
 let html='';
 cells.forEach(c=>{
  const kind=c.dataset.trailKind;
  // Zellen-Text ist "<code> ⓘ" — nur den Code wollen wir.
  const raw=(c.textContent||'').trim();
  const txt=raw.endsWith('ⓘ')?raw.slice(0,-1).trim():raw;
  if(kind==='owasp'){const desc=owaspDesc(txt);if(desc)html+='<div style="color:var(--warn)"><strong>OWASP '+esc(txt)+':</strong> '+esc(desc)+'</div>';}
  if(kind==='ai_act'){const desc=aiActDesc(txt);const ob=obligationBadge(aiActObligation(txt));if(desc)html+='<div style="color:var(--accent);margin-top:.2rem"><strong>'+esc(txt)+':</strong> '+(ob?ob+' ':'')+esc(desc)+'</div>';}
 });
 if(!html)html='<span style="color:var(--muted);font-style:italic">Keine Beschreibung in Compliance-Legende.</span>';
 const target=row.querySelector('[data-trail-info-content]');
 if(target)target.innerHTML=html;
 row.style.display='table-row';
});

let secOwasp=[];
function renderPermissionDiagnostic(permission){
 if(!permission)return '';
 return '<div class="empty" style="margin-top:.5rem"><strong>'+esc(permission.title||'')+'</strong><br>'+esc(permission.cause||'')+' '+esc(permission.impact||'')+'<br>'+esc((permission.next_steps||[]).join(' '))+'</div>';
}
async function loadSecurity(){
 const d=await apiFetch('/api/v1/dashboard/security').then(r=>r.json());
 const data=d.data||d;
 document.getElementById('sec-total').textContent=fmt(data.total_events||0);
 const pct=data.classified_pct!=null?data.classified_pct+'%':'-';
 document.getElementById('sec-classified').textContent=pct;
 document.getElementById('sec-risks').textContent=fmt(data.active_risks||0);
 const tamper=data.tamper_events||[];
 const banner=document.getElementById('sec-tamper-banner');
 if(tamper.length){
  const external=tamper.filter(t=>t.classification==='external_signature').length;
  const internal=tamper.filter(t=>t.classification==='internal_integrity').length;
  const other=tamper.length-external-internal;
  const parts=[];
  if(external)parts.push(external+' externe Signatur-/Webhook-Prüfung(en)');
  if(internal)parts.push(internal+' interne Integritätsverletzung(en)');
  if(other)parts.push(other+' sonstige Sicherheitsereignis(se)');
  banner.style.display='block';
  banner.innerHTML='<strong>SECURITY ALERT &mdash; '+esc(parts.join('; '))+'</strong>';
 }else{banner.style.display='none';banner.innerHTML='';}
 const bp=data.branch_protection||{};
 const bpDiv=document.getElementById('sec-branch-protection');
 const bpBranch=esc(bp.branch||'main');
 if(!bp.available){
  bpDiv.innerHTML='<div class="empty">SCM unterstuetzt Branch-Protection nicht oder ist nicht verbunden ('+bpBranch+')</div>';
 }else if(bp.error==='permission_denied'){
  bpDiv.innerHTML='<div style="color:var(--warn)"><strong>EINGESCHRAENKT</strong> &mdash; '+bpBranch+' (Branchschutz-Read abgewiesen; Operator prueft Endpoint und Credential gezielt. Mindestrecht unbekannt; das restliche Dashboard bleibt verfuegbar)</div>';
 }else if(bp.error){
  bpDiv.innerHTML='<div style="color:var(--err)"><strong>FEHLER</strong> &mdash; '+bpBranch+' (SCM-Request fehlgeschlagen, siehe Logs)</div>';
 }else if(bp.protected){
  let html='<div style="color:var(--ok)"><strong>AKTIV</strong> &mdash; '+bpBranch+'</div>';
  const rules=bp.rules||{};
  const flags=[];
  if(rules.required_approvals!=null)flags.push('approvals: '+esc(String(rules.required_approvals)));
  if(rules.enable_status_check)flags.push('status-checks');
  if(rules.dismiss_stale_approvals)flags.push('dismiss-stale');
  if(rules.require_signed_commits)flags.push('signed-commits');
  if(flags.length)html+='<div style="font-size:.75rem;color:var(--muted);margin-top:.25rem">'+esc(flags.join(' | '))+'</div>';
  bpDiv.innerHTML=html;
 }else{
  bpDiv.innerHTML='<div style="color:var(--warn)"><strong>FEHLT</strong> &mdash; '+bpBranch+' ist ungeschuetzt. Operator: Branch-Protection auf SCM einrichten.</div>';
 }
 bpDiv.innerHTML+=renderPermissionDiagnostic(bp.permission_diagnostic);
 secOwasp=data.owasp||[];
 const ob=document.getElementById('sec-owasp');ob.innerHTML='';
 if(secOwasp.length){secOwasp.forEach((o,i)=>{const has=(o.recent||[]).length>0;
  ob.innerHTML+='<tr data-owasp-idx="'+i+'" style="cursor:'+(has?'pointer':'default')+'"><td>'+esc(o.id||'-')+'</td><td>'+esc(o.category||o.name||'-')+'</td><td>'+fmt(o.count||0)+'</td><td style="font-size:.75rem;color:var(--muted)">'+esc(o.last||'-')+'</td></tr>';
 });}
 else{ob.innerHTML='<tr><td colspan="4" class="empty">Keine OWASP-Daten</td></tr>';}
 document.getElementById('sec-owasp-recent').innerHTML='';
 const barrier=data.barriers||[];
 const bb=document.getElementById('sec-barrier');bb.innerHTML='';
 if(barrier.length){
  // #359: OWASP-Spalte als click-expand markieren analog zum Audit-Trail.
  // Tabelle hat 7 Spalten -> colspan="7" auf der Info-Zeile.
  const reversed=barrier.slice().reverse();
  reversed.forEach((b,idx)=>{
   const a=(b.action||'').toLowerCase();
   const bg=a==='blocked'?'background:rgba(239,68,68,.15)':a==='warn'?'background:rgba(251,191,36,.12)':'';
   const ow=b.owasp||'';
   const owCell=ow?'<td class="barrier-info-cell" data-barrier-idx="'+idx+'" style="cursor:pointer;border-bottom:1px dotted var(--muted)" title="Klick fuer Erklaerung">'+esc(ow)+' &#9432;</td>':'<td>-</td>';
   bb.innerHTML+='<tr style="'+bg+'"><td>'+esc(fmtTime(b.timestamp||'-'))+'</td><td>'+(b.issue?'#'+esc(String(b.issue)):'-')+'</td><td>'+esc(b.step||'-')+'</td><td>'+esc(b.event||'-')+'</td><td>'+esc(b.action||'-')+'</td>'+owCell+'<td>'+esc(b.detail||'-')+'</td></tr>'+
    '<tr class="barrier-info-row" data-barrier-info-for="'+idx+'" style="display:none"><td colspan="7" data-barrier-info-content style="font-size:.75rem;background:var(--surface);padding:.5rem .75rem;color:var(--text)"></td></tr>';
  });
 }
 else{bb.innerHTML='<tr><td colspan="7" class="empty">Keine Schranken-Events</td></tr>';}
 const otel=data.otel_calls||[];
 const ot=document.getElementById('sec-otel');ot.innerHTML='';
 if(otel.length){otel.forEach(o=>{
  ot.innerHTML+='<tr><td>'+esc(fmtTime(o.timestamp||'-'))+'</td><td>'+esc(o['gen_ai.system']||'-')+'</td><td>'+esc(o['gen_ai.request.model']||'-')+'</td><td>'+(o['gen_ai.usage.input_tokens']!=null?fmt(o['gen_ai.usage.input_tokens']):'-')+'</td><td>'+(o['gen_ai.usage.output_tokens']!=null?fmt(o['gen_ai.usage.output_tokens']):'-')+'</td><td>'+(o['gen_ai.usage.total_tokens']!=null?fmt(o['gen_ai.usage.total_tokens']):'-')+'</td><td>'+(o['gen_ai.client.operation.duration']!=null?Number(o['gen_ai.client.operation.duration']).toFixed(0):'-')+'</td><td>'+esc(o['gen_ai.response.finish_reasons']||'-')+'</td><td>'+esc(o.task||'-')+'</td></tr>';
 });}
 else{ot.innerHTML='<tr><td colspan="9" class="empty">Keine OTel-Calls</td></tr>';}
 const tb2=document.getElementById('sec-tamper');tb2.innerHTML='';
 if(tamper.length){tamper.forEach(t=>{const remediation=Array.isArray(t.remediation)?t.remediation.join(' · '):(t.remediation||'-');const subject=[t.run?'Run '+t.run:'',t.issue?'#'+t.issue:''].filter(Boolean).join(' / ')||'-';tb2.innerHTML+='<tr><td>'+esc(fmtTime(t.ts||'-'))+'</td><td><strong>'+esc(t.summary||t.event||'-')+'</strong><br><span style="font-size:.7rem;color:var(--muted)">'+esc(t.event||'-')+' · '+esc(t.level||'-')+' · '+esc(t.owasp||'-')+'</span></td><td>'+esc(t.source||'-')+'<br><span style="font-size:.7rem;color:var(--muted)">'+esc(t.component||'-')+'</span></td><td>'+esc(t.detail||'-')+'<br><span style="font-size:.7rem;color:var(--muted)">Auswirkung: '+esc(t.impact||'-')+'<br>Maßnahme: '+esc(remediation)+'</span></td><td>'+esc(subject)+'</td></tr>';});}
 else{tb2.innerHTML='<tr><td colspan="5" class="empty">Keine Tamper-Events</td></tr>';}
}
document.getElementById('sec-owasp').addEventListener('click',e=>{
 const tr=e.target.closest('tr[data-owasp-idx]');if(!tr)return;
 const idx=parseInt(tr.dataset.owaspIdx,10);const o=secOwasp[idx];
 if(!o||!(o.recent||[]).length)return;
 const box=document.getElementById('sec-owasp-recent');
 let html='<div class="section" style="margin-top:.5rem"><h3 style="font-size:.85rem;color:var(--muted);text-transform:uppercase;margin-bottom:.5rem">'+esc(o.id)+' &mdash; '+esc(o.category)+' (Recent '+o.recent.length+')</h3><table><thead><tr><th>Zeit</th><th>Event</th><th>Message</th><th>Issue</th></tr></thead><tbody>';
 o.recent.forEach(r=>{html+='<tr><td>'+esc(fmtTime(r.timestamp||'-'))+'</td><td>'+esc(r.event||'-')+'</td><td>'+esc(r.message||'-')+'</td><td>'+(r.issue?'#'+esc(String(r.issue)):'-')+'</td></tr>';});
 html+='</tbody></table></div>';
 box.innerHTML=html;box.scrollIntoView({behavior:'smooth',block:'nearest'});
});

// #359: Click-Expand fuer OWASP-Code im Schranken-Protokoll. Pattern analog
// zum Audit-Trail-Handler weiter oben — eine Helper-freie Inline-Variante.
document.getElementById('sec-barrier').addEventListener('click',async e=>{
 const cell=e.target.closest('.barrier-info-cell');if(!cell)return;
 const idx=cell.dataset.barrierIdx;if(idx==null)return;
 const row=document.querySelector('.barrier-info-row[data-barrier-info-for="'+idx+'"]');
 if(!row)return;
 const open=row.style.display!=='none';
 if(open){row.style.display='none';return;}
 await ensureLegend();
 const raw=(cell.textContent||'').trim();
 const txt=raw.endsWith('ⓘ')?raw.slice(0,-1).trim():raw;
 const desc=owaspDesc(txt);
 const target=row.querySelector('[data-barrier-info-content]');
 if(target){
  target.innerHTML=desc
   ?'<div style="color:var(--warn)"><strong>OWASP '+esc(txt)+':</strong> '+esc(desc)+'</div>'
   :'<span style="color:var(--muted);font-style:italic">Keine Beschreibung in Compliance-Legende.</span>';
 }
 row.style.display='table-row';
});

async function loadCompliance(){
 // #252: OWASP Top-10 + EU AI Act Artikel-Erklärungen
 const d=await apiFetch('/api/v1/dashboard/compliance/legend').then(r=>r.json());
 const ot=document.getElementById('comp-owasp');ot.innerHTML='';
 (d.owasp||[]).forEach(r=>{
  ot.innerHTML+='<tr><td><strong>'+esc(r.id||'-')+'</strong></td><td>'+esc(r.name||'-')+'</td><td style="font-family:monospace;font-size:.75rem;color:var(--muted)">'+esc(r.key||'-')+'</td><td>'+esc(r.description||'-')+'</td></tr>';
 });
 const frameworks=document.getElementById('comp-frameworks');
 frameworks.innerHTML=(d.frameworks||[]).map(f=>{
  if(f.status==='invalid')return '<p>'+esc(f.definition||'Mapping')+': Definition ungültig</p>';
  const controls=(f.controls||[]).map(c=>'<li>'+esc(c.id||'-')+': '+esc(c.description||'')+'</li>').join('');
  return '<details><summary>'+esc(f.framework||'')+' · '+esc(f.version||'')+' · Mapping '+esc(f.mapping_version||'')+' · advisory</summary><p>Mappingdigest: <code>'+esc(f.mapping_digest||'')+'</code></p><ul>'+controls+'</ul></details>';
 }).join('');
 // #373/#374: aktive Deployment-Risikoklasse sichtbar + editierbar machen —
 // sonst wirkt ein "freiwillig" an einem Hochrisiko-Deployment irrefuehrend.
 const rcDiv=document.getElementById('aiact-riskclass');
 if(rcDiv){
  const rc=d.ai_act_risk_class||'';
  const src=d.ai_act_risk_class_source||'';
  const high=rc==='high_risk';
  const locked=src==='env';
  const opts=['minimal_risk','limited_risk','high_risk'].map(k=>'<option value="'+k+'"'+(k===rc?' selected':'')+'>'+esc(riskClassLabel(k))+'</option>').join('');
  let html='Deployment-Risikoklasse: <select id="rc-select" onchange="saveRiskClass(this.value)"'+(locked?' disabled':'')+' style="background:var(--surface-strong);color:var(--text);border:1px solid var(--border);border-radius:3px;padding:.15rem .3rem;font-size:.8rem">'+opts+'</select>';
  if(locked)html+=' <span style="color:var(--muted)">per <code>SAMUEL_RISK_CLASS</code> env fixiert</span>';
  html+='<div style="margin-top:.3rem;color:var(--muted)">'
   +(high
     ?'Die High-Risk-Artikel (12-15) sind hier <strong>Pflicht</strong> — SAMUEL liefert die Compliance-Instrumente des ueberwachten Systems.'
     :'Pflicht ist nur Art. 50 (gilt fuer alle Systeme); Art. 12-15 adressieren Hochrisiko-Systeme und sind hier freiwillig uebererfuellt.')
   +'</div>';
  rcDiv.innerHTML=html;
 }
 // #270: LLM-Code-Kennzeichnung (externe Sichtbarkeit) — Toggle + Verbosity.
 const atDiv=document.getElementById('aiact-attribution');
 if(atDiv){
  const a=d.attribution||{};
  const on=!!a.enabled;const locked=!!a.locked;const vb=a.verbosity||'minimal';
  const vopts=['minimal','full'].map(k=>'<option value="'+k+'"'+(k===vb?' selected':'')+'>'+k+'</option>').join('');
  let h='<label class="toggle" style="vertical-align:middle"><input type="checkbox" id="attr-toggle" '+(on?'checked':'')+(locked?' disabled':'')+' onchange="saveAttribution()"><span class="slider"></span></label>';
  h+=' <span style="vertical-align:middle">Externe Kennzeichnung '+(on?'<strong style="color:var(--ok)">an</strong>':'<strong style="color:var(--warn)">aus</strong>')+'</span>';
  h+=' &nbsp; Ausfuehrlichkeit: <select id="attr-verbosity" onchange="saveAttribution()"'+(locked?' disabled':'')+' style="background:var(--surface-strong);color:var(--text);border:1px solid var(--border);border-radius:3px;padding:.15rem .3rem;font-size:.8rem">'+vopts+'</select>';
  if(locked)h+='<div style="margin-top:.3rem;color:var(--warn)">Bei Risikoklasse <code>high_risk</code> ist die Kennzeichnung Pflicht (Art. 50) und nicht abschaltbar.</div>';
  else if(!on)h+='<div style="margin-top:.3rem;color:var(--warn)">Hinweis: KI-generierter Code wird extern nicht als solcher gekennzeichnet. Die Audit-Spur bleibt erhalten.</div>';
  atDiv.innerHTML=h;
 }
 const at=document.getElementById('comp-aiact');at.innerHTML='';
 (d.ai_act||[]).forEach(r=>{
  at.innerHTML+='<tr><td><strong>'+esc(r.article||'-')+'</strong></td><td>'+(obligationBadge(r.obligation)||'-')+'</td><td>'+esc(r.description||'-')+'</td></tr>';
 });
}

// #374: Deployment-Risikoklasse persistieren (config/compliance.json). Bei
// Erfolg Cache invalidieren und Tab neu laden, damit Badges + Tooltip-Cache
// die abgeleiteten Obligationen neu rechnen.
async function saveRiskClass(v){
 try{
  const r=await apiFetch('/api/v1/settings/risk-class',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({risk_class:v})});
  const j=await r.json();
  if(r.ok){showToast('Risikoklasse = '+riskClassLabel(v),'ok');complianceCache=null;await loadCompliance();}
  else{showToast('Fehler: '+(j.error||JSON.stringify(j)),'err');}
 }catch(err){showToast('Netzwerk-Fehler: '+err,'err');}
}

// #270: LLM-Code-Kennzeichnung persistieren (features.json + privacy.json).
// Backend sperrt bei high_risk (Art. 50). Warnung beim Deaktivieren als Toast.
async function saveAttribution(){
 const t=document.getElementById('attr-toggle');const vs=document.getElementById('attr-verbosity');
 if(!t)return;const enabled=t.checked;
 try{
  const body={enabled:enabled};if(vs)body.verbosity=vs.value;
  const r=await apiFetch('/api/v1/settings/attribution',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(body)});
  const j=await r.json();
  if(r.ok){if(j.warning){showToast(j.warning,'err');}else{showToast('Kennzeichnung gespeichert','ok');}complianceCache=null;await loadCompliance();}
  else{showToast('Fehler: '+(j.error||JSON.stringify(j)),'err');t.checked=!enabled;}
 }catch(err){showToast('Netzwerk-Fehler: '+err,'err');}
}

// #334: Dead-Letter-Queue read-only anzeigen.
async function loadDlq(){
 const el=document.getElementById('set-dlq');if(!el)return;
 try{
  const d=await apiFetch('/api/v1/dashboard/dlq').then(r=>r.json());
  const rows=d.entries||[];
  if(!rows.length){el.innerHTML='<div class="empty">DLQ leer</div>';return;}
  let h='<table><thead><tr><th>Zeit</th><th>Event</th><th>Handler</th><th>Fehler</th><th>ID</th></tr></thead><tbody>';
  rows.forEach(r=>{
   h+='<tr><td style="font-size:.75rem;color:var(--muted)">'+esc(fmtTime(r.ts))+'</td><td>'+esc(r.event_name||'-')+'</td><td style="font-size:.75rem;color:var(--muted)">'+esc(r.handler||'-')+'</td><td style="color:var(--err)">'+esc(r.error||'-')+'</td><td style="font-family:monospace;font-size:.7rem;color:var(--faint)">'+esc((r.id||'').slice(0,8))+'</td></tr>';
  });
  h+='</tbody></table>';
  el.innerHTML=h;
 }catch(e){el.innerHTML='<div class="empty">Fehler beim Laden</div>';}
}

const identityRoles=['viewer','auditor','operator','administrator'];
function identityRoleInputs(prefix,selected){
 if(prefix==='new'||(selected.length===1&&['administrator','operator'].includes(selected[0])))return '<select data-identity-profile="'+esc(prefix)+'" aria-label="Kontoprofil"><option value="operator">Operator – Betrieb und Modellrouting</option><option value="administrator" '+(selected[0]==='administrator'?'selected':'')+'>Admin – vollständige Verwaltung</option></select>';
 const active=new Set(selected||[]);
 return identityRoles.map(role=>'<label style="margin-right:.7rem"><input type="checkbox" data-identity-role="'+esc(prefix)+'" value="'+role+'" '+(active.has(role)?'checked':'')+'> '+role+'</label>').join('');
}
function selectedIdentityRoles(prefix){
 const profile=document.querySelector('[data-identity-profile="'+prefix+'"]');if(profile)return [profile.value];
 return Array.from(document.querySelectorAll('input[data-identity-role="'+prefix+'"]:checked')).map(item=>item.value);
}
async function identityMutation(url,method,body){
 const send=()=>apiFetch(url,{method:method,headers:{'Content-Type':'application/json'},body:JSON.stringify(body||{})});
 const response=await send(),data=await response.json();
 if(!response.ok){showToast(data.code==='identity_last_administrator'?'Mindestens ein aktives Administratorkonto wird benötigt.':(data.error||data.code||'Änderung fehlgeschlagen'),'err');return null;}
 return data;
}
async function createIdentityUser(){
 const username=document.getElementById('identity-new-username').value.trim();
 const password=document.getElementById('identity-new-password').value;
 const roles=selectedIdentityRoles('new');
 const data=await identityMutation('/api/v1/admin/users','POST',{username:username,password:password,roles:roles});
 document.getElementById('identity-new-password').value='';
 if(data){showToast('Benutzer angelegt','ok');await loadSetupWizard();}
}
async function saveIdentityUser(principalId){
 const disabled=document.getElementById('identity-disabled-'+principalId).checked;
 const roles=selectedIdentityRoles(principalId);
 const data=await identityMutation('/api/v1/admin/users/'+principalId,'POST',{roles:roles,disabled:disabled});
 if(data){showToast('Benutzer aktualisiert; bestehende Sitzungen widerrufen','ok');await loadIdentityPanel();}
}
async function revokeIdentitySession(sessionId){
 const data=await identityMutation('/api/v1/admin/sessions/'+sessionId,'DELETE',{});
 if(data){showToast(data.revoked?'Sitzung widerrufen':'Sitzung war bereits widerrufen','ok');await loadIdentityPanel();}
}
async function revokeAllIdentitySessions(){
 const confirmation=document.getElementById('identity-revoke-confirmation').value;
 const data=await identityMutation('/api/v1/admin/sessions/revoke-all','POST',{confirmation:confirmation});
 if(data){updateActor(null);showToast(data.revoked+' Sitzungen widerrufen','ok');await requestApiKey();}
}
async function createIdentityToken(){
 const name=document.getElementById('identity-token-name').value.trim();
 const permissions=document.getElementById('identity-token-permissions').value.split(',').map(value=>value.trim()).filter(Boolean);
 const lifetime=Number(document.getElementById('identity-token-lifetime').value||0);
 const data=await identityMutation('/api/v1/admin/tokens','POST',{name:name,permissions:permissions,lifetime_seconds:lifetime});
 const output=document.getElementById('identity-token-output');
 if(data&&output){output.textContent='Token nur jetzt kopieren: '+data.token;output.style.display='block';}
}
async function revokeIdentityToken(tokenId){
 const data=await identityMutation('/api/v1/admin/tokens/'+tokenId,'DELETE',{});
 if(data){showToast(data.revoked?'Automation-Token widerrufen':'Token war bereits widerrufen','ok');await loadIdentityPanel();}
}
async function loadIdentityPanel(){
 const root=document.getElementById('set-identity');if(!root)return;
 try{
  await ensureAuthMode();
  if(authMode!=='local_identity'){
   root.innerHTML='<p class="setup-note">Legacy-API-Key-Modus. Lokale Identitäten zuerst per CLI bootstrappen und nach vollständiger Client-Inventur explizit umstellen.</p>';
   return;
  }
  const sessionResponse=await apiFetch('/api/v1/auth/session');
  if(!sessionResponse.ok){root.innerHTML='<div class="empty">Nicht angemeldet</div>';return;}
  const sessionData=await sessionResponse.json();updateActor(sessionData.actor);
  const permissions=new Set((currentActor||{}).permissions||[]);
  let html='<p class="setup-note">Angemeldet als <strong>'+esc(currentActor.username||'-')+'</strong> · Rollen: '+esc((currentActor.roles||[]).join(', ')||'keine')+'</p>';
  if(!permissions.has('identity:manage')){root.innerHTML=html+'<div class="empty">Nur Administratoren können Konten und Sitzungen verwalten.</div>';return;}
  const[usersResponse,sessionsResponse,tokensResponse]=await Promise.all([apiFetch('/api/v1/admin/users'),apiFetch('/api/v1/admin/sessions'),apiFetch('/api/v1/admin/tokens')]);
  const users=usersResponse.ok?(await usersResponse.json()).users||[]:[];
  const sessions=sessionsResponse.ok?(await sessionsResponse.json()).sessions||[]:[];
  const tokens=tokensResponse.ok?(await tokensResponse.json()).tokens||[]:[];
  html+='<h3 style="margin:.7rem 0">Konten</h3><p>Neue Konten legst du im Tab Einrichtung an.</p>';
  const admins=users.filter(u=>u.kind==='user'&&!u.disabled&&u.roles.includes('administrator'));
  users.filter(user=>user.kind==='user').forEach(user=>{
   const last=admins.length===1&&admins[0].principal_id===user.principal_id;
   html+='<div class="flag-row" style="display:block"><strong>'+esc(user.username)+'</strong> <span class="badge '+(user.disabled?'badge-warn':'badge-ok')+'">'+(user.disabled?'deaktiviert':'aktiv')+'</span><div style="margin:.4rem 0">'+identityRoleInputs(user.principal_id,user.roles)+'</div><label><input id="identity-disabled-'+user.principal_id+'" type="checkbox" '+(user.disabled?'checked':'')+(last?' disabled':'')+'> deaktiviert</label>'+ (last?' · Letztes aktives Administratorkonto':'')+' <button data-identity-save="'+user.principal_id+'">Speichern</button></div>';
  });

  html+='<details><summary>Erweitert · Sitzungen und Automation</summary><p>Hier kannst du angemeldete Geräte abmelden oder einem externen Client einen zeitlich begrenzten Zugriff geben.</p><h3 style="margin:.7rem 0">Sitzungen</h3><table><thead><tr><th>Principal</th><th>Zuletzt</th><th>Status</th><th></th></tr></thead><tbody>';
  sessions.forEach(row=>{html+='<tr><td>'+esc(row.principal_id)+'</td><td>'+esc(fmtTime(row.last_seen_at))+'</td><td>'+(row.revoked_at?'widerrufen':'aktiv')+'</td><td>'+(row.revoked_at?'':'<button data-session-revoke="'+row.session_id+'">Widerrufen</button>')+'</td></tr>';});
  html+='</tbody></table><div style="margin-top:.6rem"><input id="identity-revoke-confirmation" placeholder="REVOKE ALL SESSIONS"> <button onclick="revokeAllIdentitySessions()">Alle Sitzungen widerrufen</button></div>';
  html+='<div class="section" style="margin-top:.8rem"><h3>Automation-Token einmalig erzeugen</h3><input id="identity-token-name" placeholder="Clientname"> <input id="identity-token-permissions" placeholder="diagnostics:read, audit:read" style="min-width:260px"> <input id="identity-token-lifetime" type="number" min="1" max="31536000" value="3600"><button onclick="createIdentityToken()">Erzeugen</button><div id="identity-token-output" class="warn-item" style="display:none;margin-top:.5rem;overflow-wrap:anywhere"></div></div>';
  html+='<table><thead><tr><th>Automation</th><th>Permissions</th><th>Ablauf</th><th>Status</th><th></th></tr></thead><tbody>';
  tokens.forEach(row=>{html+='<tr><td>'+esc(row.username)+'</td><td>'+esc((row.permissions||[]).join(', '))+'</td><td>'+esc(fmtTime(row.expires_at))+'</td><td>'+(row.revoked_at?'widerrufen':'aktiv')+'</td><td>'+(row.revoked_at?'':'<button data-token-revoke="'+row.token_id+'">Widerrufen</button>')+'</td></tr>';});
  html+='</tbody></table></details>';
  root.innerHTML=html;
  root.querySelectorAll('button[data-identity-save]').forEach(button=>button.addEventListener('click',()=>saveIdentityUser(button.dataset.identitySave)));
  root.querySelectorAll('button[data-session-revoke]').forEach(button=>button.addEventListener('click',()=>revokeIdentitySession(button.dataset.sessionRevoke)));
  root.querySelectorAll('button[data-token-revoke]').forEach(button=>button.addEventListener('click',()=>revokeIdentityToken(button.dataset.tokenRevoke)));
 }catch(error){root.innerHTML='<div class="empty">Identity-Status konnte nicht geladen werden.</div>';}
}

function renderWebhookDiagnostics(data){
 let html='<p>'+esc(data.note||'')+'</p>';
 html+=(data.checks||[]).map(c=>'<details class="section"'+(c.status==='failed'?' open':'')+'><summary><strong>'+esc(c.name)+'</strong> <span class="badge '+(c.status==='ok'?'badge-ok':c.status==='failed'?'badge-err':'badge-warn')+'">'+esc(c.state)+'</span></summary><p>'+esc(c.detail)+'</p>'+(c.observed_at?'<p>Beobachtet: '+esc(c.observed_at)+'</p>':'')+(c.status==='passed'||c.status==='ok'?'':'<p>Nächster Schritt: '+esc(c.fix)+'</p>')+'</details>').join('');
 if(data.hook_observed_at)html+='<p>Hook-Lesestand: '+esc(data.hook_observed_at)+' · '+esc(data.hook_freshness)+'</p>';
 html+=(data.hooks||[]).map((h,i)=>{
  const target=h.target||{};
  const problems=[!h.active?'Hook inaktiv':'',!h.supported_type?'Payload-Typ prüfen':'',!h.json_content?'JSON-Payload einstellen':'',!target.receiver_path?'Zielpfad muss /api/v1/webhook sein':'',target.credentials_or_query?'Ziel enthält Zugangsdaten oder Parameter; im SCM prüfen':'',h.missing_events&&h.missing_events.length?'Fehlende Events: '+h.missing_events.join(', '):''].filter(Boolean);
  let hint='Ziel mit der tatsächlich von außen erreichbaren Samuel-Adresse abgleichen; ein passender Pfad belegt keine Zuordnung zu dieser Instanz.';
  if(data.provider==='gitea')hint+=' '+(target.private_target===true?'Privates/lokales Ziel: ':'Bei internem Ziel: ')+'Gitea-Operator prüft [webhook].ALLOWED_HOST_LIST für genau den benötigten Host; weder * noch pauschal private freigeben.';
  return '<div class="section"><strong>Hook '+(i+1)+': '+esc(target.display||'unbekannt')+'</strong><p>'+esc(problems.join(' · ')||'Aktiv, erwarteter Payload-Typ und Events vorhanden; kein Zustellnachweis.')+'</p><p>Nächster Schritt: '+esc(hint)+'</p></div>';
 }).join('');
 return html+renderPermissionDiagnostic(data.permission_diagnostic);
}
async function loadWebhookDiagnostics(read=false,id='set-webhook'){
 const out=document.getElementById(id);if(!out)return;
 try{
  const r=await apiFetch('/api/v1/dashboard/webhook'+(read?'/read':''),read?{method:'POST',headers:{'Content-Type':'application/json'},body:'{}'}:{});
  if(!r.ok){out.textContent=r.status===403?'Keine Berechtigung für diese Diagnoseaktion. Operator mit Diagnose- bzw. Providerprüfrecht verwenden.':'Webhook-Diagnose nicht lesbar. Anmeldung und Serververbindung prüfen.';return;}
  out.innerHTML=renderWebhookDiagnostics(await r.json());
 }catch(e){out.textContent='Webhook-Diagnose nicht erreichbar. Serververbindung prüfen und Ansicht neu laden.';}
}
function renderSystemDiagnostics(data){
 const labels={passed:'Geprüfte Voraussetzung erfüllt',failed:'Fehler festgestellt',unknown:'Nachweis fehlt oder ist veraltet',degraded:'Eingeschränkt'};
 const freshness={current:'aktuell',stale:'veraltet',unknown:'unbekannt'};
 let html='<details><summary>Technische Prüfumfänge und Quellen</summary><p>'+esc(data.note||'')+'</p><p>'+esc(data.coverage||'')+'</p></details>';
 html+=(data.checks||[]).map(c=>'<details class="section"'+(c.status==='failed'?' open':'')+'><summary><strong>'+esc(c.name)+'</strong> <span class="badge '+(c.status==='passed'?'badge-ok':c.status==='failed'?'badge-err':'badge-warn')+'">'+esc(c.source==='qualification.audit_integrity'&&c.status==='unknown'?'Noch nicht aktuell geprüft':labels[c.status]||labels.unknown)+'</span></summary><p>'+esc(c.expected)+'</p><p>Quelle: '+esc(c.source)+' · Stand: '+esc(c.checked_at||'kein gespeicherter Prüfzeitpunkt')+' · '+esc(freshness[c.freshness]||freshness.unknown)+'</p>'+(c.previous_failure?'<p>Letzter Befund war ein Fehler; kein aktueller Recheck belegt die Behebung.</p>':'')+(c.status==='passed'||c.status==='ok'?'':'<p>Nächster Schritt: '+esc(c.fix)+'</p>')+'</details>').join('');
 return html;
}
async function loadSystemDiagnostics(){
 const out=document.getElementById('set-diagnostics');
 const webhook=document.getElementById('set-webhook');
 if(!out)return;
 try{
  const r=await apiFetch('/api/v1/dashboard/diagnostics');
  if(!r.ok){out.textContent=r.status===403?'Diagnoserecht fehlt. Operator oder Auditor mit diagnostics:read verwenden.':'Betriebsdiagnose nicht lesbar. Anmeldung und Serververbindung prüfen.';if(webhook)webhook.textContent='Webhook-Diagnose nicht geladen.';return;}
  const data=await r.json();out.innerHTML=renderSystemDiagnostics(data);
  if(webhook)webhook.innerHTML=renderWebhookDiagnostics(data.webhook||{});
 }catch(e){out.textContent='Betriebsdiagnose nicht erreichbar. Serververbindung prüfen und Ansicht neu laden.';if(webhook)webhook.textContent='Webhook-Diagnose nicht geladen.';}
}
async function loadUpdatePreview(prepare){
 const out=document.getElementById('update-status');
 const button=document.getElementById('update-prepare');
 if(!out||!button)return;
 if(prepare){button.disabled=true;out.textContent='Release wird ausdrücklich geprüft. Die Runtime läuft unverändert weiter.';}
 try{
  const response=await apiFetch(prepare?'/api/v1/dashboard/update/prepare':'/api/v1/dashboard/update',prepare?{
   method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({version:document.getElementById('update-version').value.trim()})
  }:undefined);
  const data=await response.json();
  if(!response.ok){out.textContent='Vorbereitung nicht bestätigt: '+(data.error||'Zugriff oder Zustandsprüfung fehlgeschlagen.');return;}
  const current=data.current||{},binding=current.binding||{},prepared=data.preparation;
  const source={configured:'gebunden; Zielauflösung eingerichtet',missing:'fehlt',invalid:'ungültig',unresolved:'gebunden; Zielauflösung noch nicht eingerichtet'};
  const lines=['Installiert: '+(binding.version||'unbekannt'),'Releasequelle: '+(source[data.source]||'unbekannt')];
  if(prepared){
   lines.push('Vorbereitetes Ziel: '+prepared.target_version+(data.stale?' — veraltet, erneut vorbereiten':''));
   lines.push('Signiertes Manifest: '+prepared.manifest_sha256);
   lines.push('Geprüfte Artefakte: '+prepared.artifact_count);
   lines.push('Kompatibilität: deklarierter Updatevertrag erfüllt; tatsächliche Host-/Zielruntimeprüfung steht aus.');
   lines.push('Vor Ausführung sichern: Konfiguration/Secrets, SQLite einschließlich Identität/Freigaben, Authority-Witness, Evidence/Workspaces, Installations-/Projekt-/Toolchainbindungen sowie bisherigen Installer und Releasequelle.');
  }else lines.push('Noch keine erfolgreiche Vorbereitung in diesem Dashboardprozess.');
  const blockers=[...(current.blockers||[]),...((prepared&&prepared.external_blockers)||[])];
  lines.push(blockers.length?'Blocker: '+blockers.join('; '):'Keine lokal beobachteten Blocker. Dies ist keine Hostfreigabe.');
  lines.push(prepared?'SCM-Blocker wurden bei der Vorbereitung gelesen; der Operator muss sie erneut prüfen.':'SCM-Blocker noch nicht geprüft; die passive Ansicht fragt keine externen Dienste ab.');
  lines.push('Erstvertrauen: durch diese Prüfung nicht qualifiziert. Der tatsächliche authentisierte Übergabeweg benötigt eigene Evidence.');
  lines.push('Ausführung ausschließlich durch den lokalen Operator; die Dashboardvorbereitung erteilt keine Hostfreigabe.');
  if(data.operator_command){
   lines.push('Im unabhängig geprüften Bootstrap-Paket auf dem Docker-Host mit denselben Hostrechten ausführen:');
   lines.push(data.operator_command);
   lines.push('Bei abweichendem Installationspräfix dasselbe --root ergänzen. Die CLI prüft Release, State und Blocker erneut und verlangt eine ausdrückliche Bestätigung.');
  }else lines.push('Zuerst eine aktuelle Vorbereitung ohne bekannte Blocker abschließen. Kein Update ausgeführt.');
  out.textContent=lines.join('\\n');
 }catch(e){out.textContent='Updatevorbereitung nicht erreichbar; kein Update ausgeführt.';}
 finally{button.disabled=false;}
}
async function changeSettingsMode(button){
 const operation=button.dataset.operation;
 if(button.disabled||!operation)return;
 const out=document.getElementById('settings-host-result');
 button.disabled=true;
 button.dataset.pending='true';out.className='';
 try{
  await transitionSetup(operation,out);
  out.className='ok';out.textContent=operation==='setup'?'Einstellungen können jetzt bearbeitet werden.':'Betrieb mit den gespeicherten Einstellungen gestartet.';
 }catch(error){out.className='err';out.textContent=error.message;}
 finally{
  delete button.dataset.pending;
  await loadSettings();
 }
}
async function loadSettings(preserveEdits=false){
 const openEditors=()=>Array.from(document.querySelectorAll('#set-llm-config [id^="ed-prov-"]'));
 const editors=openEditors();
 if(preserveEdits&&editors.length)return false;
 loadUpdatePreview(false);
 loadDoctorStatus();
 loadDlq();
 loadIdentityPanel();
 const[sd,st]=await Promise.all([
  apiFetch('/api/v1/dashboard/settings').then(r=>r.json()),
  apiFetch('/api/v1/dashboard/status').then(r=>r.json())
 ]);
 if(openEditors().some(editor=>!editors.includes(editor)))return false;
 const sdata=sd.data||sd;
 const configuration=sdata.configuration||{};
 const session=configuration.session;
 window.__configurationSession=session;
 const setupReady=session&&session.phase==='maintenance'&&session.maintenance&&session.maintenance.step==='setup';
 const operator=!!routingOperator();
 const admin=sdata.can_configure!==false&&!operator;
 const idle=session?.phase==='idle'&&!session.maintenance;
 const editing=session?.phase==='editing';
 const ownDraft=!!session?.owner&&session.owner===(operator?'routing:':'')+(currentActor?.principal_id||'internal-test');
 const setupWrites=configuration.writable===true&&(!session||idle||setupReady);
 const canWriteSettings=admin&&setupWrites;
 const llmEditable=(admin||operator)&&((idle&&(!operator||configuration.mode==='production'))||
  (admin&&setupReady&&canWriteSettings)||(editing&&ownDraft));
 const modeButton=document.getElementById('settings-host-mode');
 const openSettings=admin&&sdata.host_control===true&&configuration.mode==='production'&&idle;
 const startProduction=sdata.host_control===true&&canWriteSettings&&setupReady;
 const settingsNote=canWriteSettings?'Änderungen werden beim Betriebsstart wirksam.':
  !admin?'Nur lesbar. Ein Administrator kann diese Einstellung im Setup ändern.':
  openSettings?'Zum Ändern oben „Admin-Einstellungen bearbeiten“ wählen.':
  !session||idle?'Zum Ändern den Dienst im Setupmodus öffnen.':
  session.phase==='maintenance'?'Den Wechsel am Host abschließen und den Status neu laden.':
  'Erst die laufende Konfigurationsänderung abschließen.';
 const routeNote=llmEditable?(editing?'Änderungen werden im eigenen Entwurf gespeichert.':
  operator?'Du kannst die bereits eingerichteten Anbieter zuordnen.':''):
  !session?'Konfigurationsstatus fehlt. Dienst prüfen und neu laden.':
  editing&&!ownDraft?'Ein anderes Konto bearbeitet den Entwurf. Nach dem Abschluss neu laden.':
  operator&&configuration.mode!=='production'?'Als Operator kannst du Modelle nach dem Betriebsstart zuordnen.':
  session.phase==='maintenance'?'Den Moduswechsel am Host abschließen.':
  'Konfiguration gesperrt. Den aktuellen Vorgang abschließen oder den vorherigen Stand wiederherstellen lassen.';
 const sourceTasks=session?.before?.['llm/defaults.json']?.tasks;
 const boundDefault=operator&&Object.values(sourceTasks||sdata.llm_config||[]).some(row=>row.base_url);
 document.getElementById('settings-doc-note').textContent=settingsNote;
 document.getElementById('settings-flags-note').textContent=openSettings?'':settingsNote;
 document.getElementById('settings-default-note').textContent=llmEditable&&boundDefault?
  'Eine Aufgabe hat eine eigene Serveradresse. Nur ein Administrator kann die Standardanbieter ändern.':routeNote;
 document.getElementById('settings-tasks-note').textContent=routeNote;
 modeButton.hidden=!(openSettings||startProduction);
 if(!modeButton.hidden){
  modeButton.dataset.operation=openSettings?'setup':'start';
  modeButton.textContent=openSettings?'Admin-Einstellungen bearbeiten':'Einstellungen übernehmen und Betrieb starten';
  modeButton.disabled=modeButton.dataset.pending==='true';
 }
 document.getElementById('settings-flags-edit').hidden=!openSettings;
 const configMode=document.getElementById('set-config-mode');
 if(configMode){
  const writable=configuration.writable===true;
  const restart=configuration.restart_required===true;
  configMode.innerHTML='<span class="badge '+(writable?'badge-warn':'badge-info')+'">'+esc(configuration.mode||'production')+'</span> '
   +(writable?'Setup aktiv.':llmEditable?'Modellzuweisungen sind bearbeitbar.':esc(routeNote))
   +(restart?' <span class="badge warn">Gespeicherter und wirksamer Stand weichen ab</span>':'');
  const profiles=configuration.effective_prompt_profiles||[];
  if(profiles.length)configMode.innerHTML+='<details><summary>Wirksame Promptprofile · kein automatischer Qualitätsnachweis</summary>'+profiles.map(p=>'<p>'+esc(p.task+' / '+p.route+' / '+p.provider+' / '+p.model+' / '+p.classification)+'<br><small>'+esc(p.source+' / '+p.name+' / '+p.content_sha256)+'</small></p>').join('')+'</details>';
  if(session){
   if(sdata.managed_first_start){
    configMode.innerHTML+='<p>Ersteinrichtung aktiv. Gespeicherte Repository- und Modellzugänge werden beim Betriebsstart geladen. Als Admin unter Einrichtung den Start prüfen.</p>';
   }else if(session.phase==='maintenance'){
    configMode.innerHTML+='<p>Hostwartung aktiv. Neue Arbeit bleibt gesperrt. '+(startProduction?'Nach dem Speichern hier den Betrieb starten.':setupReady?'Einrichtung abschließen und Production ausdrücklich über den lokalen Operatorweg starten.':session.maintenance&&session.maintenance.step==='stopped'?'Registrierung abgeschlossen; Runtime bleibt gestoppt. Setup oder Production ausdrücklich über den lokalen Operatorweg starten.':'Der Moduswechsel ist nicht abgeschlossen. Den gebundenen Operatoraufruf erneut ausführen; das Dashboard kann die Sperre nicht aufheben.')+'</p>';
    if(setupReady&&canWriteSettings)configMode.innerHTML+=' <button id="configuration-enter">Konfiguration bearbeiten</button>';
   }else if(session.phase==='idle'){
    if(llmEditable)configMode.innerHTML+='<p>Modelle unter LLM Task Configuration zuordnen. Die Standardanbieter stehen unter LLM Default &amp; Fallback.</p>';
   }else{
    configMode.innerHTML+='<p>Konfigurationsmodus: '+esc(session.phase)+' · Version '+esc(session.version)+' · Neue Arbeit bleibt gesperrt.</p>'
     +'<p>Aufgaben speichern übernimmt Werte zunächst in den Entwurf. Schedules bleiben im Betrieb dynamisch. Evaluation hat keinen aktiven LLM-Verbraucher.</p>'
     +'<button id="configuration-check">Entwurf prüfen</button> <button id="configuration-apply">'+(session.maintenance?'Übernehmen (Setup bleibt aktiv)':'Übernehmen und Betrieb fortsetzen')+'</button> '
     +'<button id="configuration-cancel">'+(session.maintenance?'Verwerfen (Setup bleibt aktiv)':'Verwerfen und Betrieb fortsetzen')+'</button> '
     +'<button id="configuration-recover">Vorherigen Stand wiederherstellen</button>';
    if(session.preview){
     configMode.innerHTML+='<table><thead><tr><th>Aufgabe / Zeitfenster</th><th>Provider / Modell</th><th>Prompt-Quelle</th><th>Benchmarkhinweis</th></tr></thead><tbody>'
      +(session.preview.routes||[]).map(row=>'<tr><td>'+esc(row.task+' / '+row.route)+'</td><td>'+esc(row.provider+' / '+row.model)+'</td><td>'+esc(row.prompt+' / '+(row.prompt_source.source||'keine')+' / '+((row.prompt_profile||{}).classification||'unknown'))+'<br><small>'+esc((row.prompt_profile||{}).content_sha256||'')+'</small>'+'</td><td>'+esc(((row.advisory||{}).suitability||{}).status||'unbekannt')+' · '+esc(((row.advisory||{}).suitability||{}).index||'keine Daten')+'</td></tr>').join('')+'</tbody></table>'
      +'<p>Betroffene Aufgaben: '+esc((session.preview.affected_tasks||[]).join(', ')||'keine')+'. Benutzerdefinierte Prompts übernehmen keinen Qualitätsnachweis.</p>'
      +'<p>Benchmarkdaten sind Hinweise und blockieren nicht. Verbindungstests sind optional und bestätigen keine erfolgreiche Modellantwort.</p>';
     const source=session.preview.benchmark_source||{};
     configMode.innerHTML+='<p>Benchmarkquelle: '+esc(source.source||'unbekannt')+' · '+esc(source.status||'unbekannt')+' · Datenstand: '+esc(source.fetched_at?new Date(source.fetched_at*1000).toISOString():'unbekannt')+'</p>';
     if(session.preview.environment_override)configMode.innerHTML+='<p>Umgebungsdefault weiterhin wirksam: '+esc(session.preview.environment_override)+'</p>';
    }
    configMode.innerHTML+='<p>Verbindungstests: '+((session.probes||[]).length?(session.probes||[]).map(row=>esc(row.task+': '+(row.valid?'bestanden':'fehlgeschlagen')+' · '+row.at+' · Entwurf '+row.draft_version)).join('<br>'):'nicht getestet')+'</p>';
   }
   for(const action of ['enter','check','apply','cancel','recover','reconcile']){
    const button=document.getElementById('configuration-'+action);
    if(button){
     const recovery=['recover','reconcile'].includes(action);
     if(recovery&&!admin)button.hidden=true;
     else if(!recovery&&action!=='enter'&&(!ownDraft||!['editing','failed'].includes(session.phase)))button.disabled=true;
     else button.addEventListener('click',()=>configurationAction(action));
    }
   }
  }
 }
 const syncLabelsButton=document.getElementById('btn-sync-labels');
 if(syncLabelsButton)syncLabelsButton.disabled=!setupWrites;
 const extension=sdata.extensions||{};
 const extensionDiv=document.getElementById('set-documentation-extension');
 if(extensionDiv){
  const disabled=canWriteSettings?'':' disabled';
  const manifest=extension.manifest_path||'';
  extensionDiv.innerHTML='<div style="display:grid;grid-template-columns:auto minmax(220px,1fr);gap:.55rem;align-items:center;max-width:760px">'
   +'<label>Aktiviert</label><input id="extension-enabled" type="checkbox" '+(extension.enabled?'checked':'')+disabled+'>'
   +'<label>Erforderlich</label><input id="extension-required" type="checkbox" '+(extension.required?'checked':'')+disabled+'>'
   +'<label>Manifestpfad</label><input id="extension-manifest-path" value="'+esc(manifest)+'" placeholder="/srv/samuel/extensions/documentation/capability.json"'+disabled+'>'
   +'<label>Gespeichert</label><div><span class="badge '+(extension.blocked?'badge-err':(extension.available?'badge-ok':'warn'))+'">'+esc(extension.status||'unknown')+'</span> '+esc(extension.reason||'')+'</div>'
   +'<label>Wirksam</label><div><span class="badge '+(extension.effective_blocked?'badge-err':(extension.effective_available?'badge-ok':'warn'))+'">'+esc(extension.effective_status||'unknown')+'</span> '+esc(extension.effective_reason||'')+'</div>'
   +'<label></label><button onclick="saveDocumentationExtension()"'+disabled+'>Speichern</button></div>'
   +'<p style="font-size:.72rem;color:var(--faint);margin-top:.5rem">Contract '+esc(extension.contract_version||'1.0')+' · advisory · Änderung wird erst nach Neustart wirksam.</p>';
 }
 window.__modelCache=sdata.model_cache||{};
 const flagsRaw=sdata.flags||sdata.feature_flags||[];
 const fDiv=document.getElementById('set-flags');fDiv.innerHTML='';
 let flagItems=[];
 if(Array.isArray(flagsRaw)){flagItems=flagsRaw.map(f=>({key:f.key,enabled:!!(canWriteSettings?(f.stored_enabled??f.enabled):f.enabled),description:f.description||''}));}
 else if(typeof flagsRaw==='object'){flagItems=Object.keys(flagsRaw).map(k=>({key:k,enabled:!!flagsRaw[k],description:''}));}
 if(flagItems.length){flagItems.forEach(f=>{
  const desc=f.description?' <span style="color:var(--faint);font-size:.75rem">'+esc(f.description)+'</span>':'';
  const row=document.createElement('div');row.className='flag-row';
  row.innerHTML='<span>'+esc(f.key)+desc+'</span><label class="toggle"><input type="checkbox" aria-label="'+esc(f.key)+'" data-flag="'+esc(f.key)+'" '+(f.enabled?'checked':'')+'><span class="slider"></span></label>';
  fDiv.appendChild(row);
 });
 fDiv.querySelectorAll('input[data-flag]').forEach(inp=>{inp.addEventListener('change',async e=>{
  const name=e.target.getAttribute('data-flag');const enabled=e.target.checked;
  try{
   const r=await apiFetch('/api/v1/settings/flag',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({name:name,enabled:enabled})});
   const j=await r.json();
   if(r.ok){showToast('Gespeichert. Wird beim Betriebsstart wirksam.','ok');}
   else{showToast('Fehler: '+(j.error||JSON.stringify(j)),'err');e.target.checked=!enabled;}
  }catch(err){showToast('Netzwerk-Fehler: '+err,'err');e.target.checked=!enabled;}
 });});
 if(!canWriteSettings){fDiv.querySelectorAll('input[data-flag]').forEach(inp=>{inp.disabled=true;});}
 }else{fDiv.innerHTML='<div class="empty">Keine Feature Flags</div>';}
 const globalCfg=sdata.llm_global_config||{};
 if(session&&session.draft){Object.assign(globalCfg,session.draft['llm.json'].default);}
 const globalDiv=document.getElementById('set-llm-global');
 window.__routingDefault=globalCfg;
 const globalProviders=routingOperator()?[...new Set([globalCfg.provider,...(globalCfg.fallbacks||[])])]:globalCfg.providers||[];
 const selectedFallbacks=globalCfg.fallbacks||[];
 const providerOptions=globalProviders.map(p=>'<option value="'+esc(p)+'"'+(p===globalCfg.provider?' selected':'')+'>'+esc(p)+'</option>').join('');
 globalDiv.innerHTML='<div style="display:grid;grid-template-columns:auto minmax(180px,1fr);gap:.5rem;align-items:start;max-width:620px">'+
  '<label>Prozessdefault</label><div><strong>'+esc(globalCfg.effective_provider||'-')+'</strong> <span style="font-size:.7rem;color:var(--faint)">('+esc(globalCfg.provider_source||'config')+')</span></div>'+
  '<label>Aussagegrenze</label><div style="font-size:.75rem;color:var(--muted)">'+(globalCfg.effective_status==='runtime_adapter'?'Adapter erzeugt; Nutzung nur durch Call-Facts belegt.':'Prozesskonfiguration; kein Adapter-Nachweis.')+(globalCfg.restart_required?' Neustart ausstehend.':'')+'</div>'+
  '<label>Gespeicherter Default</label><select id="set-llm-default">'+providerOptions+'</select>'+
  '<label>Gespeicherte Fallback-Kette</label><div><input id="set-llm-fallbacks" value="'+esc(selectedFallbacks.join(', '))+'" placeholder="openrouter, ollama" style="width:100%"><div style="font-size:.7rem;color:var(--faint);margin-top:.25rem">Kommagetrennt in Ausführungsreihenfolge; Änderungen werden beim Speichern geprüft.</div></div>'+
  '<label></label><button onclick="saveLLMGlobalConfig()" style="width:max-content">Save default/fallback</button></div>';
 if(!llmEditable||boundDefault){globalDiv.querySelectorAll('input,select,button').forEach(el=>{el.disabled=true;});}
 let llmCfg=sdata.llm_config||[];
 if(session&&session.draft){
  llmCfg=Object.entries(session.draft['llm/defaults.json'].tasks).map(([task,cfg])=>{
   const settings=session.draft['llm.json'],provider=cfg.provider||settings.default.provider;
   return {...cfg,task,provider,model:cfg.model||settings[provider]?.model||'',provider_override:cfg.provider||'',model_override:cfg.model||''};
  });
 }
 const cDiv=document.getElementById('set-llm-config');cDiv.innerHTML='';
 if(Array.isArray(llmCfg)&&llmCfg.length){llmCfg.forEach(row=>{
  const task=row.task||'?';
  const prov=row.provider||'-';
  const model=row.model||'-';
  // #312: Edit-Icon mit Spacing + Bleistift-Symbol statt "edit" — Layout-Fix.
  const editIcon=llmEditable?' <button onclick="openLLMTaskEditor(\\''+esc(task)+'\\')" title="Konfiguration bearbeiten" style="margin-left:.75rem">&#9998; edit</button>':'';
  // #348: zeige system_prompt + Source-Badge (welche Cascade-Stufe greift)
  const sp=row.system_prompt||'';
  const promptCol=sp?(' &middot; <span style="color:var(--text)">'+esc(sp)+'</span>'+_promptSourceBadge(row.system_prompt_source||{})):'';
  cDiv.innerHTML+='<div class="flag-row" id="llm-row-'+esc(task)+'" style="align-items:center"><span style="font-weight:600">'+esc(task)+editIcon+'</span><span style="color:var(--muted)" id="llm-display-'+esc(task)+'">'+esc(prov)+' / '+esc(model)+(row.provider_override||row.model_override?' · Individuell':' · Projektstandard')+promptCol+'</span></div><div id="llm-edit-'+esc(task)+'" style="display:none;padding:.5rem 0 .75rem 1rem;font-size:.8rem"></div>';
 });}else{cDiv.innerHTML='<div class="empty">Keine LLM-Config</div>';}
 // Save current rows for editor
 window.__llmCfg=llmCfg;
 const apiKeys=sdata.api_keys||[];
 const kDiv=document.getElementById('set-api-keys');kDiv.innerHTML='';
 if(Array.isArray(apiKeys)&&apiKeys.length){apiKeys.forEach(k=>{
  const provider=k.provider||'?';
  const status=k.status||'unknown';
  const color=status==='configured'?'var(--ok)':(status==='missing'?'var(--err)':'var(--warn)');
  // #311-followup: Balance-Anzeige (live bei DeepSeek/OpenRouter, "not provided by API" bei anderen)
  let balanceHtml='';
  if(k.balance!==undefined&&k.balance!==null){
   balanceHtml=' <span style="color:var(--ok);font-weight:600">Balance: $'+Number(k.balance).toFixed(4)+'</span>';
   if(k.balance_note==='live')balanceHtml+=' <span style="color:var(--faint);font-size:.7rem">(live)</span>';
  }else if(k.balance_note){
   balanceHtml=' <span style="color:var(--faint);font-size:.75rem">'+esc(k.balance_note)+'</span>';
  }
  kDiv.innerHTML+='<div class="flag-row"><span>'+esc(provider)+'</span><span style="color:'+color+'">'+esc(status)+balanceHtml+'</span></div>';
 });}else{kDiv.innerHTML='<div class="empty">Keine API-Keys konfiguriert</div>';}
 const ws=st.transfer_warnings||[];
 const wDiv=document.getElementById('set-warnings');
 const wSec=document.getElementById('set-warnings-section');
 if(ws.length){wSec.style.display='';wDiv.innerHTML='';
  ws.forEach(w=>{wDiv.innerHTML+='<div class="warn-item">'+esc(w.provider||'?')+': '+esc(w.warning||w.message||JSON.stringify(w))+'</div>';});
 }else{wSec.style.display='none';}
}

function routingOperator(){
 return currentActor?.roles?.includes('operator')&&!currentActor.permissions.includes('configuration:write');
}
async function configurationAction(action,extra={}){
 const session=window.__configurationSession||{};
 let override=false;
 if(action==='apply'&&(session.probes||[]).some(row=>!row.valid)){
  override=confirm('Ein Verbindungstest ist fehlgeschlagen. Trotzdem bewusst übernehmen?');
  if(!override)return false;
 }
 if(action==='recover'&&!confirm('Den Stand vor dieser Bearbeitung wiederherstellen und den Entwurf verwerfen?'))return false;
 try{
  const payload=JSON.stringify({action:action,version:session.version,revision:session.revision,override_failed_probe:override,...extra});
  const endpoint=routingOperator()?'/api/v1/settings/routing':'/api/v1/settings/configuration'+(action==='probe'?'/probe':'');
  const send=()=>apiFetch(endpoint,{method:'POST',headers:{'Content-Type':'application/json'},body:payload});
  const response=await send(),data=await response.json();

  if(!response.ok){
   showToast((data.error||'Konfiguration konnte nicht geändert werden'),'err');
   if(data.session){window.__configurationSession=data.session;await loadSettings();}
   return false;
  }
  showToast(action==='save'?'Änderung gespeichert und aktiviert.':['stage','stage_prompt','restore_reference'].includes(action)?'Entwurf gespeichert; noch nicht wirksam.':'Konfiguration: '+(data.session.phase==='idle'?'Betrieb freigegeben':data.session.phase==='maintenance'?'Setup bleibt aktiv; Production über den Operatorweg starten.':'Bearbeitungsmodus aktiv'),'ok');
  await loadSettings();return true;
 }catch(error){showToast('Konfigurationsstatus unklar; Ansicht neu laden.','err');return false;}
}

async function saveDocumentationExtension(){
 const enabled=document.getElementById('extension-enabled');
 const required=document.getElementById('extension-required');
 const manifest=document.getElementById('extension-manifest-path');
 if(!enabled||!required||!manifest)return;
 const manifestPath=manifest.value.trim();
 try{
  const response=await apiFetch('/api/v1/settings/extensions/documentation',{
   method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({enabled:enabled.checked,required:required.checked,manifest_path:manifestPath||null})
  });
  const body=await response.json();const data=body.data||body;
  if(response.ok&&data.updated){
   showToast('Documentation Extension gespeichert — Neustart erforderlich','warn');
   await loadSettings();
  }else{showToast('Fehler: '+(data.error||JSON.stringify(data)),'err');}
 }catch(err){showToast('Netzwerk-Fehler: '+err,'err');}
}

// #309/#312: Per-task LLM configuration editor.
const LLM_PROVIDERS=['claude','deepseek','gemini','openai','openrouter','ollama','lmstudio','manual'];
const LLM_PROMPTS=['','senior_python.md','planner.md','docs_writer.md','healer.md','log_analyst.md','reviewer.md','analyst.md'];

// #348: Source-Badge fuer den system_prompt — zeigt auf einen Blick welche
// Cascade-Stufe greift (package, operator-generic, operator-provider:X,
// operator-model:Y) damit der Operator weiss ob sein per-Provider-Override
// gewinnt oder unbeachtet bleibt.
function _promptSourceBadge(src){
 const s=(src&&src.source)||'none';
 let color='var(--faint)',label=s;
 if(s==='package'){color='var(--faint)';}
 else if(s==='operator-generic'){color='var(--accent)';}
 else if(s.indexOf('operator-provider:')===0){color='var(--accent)';}
 else if(s.indexOf('operator-model:')===0){color='var(--ok)';}
 else if(s==='none'){color='var(--err)';label='not found';}
 const path=(src&&src.path)||'';
 const title=path?('Active source: '+s+(path?' ('+path+')':'')):'No prompt source resolved';
 return ' <span title="'+esc(title)+'" style="color:'+color+';font-size:.7rem;border:1px solid '+color+';padding:.05rem .35rem;border-radius:3px;margin-left:.4rem">'+esc(label)+'</span>';
}

// #312: Provider-spezifische Default-URLs. Lokale Provider brauchen URL,
// API-Provider haben fixe Endpoints (Override nur fuer Sonderfaelle).
const LLM_PROVIDER_DEFAULTS={
 claude:    {url:'',                              urlRequired:false, urlNote:'fix: api.anthropic.com'},
 openai:    {url:'',                              urlRequired:false, urlNote:'fix: api.openai.com'},
 deepseek:  {url:'',                              urlRequired:false, urlNote:'fix: api.deepseek.com'},
 gemini:    {url:'',                              urlRequired:false, urlNote:'fix: generativelanguage.googleapis.com'},
 openrouter:{url:'',                              urlRequired:false, urlNote:'fix: openrouter.ai/api/v1 (Gateway, vendor/model-IDs)'},
 ollama:    {url:'http://localhost:11434',        urlRequired:true,  urlNote:'lokaler Ollama-Endpoint'},
 lmstudio:  {url:'http://localhost:1234/v1',      urlRequired:true,  urlNote:'lokaler LM-Studio-Endpoint'},
 manual:    {url:'',                              urlRequired:false, urlNote:'Filesystem-only'}
};

async function openLLMTaskEditor(task){
 if(routingOperator()){
  const row=(window.__llmCfg||[]).find(r=>r.task===task)||{};
  const editor=document.getElementById('llm-edit-'+task);
  editor.style.display='block';
  const original=window.__configurationSession?.before;
  const base=original?.['llm.json']?.default||window.__routingDefault,prior=original?.['llm/defaults.json']?.tasks[task]||{...row,provider:row.provider_override};
  const choices=[...new Set([base.provider,...(base.fallbacks||[]),prior.provider].filter(Boolean))];
  const routeOptions='<option value="">Standard übernehmen</option>'+choices.map(p=>'<option value="'+esc(p)+'">'+esc(p)+'</option>').join('');
  editor.innerHTML='<label>Anbieter <select>'+routeOptions+'</select></label> <label>Modell <input></label> '+
   '<fieldset><legend>Zeitabhängige Route</legend><label><input type="checkbox"> Aktiv</label> <label>Von <input type="time"></label> <label>Bis <input type="time"></label> <label>Anbieter <select>'+routeOptions+'</select></label> <label>Modell <input></label></fieldset><button>Speichern</button>';
  const [provider,timedProvider]=editor.querySelectorAll('select');
  const [model,active,from,to,timedModel]=editor.querySelectorAll('input');
  provider.value=row.provider_override||'';model.value=row.model_override||'';model.placeholder=row.model||'';
  const schedule=row.schedule||{};
  active.checked=schedule.active===true;from.value=schedule.from||'22:00';to.value=schedule.to||'06:00';
  timedProvider.value=schedule.provider||'';timedModel.value=schedule.model||'';
  provider.disabled=Boolean(prior.base_url);
  const fields=editor.querySelector('fieldset');
  fields.disabled=provider.disabled||Object.keys(prior.schedule||{}).some(k=>!['active','from','to','provider','model'].includes(k));
  if(fields.disabled){
   const note=document.createElement('p');note.className='access-note';
   note.textContent=provider.disabled?'Die eigene Serveradresse bindet den Anbieter und den Zeitplan. Als Operator kannst du das Modell ändern.':
    'Dieser Zeitplan enthält zusätzliche Einstellungen. Ein Administrator kann ihn bearbeiten.';
   fields.before(note);
  }
  provider.id='ed-prov-'+task;
  timedProvider.id='ed-sch-prov-'+task;
  for(const [field,source,surface] of [[model,provider,'task'],[timedModel,timedProvider,'schedule']]){
   const ids=modelSuggestionFields(task,surface);
   field.id=ids.model;
   const list=document.createElement('datalist');list.id=ids.list;field.setAttribute('list',ids.list);
   const note=document.createElement('small');note.id=ids.note;note.setAttribute('aria-live','polite');
   field.after(list,note);
   field.oninput=()=>updateModelAssessment(task,undefined,surface);
   source.onchange=()=>loadModelsForProvider(task,undefined,surface);
   loadModelsForProvider(task,undefined,surface);
  }
  editor.querySelector('button').onclick=()=>{
   const config={model:model.value.trim()};
   if(!provider.disabled)config.provider=provider.value;
   if(!fields.disabled)config.schedule={active:active.checked,from:from.value,to:to.value,provider:timedProvider.value,model:timedModel.value.trim()};
   return configurationAction(window.__configurationSession.phase==='idle'?'save':'stage',{task,config});
  };
  return;
 }
 // #351-fix: Library-Liste BEVOR der HTML gerendert wird, damit
 // _buildPromptByProviderSection -> _promptByProviderRow die Selects
 // sofort mit allen Library-Prompts fuellen kann (vorher: Race -> leer).
 await _ensurePromptListLoaded(/*force=*/false);
 const cfg=(window.__llmCfg||[]).find(r=>r.task===task)||{};
 const editDiv=document.getElementById('llm-edit-'+task);
 if(!editDiv)return;
 const opts=p=>'<option value="">Projektstandard übernehmen</option>'+LLM_PROVIDERS.map(x=>'<option value="'+x+'"'+(x===p?' selected':'')+'>'+x+'</option>').join('');
 const propts=p=>LLM_PROMPTS.map(x=>'<option value="'+x+'"'+(x===(p||'')?' selected':'')+'>'+(x||'(none)')+'</option>').join('');
 // Optional suggestions never constrain or replace the entered model ID.
 editDiv.innerHTML='<div style="display:grid;grid-template-columns:auto 1fr;gap:.4rem;max-width:560px">'+
  '<label>Provider</label><select id="ed-prov-'+task+'" onchange="onLLMProviderChange(\\''+task+'\\')">'+opts(cfg.provider_override||'')+'</select>'+
  '<label>Model</label><div style="display:flex;gap:.3rem"><input list="ed-models-'+task+'" id="ed-model-'+task+'" oninput="updateModelAssessment(\\''+task+'\\')" value="'+esc(cfg.model_override||'')+'" placeholder="'+esc(cfg.model||'Projektstandard')+'" style="flex:1"><datalist id="ed-models-'+task+'"></datalist>'+
  '<button onclick="refreshModelsForProvider(\\''+task+'\\')" title="Öffentlichen Modellkatalog aktualisieren">&#x21bb;</button></div>'+
  '<label></label><span id="ed-modelnote-'+task+'" style="color:var(--faint);font-size:.7rem"></span>'+
  '<label>base_url</label><input id="ed-baseurl-'+task+'" onchange="loadModelsForProvider(\\''+task+'\\');loadScheduleModels(\\''+task+'\\')" value="'+esc(cfg.base_url||'')+'" placeholder="auto-fill je Provider">'+
  '<label></label><span id="ed-urlnote-'+task+'" style="color:var(--faint);font-size:.7rem"></span>'+
  '<label>timeout (s)</label><input id="ed-timeout-'+task+'" value="'+esc(cfg.timeout||'')+'" type="number">'+
  // #315: system_prompt-Dropdown dynamisch + View/Edit-Buttons.
  // #348: Source-Badge zeigt welche Cascade-Stufe greift (package/operator-...).
  '<label>system_prompt</label><div style="display:flex;gap:.3rem;align-items:center;flex-wrap:wrap"><select id="ed-sp-'+task+'" style="flex:1">'+propts(cfg.system_prompt)+'</select>'+
  '<button onclick="viewSystemPrompt(\\''+task+'\\')" title="Prompt-Inhalt anzeigen">View</button>'+
  '<button '+((!window.__configurationSession||!['idle','editing'].includes(window.__configurationSession.phase))?'disabled ':'')+'onclick="editSystemPrompt(\\''+task+'\\')" title="Prompt-Inhalt editieren">Edit</button>'+
  (window.__configurationSession?.phase==='maintenance'?'<small class="access-note">Zum Ändern des Prompts oben „Konfiguration bearbeiten“ wählen.</small>':'')+
  '<span id="ed-sp-src-'+task+'">'+_promptSourceBadge(cfg.system_prompt_source||{})+'</span>'+
  '</div>'+
  // #351 L3: faltbare Per-Provider-Override-Section
  '<label></label>'+_buildPromptByProviderSection(task,cfg.system_prompt_by_provider||{})+
  '<label>max_tokens</label><input id="ed-maxt-'+task+'" value="'+esc(cfg.max_tokens||'')+'" type="number">'+
  '<label>reasoning_reserve</label><input id="ed-reason-'+task+'" value="'+esc(cfg.reasoning_reserve||0)+'" type="number" min="0">'+
  '<label></label><span style="color:var(--faint);font-size:.7rem">0 = keine explizite Steuerung, nicht „Reasoning aus“. Eine Zahl reserviert nur bei OpenRouter zusätzliche Output-Tokens; Content max bleibt separat.</span>'+
  '<label>Reasoning-Hinweis</label><div style="font-size:.72rem;color:var(--muted)">'+esc((cfg.reasoning_guidance||{}).semantics||'Keine Metadaten')+'<br><span class="warn">'+esc((cfg.reasoning_guidance||{}).recommendation||'')+'</span></div>'+
  '<label>Kostenhinweis</label><input id="ed-cost-advisory-'+task+'" type="checkbox"'+(cfg.cost_advisory_enabled!==false?' checked':'')+'>'+
  '<label>Überqualifiziert-Marge</label><input id="ed-overqual-margin-'+task+'" value="'+esc(cfg.overqualification_margin_ratio==null?0.2:cfg.overqualification_margin_ratio)+'" type="number" min="0" max="1" step="0.01">'+
  '<label></label><span style="color:var(--faint);font-size:.7rem">Relative Marge auf die Task-Schwelle; 0,20 bedeutet bei Schwelle 50: überqualifiziert ab 60. Der Hinweis ändert das gewählte Modell nicht.</span>'+
  '<label>temperature</label><input id="ed-temp-'+task+'" value="'+esc(cfg.temperature||'')+'" type="number" step="0.1">'+
  '</div>'+
  '<div id="ed-urlerr-'+task+'" style="color:var(--err);font-size:.75rem;margin-top:.25rem;display:none">URL erforderlich fuer diesen Provider</div>'+
  // #316: Schedule (day/night switch).
  buildScheduleSection(task,cfg.schedule||{})+
  '<div id="ed-testresult-'+task+'" style="margin-top:.5rem;display:none;font-size:.8rem"></div>'+
  '<div style="margin-top:.5rem"><button onclick="saveLLMTaskConfig(\\''+task+'\\')">Save</button> '+
  '<button onclick="testLLMConnection(\\''+task+'\\')" id="ed-testbtn-'+task+'" style="margin-left:.5rem">Test</button> '+
  '<button onclick="closeLLMTaskEditor(\\''+task+'\\')" style="margin-left:.5rem">Cancel</button></div>';
 editDiv.style.display='block';
 onLLMProviderChange(task,/*initial=*/true);
 loadModelsForProvider(task,/*currentModel=*/cfg.model_override||'');
 // #315: Prompts-Liste dynamisch laden (Package + Operator-Override)
 loadPromptsForTask(task,cfg.system_prompt||'');
 // #316: Schedule-Models laden falls schedule.provider gesetzt ist
 if(cfg.schedule&&cfg.schedule.provider){
  loadScheduleModels(task);
 }
}

// #315: Dynamisch befuellen — zeigt Package- und Operator-Prompts mit Source-Hint.
// #351: speichert die Liste zusaetzlich in window.__llmPromptList damit die
// Per-Provider-Override-Selects (_promptByProviderRow) sie wiederverwenden.
async function loadPromptsForTask(task,currentPrompt){
 await _ensurePromptListLoaded(/*force=*/true);
 const sel=document.getElementById('ed-sp-'+task);
 if(!sel)return;
 const list=window.__llmPromptList||[];
 if(!list.length)return;  // Fallback: behalte statische Liste
 const opts=['<option value=""'+(currentPrompt?'':' selected')+'>(none)</option>'];
 list.forEach(p=>{
  const tag=p.source==='operator'?' [override]':'';
  const sel2=p.name===currentPrompt?' selected':'';
  opts.push('<option value="'+esc(p.name)+'"'+sel2+'>'+esc(p.name)+esc(tag)+'</option>');
 });
 sel.innerHTML=opts.join('');
 // Per-Provider-Selects neu rendern damit neue Library-Files auftauchen.
 _refreshPromptByProviderSelects();
}

// #351-fix: zentrale Library-Liste laden + cachen. Race-Condition zwischen
// editor-render und loadPromptsForTask hat dazu gefuehrt, dass die
// Per-Provider-Selects beim ersten Editor-Open leer waren.
async function _ensurePromptListLoaded(force){
 if(!force && Array.isArray(window.__llmPromptList) && window.__llmPromptList.length) return;
 try{
  const r=await apiFetch('/api/v1/dashboard/llm/prompts');
  const j=await r.json();const d=j.data||j;
  window.__llmPromptList=(d&&d.prompts)||[];
  const draft=(window.__configurationSession||{}).draft;
  if(draft)Object.keys(draft.prompts||{}).forEach(key=>{const name=key.split('/').pop();if(!window.__llmPromptList.some(p=>p.name===name))window.__llmPromptList.push({name:name,source:'operator'});});
 }catch(e){window.__llmPromptList=window.__llmPromptList||[];}
}

// #351 L3: Per-Provider-Override-Section — Map { provider: filename } im Editor.
// Render initial vorhandene Eintraege als Liste; "+" fuegt eine neue Zeile;
// Remove entfernt eine Zeile. saveLLMTaskConfig sammelt alle Zeilen ein.
function _buildPromptByProviderSection(task,byProvider){
 const entries=byProvider&&typeof byProvider==='object'?Object.entries(byProvider):[];
 const rows=entries.map((kv,i)=>_promptByProviderRow(task,i,kv[0],kv[1])).join('');
 return '<div id="ed-spbp-wrap-'+task+'" style="grid-column:1/3;border-top:1px dashed var(--border);padding-top:.4rem;margin-top:.2rem">'+
  '<div style="display:flex;align-items:center;gap:.4rem;margin-bottom:.3rem">'+
   '<span style="font-weight:600;color:var(--text);font-size:.8rem">Per-Provider Overrides</span>'+
   '<span style="color:var(--faint);font-size:.7rem">verschiedene Prompts pro Provider zuweisen (z.B. lokale 7B-Modelle bekommen ausfuehrlichere Prompts)</span>'+
  '</div>'+
  '<div id="ed-spbp-rows-'+task+'">'+rows+'</div>'+
  '<button onclick="addPromptByProviderRow(\\''+task+'\\')" type="button" style="margin-top:.3rem">+ Provider-Override</button>'+
 '</div>';
}

function _promptByProviderRow(task,idx,provider,filename){
 const provs=LLM_PROVIDERS.map(p=>'<option value="'+p+'"'+(p===provider?' selected':'')+'>'+p+'</option>').join('');
 // Filename-Liste kommt aus window.__llmPromptList (durch loadPromptsForTask
 // gefuellt). Wenn noch nicht geladen, nur den aktuell gespeicherten Wert
 // anbieten — wird beim naechsten Editor-Open dann komplett.
 const list=Array.isArray(window.__llmPromptList)?window.__llmPromptList:[];
 const allNames=new Set(list.map(p=>p.name));
 if(filename)allNames.add(filename);
 const fileOpts='<option value="">(prompt waehlen...)</option>'+
  Array.from(allNames).sort().map(n=>'<option value="'+esc(n)+'"'+(n===filename?' selected':'')+'>'+esc(n)+'</option>').join('');
 return '<div class="spbp-row" data-task="'+esc(task)+'" data-idx="'+idx+'" style="display:flex;gap:.3rem;align-items:center;margin-bottom:.2rem">'+
  '<select class="spbp-prov" style="background:var(--surface-strong);color:var(--text);border:1px solid var(--border);border-radius:3px;padding:.15rem .3rem;font-size:.75rem"><option value="">(provider...)</option>'+provs+'</select>'+
  '<span style="color:var(--faint)">&rarr;</span>'+
  '<select class="spbp-name" style="flex:1;background:var(--surface-strong);color:var(--text);border:1px solid var(--border);border-radius:3px;padding:.15rem .3rem;font-size:.75rem">'+fileOpts+'</select>'+
  '<button onclick="this.parentElement.remove()" type="button" title="Eintrag entfernen">&times;</button>'+
 '</div>';
}

async function addPromptByProviderRow(task){
 const wrap=document.getElementById('ed-spbp-rows-'+task);
 if(!wrap)return;
 // Library-Liste sicherstellen damit der filename-select nicht leer rendert.
 await _ensurePromptListLoaded(/*force=*/false);
 const idx=wrap.querySelectorAll('.spbp-row').length;
 wrap.insertAdjacentHTML('beforeend',_promptByProviderRow(task,idx,'',''));
}

// Sammelt alle Per-Provider-Eintraege im Editor zu einem dict { provider: filename }.
// Leere Provider-Werte oder Filenames werden uebersprungen (UX: User kann Zeile
// hinzufuegen, vor dem Save aber nicht ausfuellen — die wird stillschweigend ignoriert).
function _collectPromptByProvider(task){
 const wrap=document.getElementById('ed-spbp-rows-'+task);
 if(!wrap)return {};
 const out={};
 wrap.querySelectorAll('.spbp-row').forEach(row=>{
  const prov=row.querySelector('.spbp-prov');
  const fname=row.querySelector('.spbp-name');
  const p=prov?prov.value.trim():'';
  const f=fname?fname.value.trim():'';
  if(!p||!f)return;
  // Filename kommt jetzt aus dem Library-Select; .md-Endung ist
  // bei Library-Eintraegen garantiert, fuer den Edge-Case aber sicher.
  out[p]=f.endsWith('.md')?f:(f+'.md');
 });
 return out;
}

// Refreshe alle bekannten Per-Provider-Selects (z.B. nach einem Library-
// Save im Modal): rendere die existing Map neu, damit die neuen Library-
// Eintraege im Dropdown auftauchen.
function _refreshPromptByProviderSelects(){
 ['planning','implementation','review','healing','evaluation','default'].forEach(task=>{
  const wrap=document.getElementById('ed-spbp-rows-'+task);
  if(!wrap)return;
  // Aktuellen Stand einsammeln
  const map=_collectPromptByProvider(task);
  // Rows neu rendern (mit aktualisierter window.__llmPromptList)
  const rows=Object.entries(map).map((kv,i)=>_promptByProviderRow(task,i,kv[0],kv[1])).join('');
  wrap.innerHTML=rows;
 });
}

// #316: Schedule section (day/night switch).
function buildScheduleSection(task,schedule){
 const active=!!(schedule&&schedule.active);
 const fromV=(schedule&&schedule.from)||'22:00';
 const toV  =(schedule&&schedule.to)  ||'06:00';
 const provV=(schedule&&schedule.provider)||'';
 const modelV=(schedule&&schedule.model)||'';
 const provOpts=LLM_PROVIDERS.map(x=>'<option value="'+x+'"'+(x===provV?' selected':'')+'>'+x+'</option>').join('');
 const noteHtml='<span style="color:var(--faint);font-size:.7rem">Mitternacht-Uebergang (z.B. 22:00 - 06:00) wird automatisch behandelt.</span>';
 return '<div style="margin-top:.6rem;border-top:1px dashed var(--border);padding-top:.5rem">'+
  '<div style="font-weight:600;color:var(--text);font-size:.85rem;margin-bottom:.3rem">Schedule (Tag/Nacht-Switch)</div>'+
  noteHtml+
  '<div style="display:grid;grid-template-columns:auto 1fr;gap:.4rem;margin-top:.3rem;max-width:560px">'+
  '<label>active</label><input type="checkbox" id="ed-sch-active-'+task+'"'+(active?' checked':'')+'>'+
  '<label>from (HH:MM)</label><input id="ed-sch-from-'+task+'" value="'+esc(fromV)+'" placeholder="22:00">'+
  '<label>to (HH:MM)</label><input id="ed-sch-to-'+task+'" value="'+esc(toV)+'" placeholder="06:00">'+
  '<label>provider</label><select id="ed-sch-prov-'+task+'" onchange="loadScheduleModels(\\''+task+'\\')"><option value="">(keep current)</option>'+provOpts+'</select>'+
  '<label>model (frei)</label><input id="ed-sch-model-'+task+'" value="'+esc(modelV)+'" list="ed-sch-models-'+task+'" oninput="updateModelAssessment(\\''+task+'\\',undefined,\\'schedule\\')"><datalist id="ed-sch-models-'+task+'"></datalist>'+
  '<label></label><span id="ed-sch-modelnote-'+task+'" aria-live="polite"></span>'+
  '</div></div>';
}

// All three editors use the existing model endpoint and optional datalists.
async function loadScheduleModels(task){return loadModelsForProvider(task,undefined,'schedule');}
function modelSuggestionFields(task,surface){
 const prefix=surface==='schedule'?'ed-sch-':'ed-';
 return {provider:prefix+'prov-'+task,model:prefix+'model-'+task,list:prefix+'models-'+task,note:prefix+'modelnote-'+task,url:'ed-baseurl-'+task};
}

async function loadModelsForProvider(task,currentModel,surface){
 const ids=modelSuggestionFields(task,surface);
 const provEl=document.getElementById(ids.provider);
 const modelEl=document.getElementById(ids.model);
 const listEl=document.getElementById(ids.list);
 const noteEl=document.getElementById(ids.note);
 if(!provEl||!modelEl||!listEl)return;
 const effectiveProvider=()=>provEl.value||(surface==='schedule'?document.getElementById('ed-prov-'+task)?.value:'')||(window.__llmCfg||[]).find(row=>row.task===task)?.provider||'';
 const provider=effectiveProvider();
 const urlEl=document.getElementById(ids.url);
 const baseUrl=urlEl?urlEl.value.trim():'';
 const request={};modelEl.__modelRequest=request;
 const isCurrent=()=>document.getElementById(ids.model)===modelEl&&modelEl.__modelRequest===request&&effectiveProvider()===provider&&(!urlEl||urlEl.value.trim()===baseUrl);
 listEl.innerHTML='';
 listEl.__suggestionStatus='Vorschläge werden geladen; Provider-Verfügbarkeit unbekannt. Freie Eingabe bleibt möglich.';
 updateModelAssessment(task,undefined,surface);
 if(!provider||provider==='manual'){
  listEl.__suggestionStatus=provider==='manual'?'Manual hat keinen Modellkatalog. Freie Eingabe bleibt möglich.':'Kein Vorschlagsprovider gewählt. Freie Eingabe bleibt möglich.';
  updateModelAssessment(task,undefined,surface);return;
 }
 try{
  const cfg=(window.__llmCfg||[]).find(r=>r.task===task)||{};
  const threshold=(((cfg.model_quality||{}).suitability||{}).threshold);
  const margin=Number(cfg.overqualification_margin_ratio==null?0.2:cfg.overqualification_margin_ratio);
  const costAdvisory=cfg.cost_advisory_enabled!==false;
  let url='/api/v1/dashboard/llm/models?provider='+encodeURIComponent(provider);
  if(task)url+='&task='+encodeURIComponent(task);
  if(typeof threshold==='number')url+='&threshold='+encodeURIComponent(String(threshold));
  url+='&margin='+encodeURIComponent(String(margin))+'&cost_advisory='+encodeURIComponent(String(costAdvisory));
  if(baseUrl)url+='&base_url='+encodeURIComponent(baseUrl);
  const r=await apiFetch(url);
  if(r.ok===false)throw new Error(r.status===403?'Dashboard-Recht für Modellvorschläge fehlt; Modell-ID direkt eingeben.':'HTTP '+r.status);
  const j=await r.json();
  if(!isCurrent())return;
  const cache=j.cache||{};window.__modelCache=cache;
  const local=provider==='ollama'||provider==='lmstudio';
  const cacheWarning=!local&&cache.status!=='fresh'?'Katalog '+String(cache.status||'unbekannt')+'; Verfügbarkeit UNKNOWN. ':'';
  const models=(j.models||j.data&&j.data.models)||[];
  listEl.__suggestionStatus=(local?'Endpointliste (keine erfolgreiche Modellprobe)':('OpenRouter-Katalog '+String(cache.status||'unbekannt')))+' · '+models.length+' optionale Vorschläge. Provider-/Kontoverfügbarkeit unbekannt. Freie Eingabe bleibt möglich.';
  if(window.__modelRefreshError&&!local)listEl.__suggestionStatus+=' Letzte Katalogaktualisierung fehlgeschlagen.';
  if(!models.length)listEl.__suggestionStatus+=' Kein Vorschlag vorhanden.'+(local?' Lokalen Modellserver prüfen.':' Unter LLM & Kosten → Modelldaten aktualisieren den öffentlichen Katalog laden.')+'';
  // Build options mit Preis-Annotation
  listEl.innerHTML=models.map(m=>{
   const id=m.model||m.id||'';
   const prompt=m.prompt_per_1k||0;
   const completion=m.completion_per_1k||0;
   let price='';
   if(prompt>0||completion>0){
    price=' ($'+prompt.toFixed(4)+'/$'+completion.toFixed(4)+' per 1k)';
   }
   const ctx=m.context_length?' ['+(m.context_length/1000).toFixed(0)+'k ctx]':'';
   const reasoningInfo=m.reasoning_info||{};
   const reasoning=reasoningInfo.is_reasoning?' [Reasoning: ja]':' [Reasoning: nein]';
   const suitability=m.suitability||{};
   let quality='keine Qualitätsdaten für '+String(suitability.index||'diesen Task');
   let bench=' [Qualität: keine Daten]';
   if(suitability.available){
    const score=Number(suitability.score).toFixed(1);
    const limit=Number(suitability.threshold).toFixed(1);
    const verdict=suitability.status==='overqualified'?'überqualifiziert':(suitability.status==='suitable'?'geeignet':'unterqualifiziert');
    quality=String(suitability.index||'Index')+' '+score+' / Schwelle '+limit+' ('+verdict+')';
    bench=' ['+quality+']';
   }
   const advisory=m.cost_advisory||{};const rec=advisory.recommendation||{};
   let costHint='';
   if(advisory.enabled===false)costHint='; optionaler Kostenhinweis deaktiviert';
   else if(advisory.status==='recommendation_available')costHint='; optionaler Kostenhinweis: '+String(rec.model||'Alternative')+' dominiert beide Preisachsen ('+String(rec.candidate_count||1)+' Kandidat(en), Tie-Break Modell-ID)';
   else if(suitability.status==='overqualified')costHint='; kein belegbarer günstigerer Pareto-Kandidat ('+String(advisory.status||'keine Daten')+')';
   const assessment=cacheWarning+(reasoningInfo.is_reasoning?'Reasoning-Modell':'Kein Reasoning-Modell')+'; '+quality+costHint+'; Quelle: '+String(reasoningInfo.source||'unbekannt');
   return '<option value="'+esc(id)+'" data-assessment="'+esc(assessment)+'">'+esc(id)+esc(price)+esc(ctx)+esc(reasoning)+esc(bench)+'</option>';
  }).join('');
  updateModelAssessment(task,models.length,surface);
 }catch(err){
  if(!isCurrent())return;
  listEl.innerHTML='';
  listEl.__suggestionStatus='Vorschläge nicht erreichbar (UNKNOWN): '+String(err)+'. Freie Eingabe bleibt möglich; keine Modell-ID wird ersetzt.';
  updateModelAssessment(task,undefined,surface);
 }
}

function updateModelAssessment(task,count,surface){
 const ids=modelSuggestionFields(task,surface);
 const modelEl=document.getElementById(ids.model);
 const listEl=document.getElementById(ids.list);
 const noteEl=document.getElementById(ids.note);
 if(!modelEl||!listEl||!noteEl)return;
 const selected=Array.from(listEl.options||[]).find(option=>option.value===modelEl.value);
 noteEl.textContent=(listEl.__suggestionStatus||'Katalogstatus unbekannt. Freie Eingabe bleibt möglich.')+' '+((selected&&selected.dataset.assessment)||'Modell-ID nicht durch diese Liste bestätigt; Verfügbarkeit UNKNOWN.');
}

async function refreshVisibleModelSuggestions(){
 const requests=[];
 const remote=id=>{const el=document.getElementById(id);return el&&el.value&&!['ollama','lmstudio','manual'].includes(el.value);};
 for(const row of window.__llmCfg||[]){
  const task=row.task,edit=document.getElementById('llm-edit-'+task);
  if(!edit||edit.style.display==='none')continue;
  const effective=document.getElementById('ed-prov-'+task)?.value||row.provider;
  if(effective&&!['ollama','lmstudio','manual'].includes(effective))requests.push(loadModelsForProvider(task));
  if(remote('ed-sch-prov-'+task))requests.push(loadScheduleModels(task));
 }
 await Promise.all(requests);
}

async function refreshModelsForProvider(task){
 const provEl=document.getElementById('ed-prov-'+task);
 if(!provEl)return;
 if(provEl.value==='ollama'||provEl.value==='lmstudio'||provEl.value==='manual'){
  await loadModelsForProvider(task);
  await loadScheduleModels(task);
  return;
 }
 const noteEl=document.getElementById('ed-modelnote-'+task);
 if(noteEl)noteEl.textContent='OpenRouter-Daten werden aktualisiert …';
 try{
  await refreshOpenRouterCache();
 }catch(err){
  if(noteEl)noteEl.textContent='Aktualisierung fehlgeschlagen: '+String(err);
  showToast('Modell-Daten konnten nicht aktualisiert werden','err');
 }
}

// #312/#328: Bei Provider-Aenderung URL korrekt halten:
// - Initial-Render: bestehende Config-URL beibehalten, nur Note setzen.
// - Bei explizitem Provider-Wechsel durch User: URL IMMER auf den neuen Default
//   setzen (oder leeren bei API-Providern). Die alte URL gehoerte zum alten
//   Provider und ist fuer den neuen definitiv falsch (#328-User-Report).
function onLLMProviderChange(task,initial){
 const provEl=document.getElementById('ed-prov-'+task);
 const urlEl=document.getElementById('ed-baseurl-'+task);
 const noteEl=document.getElementById('ed-urlnote-'+task);
 if(!provEl||!urlEl||!noteEl)return;
 const meta=LLM_PROVIDER_DEFAULTS[provEl.value]||{};
 if(!initial){
  // Provider-Wechsel: URL auf neuen Default oder leer.
  urlEl.value=meta.url||'';
 }
 noteEl.textContent=meta.urlNote||'';
 // Visual-Hint bei Pflicht-URL ohne Wert
 const errEl=document.getElementById('ed-urlerr-'+task);
 if(errEl){
  if(meta.urlRequired&&!urlEl.value.trim()){
   urlEl.style.borderColor='var(--err)';
   errEl.style.display='block';
  }else{
   urlEl.style.borderColor='';
   errEl.style.display='none';
  }
 }
 // #313: bei Provider-Change auch Models neu laden (nicht beim Initial-Render —
 // das macht openLLMTaskEditor() bereits separat).
 if(!initial){
  loadModelsForProvider(task);
  loadScheduleModels(task);
 }
}

function closeLLMTaskEditor(task){
 const e=document.getElementById('llm-edit-'+task);if(e){e.style.display='none';e.innerHTML='';}
}

async function saveLLMTaskConfig(task){
 const get=id=>{const el=document.getElementById(id);return el?el.value.trim():'';};
 const cfg={};
 cfg.provider=get('ed-prov-'+task);
 const m=get('ed-model-'+task);if(m)cfg.model=m;else cfg.model='';
 const b=get('ed-baseurl-'+task);cfg.base_url=b;
 const t=get('ed-timeout-'+task);if(t)cfg.timeout=Number(t);else cfg.timeout='';
 const sp=get('ed-sp-'+task);cfg.system_prompt=sp;
 // #351 L3: Per-Provider-Map einsammeln. Leere Map -> Backend droppt Field.
 cfg.system_prompt_by_provider=_collectPromptByProvider(task);
 const mx=get('ed-maxt-'+task);if(mx)cfg.max_tokens=Number(mx);else cfg.max_tokens='';
 const rr=get('ed-reason-'+task);if(rr)cfg.reasoning_reserve=Number(rr);else cfg.reasoning_reserve=0;
 const ca=document.getElementById('ed-cost-advisory-'+task);cfg.cost_advisory_enabled=ca?!!ca.checked:true;
 const om=get('ed-overqual-margin-'+task);cfg.overqualification_margin_ratio=om===''?0.2:Number(om);
 const tm=get('ed-temp-'+task);if(tm)cfg.temperature=Number(tm);else cfg.temperature='';
 // #316: Persist a schedule whenever the editor section is present.
 const aEl=document.getElementById('ed-sch-active-'+task);
 if(aEl){
  const sched={
   active:!!aEl.checked,
   from:get('ed-sch-from-'+task),
   to:get('ed-sch-to-'+task),
   provider:get('ed-sch-prov-'+task),
   model:get('ed-sch-model-'+task)
  };
  cfg.schedule=sched;
 }
 if(window.__configurationSession?.phase==='idle'){await configurationAction('save',{task,config:cfg});return;}
 if(window.__configurationSession&&window.__configurationSession.phase!=='idle'&&window.__configurationSession.phase!=='maintenance'){
  await configurationAction('stage',{task:task,config:cfg});return;
 }
 try{
  const r=await apiFetch('/api/v1/settings/llm/task',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({task:task,config:cfg})});
  const j=await r.json();const d=j.data||j;
  if(r.ok&&d.updated){
   showToast('Saved: '+task+(d.restart_required?' — Agent-Neustart erforderlich':''),d.restart_required?'warn':'ok');
   closeLLMTaskEditor(task);
   await loadSettings();
  }else{
   showToast('Fehler: '+(d.error||JSON.stringify(d)),'err');
  }
 }catch(err){showToast('Netzwerk-Fehler: '+err,'err');}
}

async function saveLLMGlobalConfig(){
 const providerEl=document.getElementById('set-llm-default');
 const fallbackEl=document.getElementById('set-llm-fallbacks');
 if(!providerEl||!fallbackEl)return;
 const fallbacks=fallbackEl.value.split(',').map(value=>value.trim()).filter(Boolean);
 if(window.__configurationSession?.phase==='idle'){await configurationAction('save',{config:{provider:providerEl.value,fallbacks}});return;}
 if(window.__configurationSession&&window.__configurationSession.phase!=='idle'&&window.__configurationSession.phase!=='maintenance'){
  await configurationAction('stage',{config:{provider:providerEl.value,fallbacks:fallbacks}});return;
 }
 try{
  const response=await apiFetch('/api/v1/settings/llm/global',{
   method:'POST',headers:{'Content-Type':'application/json'},
   body:JSON.stringify({provider:providerEl.value,fallbacks:fallbacks})
  });
  const body=await response.json();const data=body.data||body;
  if(response.ok&&data.updated){
   showToast('Default/Fallback gespeichert — Agent-Neustart erforderlich'+(data.environment_override?' (SAMUEL_LLM_PROVIDER überschreibt weiterhin)':''),'warn');
   await loadSettings();
  }else{showToast('Fehler: '+(data.error||JSON.stringify(data)),'err');}
 }catch(err){showToast('Netzwerk-Fehler: '+err,'err');}
}

// #314: Test-Connection — POST aktuelle Form-Werte gegen /test-connection,
// Result als Badge unter dem Button.
async function testLLMConnection(task){
 if(window.__configurationSession&&window.__configurationSession.phase!=='idle'&&window.__configurationSession.phase!=='maintenance'){
  if(!confirm('Der Test prüft den gespeicherten Entwurf. Ungespeicherte Formularwerte zuerst als Entwurf speichern. Jetzt testen?'))return;
  await configurationAction('probe',{task:task});return;
 }
 const get=id=>{const el=document.getElementById(id);return el?el.value.trim():'';};
 const row=(window.__llmCfg||[]).find(item=>item.task===task)||{};
 const provider=get('ed-prov-'+task)||row.provider;
 const cfg={};
 const m=get('ed-model-'+task);if(m)cfg.model=m;
 const b=get('ed-baseurl-'+task);if(b)cfg.base_url=b;
 const t=get('ed-timeout-'+task);if(t)cfg.timeout=Number(t);
 const btn=document.getElementById('ed-testbtn-'+task);
 const out=document.getElementById('ed-testresult-'+task);
 if(!provider){if(out){out.style.display='block';out.innerHTML='<span style="color:var(--err)">Provider erforderlich</span>';}return;}
 if(btn){btn.disabled=true;btn.textContent='Prüfe …';}
 if(out){out.style.display='block';out.innerHTML='<span style="color:var(--muted)">Pruefe '+esc(provider)+'...</span>';}
 try{
  const r=await apiFetch('/api/v1/dashboard/llm/test-connection',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({provider:provider,config:cfg})});
  const j=await r.json();const d=j.data||j;
  if(out){
   if(d.valid){
    let msg='<span style="color:var(--ok);font-weight:600">&#10004; Connection OK</span>';
    if(d.detail)msg+=' <span style="color:var(--faint)">('+esc(d.detail)+')</span>';
    if(d.balance!==undefined&&d.balance!==null){
     msg+=' <span style="color:var(--ok);font-weight:600;margin-left:.5rem">Balance: $'+Number(d.balance).toFixed(4)+'</span>';
    }
    out.innerHTML=msg;
   }else{
    out.innerHTML='<span style="color:var(--err);font-weight:600">&#10006; Connection failed: '+esc(d.detail||'unknown')+'</span>';
   }
  }
 }catch(err){
  if(out)out.innerHTML='<span style="color:var(--err)">Netzwerk-Fehler: '+esc(String(err))+'</span>';
 }finally{
  if(btn){btn.disabled=false;btn.textContent='Test';}
 }
}

// System-prompts view and authenticated ConfigurationSession editor.
// Generic, provider and model overrides use the existing draft/preview/apply
// path. Pending or obsolete reads must never replace local operator edits.
function _llmPromptsModal(){
 let m=document.getElementById('prompt-modal');
 if(m)return m;
 m=document.createElement('div');
 m.id='prompt-modal';
 m.style.cssText='display:none;position:fixed;inset:0;background:rgba(0,0,0,0.7);z-index:9999;align-items:center;justify-content:center';
 m.innerHTML='<div style="background:var(--page);border:1px solid var(--border);border-radius:6px;width:80vw;max-width:900px;height:80vh;display:flex;flex-direction:column;padding:1rem">'+
  '<div id="pm-title" style="font-weight:700;font-size:1rem;margin-bottom:.5rem;color:var(--text)"></div>'+
  // #351 L2: optionaler eigener Name fuer "Save as ..." — wenn gefuellt
  // landet die Datei unter dem neuen Namen in der Library statt den
  // Original-Filename zu ueberschreiben.
  '<div id="pm-saveas-row" style="display:none;font-size:.75rem;margin-bottom:.4rem;color:var(--muted);align-items:center;gap:.4rem">'+
   '<span>Save as (optional, eigener Name):</span>'+
   '<input id="pm-saveas" type="text" placeholder="z.B. mein_planner.md" style="flex:1;background:var(--surface-strong);color:var(--text);border:1px solid var(--border);border-radius:4px;padding:.2rem .4rem;font-size:.75rem">'+
   '<span style="color:var(--faint);font-size:.7rem">leer = Original-Name &uuml;berschreiben</span>'+
  '</div>'+
  '<label>Ebene <input id="pm-scope" value="generic" placeholder="generic, provider:ollama oder model:modellname" onchange="_refreshPromptModalContent()"></label>'+
  '<div id="pm-source" style="font-size:.75rem;color:var(--muted);margin-bottom:.5rem"></div>'+
  '<textarea id="pm-content" style="flex:1;background:var(--surface-strong);color:var(--text);border:1px solid var(--border);border-radius:4px;padding:.5rem;font-family:monospace;font-size:.8rem;resize:none;overflow-y:auto"></textarea>'+
  '<div id="pm-error" style="color:var(--err);font-size:.8rem;margin-top:.4rem;display:none"></div>'+
  '<div style="margin-top:.6rem;display:flex;gap:.5rem;justify-content:flex-end">'+
  '<button id="pm-reset" onclick="resetPromptToDefault()" style="display:none" title="Reset to Default — Operator-Override loeschen, Lookup faellt auf naechsthoehere Stufe zurueck">Override entfernen</button>'+
  '<button id="pm-reference" onclick="restoreReferencePrompt()">Referenz für Aufgabe wiederherstellen</button>'+
  '<button id="pm-save" onclick="savePromptModal()" style="display:none">Save</button>'+
  '<button onclick="closePromptModal()">Close</button>'+
  '</div></div>';
 document.body.appendChild(m);
 return m;
}

// Load the explicitly selected prompt layer before allowing edits. Only the
// current modal request may update its content, source or editing controls.
async function _refreshPromptModalContent(){
 const ta=document.getElementById('pm-content');
 const name=ta.dataset.promptName||'';
 if(!name)return;
 const request=String(Number(ta.dataset.promptRequest||0)+1);
 ta.dataset.promptRequest=request;
 const current=()=>ta.dataset.promptRequest===request;
 ta.readOnly=true;
 for(const id of ['pm-save','pm-reset','pm-reference'])document.getElementById(id).disabled=true;
 document.getElementById('pm-source').textContent='Lade...';
 try{
  const scope=document.getElementById('pm-scope').value||'generic';
  const draft=window.__configurationSession&&window.__configurationSession.phase==='editing';
  const r=await apiFetch('/api/v1/dashboard/llm/prompts/'+encodeURIComponent(name)+'?scope='+encodeURIComponent(scope)+(draft?'&draft=1':''));
  const j=await r.json();const d=j.data||j;
  if(!current())return;
  if(!r.ok||typeof d.content!=='string')throw new Error('Prompt konnte nicht geladen werden.');
  ta.value=d.content;
  const src=d.source||{};
  const path=src.path||'(nicht vorhanden)';
  document.getElementById('pm-source').innerHTML=(draft?'Entwurf, noch nicht aktiv: ':'Gespeichert: ')+esc(src.source||'package')+' &mdash; '+esc(path);
  const resetBtn=document.getElementById('pm-reset');
  if(resetBtn){
   const isOperatorOverride=String(src.source||'').startsWith('operator-');
   resetBtn.style.display=isOperatorOverride?'inline-block':'none';
  }
  ta.readOnly=false;
  for(const id of ['pm-save','pm-reset','pm-reference'])document.getElementById(id).disabled=false;
 }catch(err){
  if(current())document.getElementById('pm-source').textContent='Netzwerk-Fehler: '+err;
 }
}

// Saving, deleting and restoring a reference share the same modal ownership.
// Keep inputs intact on rejection; a closed/reopened modal owns its own content.
async function _stagePromptModal(action,extra){
 const ta=document.getElementById('pm-content');
 if(ta.readOnly)return false;
 const request=String(Number(ta.dataset.promptRequest||0)+1);
 ta.dataset.promptRequest=request;
 ta.readOnly=true;
 const controls=['pm-save','pm-reset','pm-reference','pm-saveas','pm-scope'];
 for(const id of controls)document.getElementById(id).disabled=true;
 const saved=window.__configurationSession?.phase==='idle'?await configurationAction('save',{...extra,edit:action}):await configurationAction(action,extra);
 if(ta.dataset.promptRequest!==request)return false;
 for(const id of controls)document.getElementById(id).disabled=false;
 if(!saved){ta.readOnly=false;return false;}
 if(action==='restore_reference')ta.dataset.promptName=window.__configurationSession.draft?.['llm/defaults.json'].tasks[extra.task].system_prompt||(window.__llmCfg||[]).find(row=>row.task===extra.task)?.system_prompt||ta.dataset.promptName;
 else if(extra.operation==='write')ta.dataset.promptName=extra.name;
 await _refreshPromptModalContent();
 return true;
}

async function resetPromptToDefault(){
 const ta=document.getElementById('pm-content');
 if(ta.readOnly){showToast('Prompt zuerst vollständig laden.','warn');return;}
 const name=ta.dataset.promptName||'';
 if(!name)return;
 const scope=document.getElementById('pm-scope').value||'generic';
 if(['idle','editing'].includes(window.__configurationSession?.phase)){
  await _stagePromptModal('stage_prompt',{operation:'delete',name:name,scope:scope});
  return;
 }

 try{
  const r=await apiFetch('/api/v1/dashboard/llm/prompts/'+encodeURIComponent(name),{method:'DELETE'});
  const j=await r.json();const d=j.data||j;
  if(r.ok&&d.deleted){
   showToast('Override geloescht: '+name,'ok');
   _refreshPromptModalContent();
  }else{
   const errEl=document.getElementById('pm-error');
   errEl.textContent='Fehler: '+(d.error||d.reason||JSON.stringify(d));
   errEl.style.display='block';
  }
 }catch(err){
  const errEl=document.getElementById('pm-error');
  errEl.textContent='Netzwerk-Fehler: '+err;
  errEl.style.display='block';
 }
}

async function restoreReferencePrompt(){
 const ta=document.getElementById('pm-content');
 if(ta.readOnly){showToast('Prompt zuerst vollständig laden.','warn');return;}
 await _stagePromptModal('restore_reference',{task:ta.dataset.task});
}

async function viewSystemPrompt(task){
 const sel=document.getElementById('ed-sp-'+task);
 const name=sel?sel.value.trim():'';
 if(!name){showToast('Kein Prompt ausgewaehlt','warn');return;}
 const m=_llmPromptsModal();
 const ta=document.getElementById('pm-content');
 const request=String(Number(ta.dataset.promptRequest||0)+1);
 ta.dataset.promptRequest=request;
 document.getElementById('pm-title').textContent='View: '+name;
 document.getElementById('pm-reference').style.display='none';
 document.getElementById('pm-scope').disabled=true;
 document.getElementById('pm-reset').style.display='none';
 document.getElementById('pm-source').textContent='Lade...';
 document.getElementById('pm-content').value='';
 document.getElementById('pm-content').readOnly=true;
 document.getElementById('pm-save').style.display='none';
 document.getElementById('pm-error').style.display='none';
 // #351 L2: Save-as-Row im View-Mode versteckt
 const saveAsRow=document.getElementById('pm-saveas-row');
 if(saveAsRow)saveAsRow.style.display='none';
 m.style.display='flex';
 try{
  const r=await apiFetch('/api/v1/dashboard/llm/prompts/'+encodeURIComponent(name));
  const j=await r.json();const d=j.data||j;
  if(ta.dataset.promptRequest!==request)return;
  if(r.ok&&d.content){
   document.getElementById('pm-content').value=d.content;
   document.getElementById('pm-source').textContent='Read-only ('+(d.content.length)+' chars)';
  }else{
   document.getElementById('pm-source').textContent='Fehler: '+(d.error||'Prompt nicht gefunden');
  }
 }catch(err){
  if(ta.dataset.promptRequest===request)document.getElementById('pm-source').textContent='Netzwerk-Fehler: '+err;
 }
}

async function editSystemPrompt(task){
 if(!window.__configurationSession||!['idle','editing'].includes(window.__configurationSession.phase)){
  showToast('Zuerst im Konfigurationstab den Konfigurationsmodus aktivieren.','warn');return;
 }
 const sel=document.getElementById('ed-sp-'+task);
 const name=sel?sel.value.trim():'';
 if(!name){showToast('Kein Prompt ausgewaehlt','warn');return;}
 const m=_llmPromptsModal();
 document.getElementById('pm-title').textContent='Edit: '+name;
 document.getElementById('pm-source').textContent='Lade...';
 document.getElementById('pm-content').value='';
 document.getElementById('pm-content').readOnly=false;
 const ta=document.getElementById('pm-content');
 ta.dataset.promptName=name;
 ta.dataset.task=task;
 document.getElementById('pm-reference').style.display='inline-block';
 document.getElementById('pm-scope').disabled=false;
 document.getElementById('pm-scope').value='generic';
 document.getElementById('pm-save').style.display='inline-block';
 document.getElementById('pm-error').style.display='none';
 // #351 L2: Save-as-Input nur im Edit-Mode anzeigen + leer initialisieren
 const saveAsRow=document.getElementById('pm-saveas-row');
 if(saveAsRow)saveAsRow.style.display='flex';
 const saveAsInput=document.getElementById('pm-saveas');
 if(saveAsInput){saveAsInput.value='';saveAsInput.disabled=false;}
 m.style.display='flex';
 _refreshPromptModalContent();
}

async function savePromptModal(){
 const ta=document.getElementById('pm-content');
 if(ta.readOnly){showToast('Prompt zuerst vollständig laden.','warn');return;}
 const origName=ta.dataset.promptName||'';
 const content=ta.value;
 const errEl=document.getElementById('pm-error');
 errEl.style.display='none';
 if(!origName){errEl.textContent='Kein Name gesetzt';errEl.style.display='block';return;}
 if(!content.trim()){errEl.textContent='Inhalt darf nicht leer sein';errEl.style.display='block';return;}
 // #351 L2: optionaler eigener Name. Wenn gesetzt -> speichert als
 // <eigener_name>.md in der Library statt das Original zu ueberschreiben.
 const saveAsEl=document.getElementById('pm-saveas');
 const saveAs=saveAsEl?saveAsEl.value.trim():'';
 let targetName=origName;
 if(saveAs){
  // Frontend-seitige Sanity-Pruefung; Backend validiert nochmal hart.
  // (Backslash via charCodeAt damit der Python-f-string nicht mit
  // backslash-escapes brechen kann, siehe Memory feedback_dashboard_js_escapes.)
  let hasBack=false;for(let i=0;i<saveAs.length;i++){if(saveAs.charCodeAt(i)===92){hasBack=true;break;}}
  if(saveAs.indexOf('/')>=0||hasBack||saveAs.indexOf('..')>=0){
   errEl.textContent='Save-as Name darf keine Pfad-Separatoren oder ".." enthalten';
   errEl.style.display='block';return;
  }
  targetName=saveAs.endsWith('.md')?saveAs:(saveAs+'.md');
 }
 if(['idle','editing'].includes(window.__configurationSession?.phase)){
  const scope=document.getElementById('pm-scope').value||'generic';
  await _stagePromptModal('stage_prompt',{operation:'write',name:targetName,scope:scope,content:content});
  return;
 }
 try{
  // #357: kein scope mehr — Modal-Save schreibt immer in die Library
  // (config/llm/prompts/<name>). Per-Provider-Zuweisung erfolgt ueber den
  // Task-Editor (system_prompt_by_provider, #351).
  const r=await apiFetch('/api/v1/dashboard/llm/prompts/'+encodeURIComponent(targetName),{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({content:content})});
  const j=await r.json();const d=j.data||j;
  if(r.ok&&d.saved){
   showToast('Prompt gespeichert: '+targetName,'ok');
   // Wenn unter neuem Namen gespeichert: Modal-Inhalt auf neuen Namen umstellen
   // damit weitere Edits an der neuen Datei landen.
   if(saveAs){ta.dataset.promptName=targetName;document.getElementById('pm-title').textContent='Edit: '+targetName;saveAsEl.value='';}
   _refreshPromptModalContent();
   // #351-fix: refresh aller Task-system_prompt-Dropdowns + Per-Provider-
   // Selects, damit die neue Library-Datei sofort waehlbar ist (vorher
   // erforderte das einen kompletten Editor-Reload).
   ['planning','implementation','review','healing','evaluation','default'].forEach(t=>{
    const s=document.getElementById('ed-sp-'+t);
    if(s)loadPromptsForTask(t,s.value);
   });
  }else{
   errEl.textContent='Fehler: '+(d.error||JSON.stringify(d));
   errEl.style.display='block';
  }
 }catch(err){
  errEl.textContent='Netzwerk-Fehler: '+err;
  errEl.style.display='block';
 }
}

function closePromptModal(){
 const ta=document.getElementById('pm-content');
 if(ta){ta.dataset.promptRequest=String(Number(ta.dataset.promptRequest||0)+1);ta.readOnly=true;}
 const m=document.getElementById('prompt-modal');
 if(m)m.style.display='none';
 const saveAsRow=document.getElementById('pm-saveas-row');
 if(saveAsRow)saveAsRow.style.display='none';
 const resetBtn=document.getElementById('pm-reset');
 if(resetBtn)resetBtn.style.display='none';
}

async function syncLabels(){
 const btn=document.getElementById('btn-sync-labels');
 const out=document.getElementById('labels-result');
 btn.disabled=true;out.className='';out.textContent='Synchronisiere...';
 try{
  const r=await apiFetch('/api/v1/setup/labels',{method:'POST',headers:{'Content-Type':'application/json'}});
  const j=await r.json();
  const d=j.data||j;
  if(r.ok&&d.synced!==false){
   const c=(d.created||[]).length,s=(d.skipped||[]).length,e=(d.errors||[]).length;
   out.className=e?'err':'ok';out.textContent='Created='+c+', Skipped='+s+', Errors='+e;
   showToast('Labels synchronisiert: +'+c+' / skip '+s+(e?' / err '+e:''), e?'err':'ok');
  }else{
   const msg=d.error||d.errors||JSON.stringify(d);
   out.className='err';out.textContent='Fehler: '+msg;
   showToast('Fehler beim Sync: '+msg,'err');
  }
 }catch(err){out.className='err';out.textContent='Fehler: '+err;showToast('Netzwerk-Fehler: '+err,'err');}
 finally{btn.disabled=false;}
}

function doctorMessage(report){
 if(!report||!report.current)return report?.status==='stale'?'Projektprüfung veraltet. Bitte erneut prüfen.':'Projekt noch nicht geprüft.';
 const summary=report.summary||{};
 if(typeof summary.failed!=='number')return 'Einzelbefunde fehlen. Bitte erneut prüfen.';
 return 'Projektprüfung · '+summary.failed+' Fehler · '+summary.warnings+' Warnungen';
}
async function doctorRemedy(name){
 const response=await apiFetch('/api/v1/setup/status');
 if(!response.ok){showToast('Für diese Aktion als Admin anmelden.','warn');return;}
 const status=await response.json(),v=status.values||{};
 if(name==='Branch-Protection (Release)'&&status.can_manage_accounts){
  const dialog=document.getElementById('doctor-credential'),input=document.getElementById('doctor-token');
  if(dialog.open)return;
  document.getElementById('doctor-target').textContent=v.scm_url+' · '+v.scm_repo;
  const help=document.getElementById('doctor-token-help');
  help.textContent='';
  if(v.scm_provider==='gitea'&&URL.canParse(v.scm_url)){
   const base=new URL(v.scm_url);
   if(['https:','http:'].includes(base.protocol)){
    const a=document.createElement('a');a.href=base.href.replace(/\\/$/,'')+'/user/settings/applications';a.target='_blank';a.rel='noopener noreferrer';a.textContent='Gitea → Einstellungen → Anwendungen';
    help.append(a,' · Konto mit Adminrechten im Zielrepository, Tokenrecht Repository → Lesen.');
   }
  }
  dialog.returnValue='';input.value='';dialog.showModal();
  await new Promise(resolve=>dialog.addEventListener('close',resolve,{once:true}));
  const token=input.value;input.value='';
  if(dialog.returnValue!=='check'||!token)return;
  const send=()=>apiFetch('/api/v1/dashboard/doctor',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({branch_token:token,repository:v.scm_repo,server:v.scm_url})});
  const result=await send(),data=await result.json();
  if(!result.ok){showToast(data.error||'Prüfung fehlgeschlagen','err');return;}
  await loadSelfCheck();document.getElementById('diagnostic-action').textContent='Einmalige Prüfung mit dem Prüfzugang abgeschlossen. Bei „Projekt erneut prüfen“ wird wieder der Runtime-Bot verwendet.';return;
 }
 if(['CI-Runner für Pull Requests','Branch-Protection (Release)'].includes(name)&&v.scm_url&&v.scm_repo){
  const base=new URL(v.scm_url);
  if(['https:','http:'].includes(base.protocol)&&v.scm_provider==='gitea'){
   const path=v.scm_repo.split('/').map(encodeURIComponent).join('/');
   const dest=base.href.replace(/\\/$/,'')+'/'+path+(name.startsWith('CI-Runner')?'/settings/actions/runners':'/settings/branches');
   const a=document.createElement('a');a.href=dest;a.textContent='Einstellungen im Zielrepository öffnen';a.target='_blank';a.rel='noopener noreferrer';
   document.getElementById('diagnostic-action').replaceChildren(a);return;
  }
 }
 if(name==='LLM-Provider'){await openInstalledSettings();return;}
 const projectBinding=name==='PROJECT_ROOT'||name==='Project binding (local source)';
 const action=document.getElementById('diagnostic-action');
 if(projectBinding&&status.project?.registered){
  action.textContent=status.project.remediation||'Die registrierte Docker-Arbeitskopie auf dem Host prüfen. Der CLI-Doctor zeigt den Grund. Nach der Korrektur „Projekt erneut prüfen“ wählen.';
  action.scrollIntoView({block:'center'});return;
 }
 if(document.getElementById('setup-navigation').hidden){action.textContent='Zum Bearbeiten der Einrichtung melde dich als Admin an.';return;}
 await showTab('setup');
 document.getElementById('setup-repository').open=true;
 const field=document.getElementById(projectBinding?'setup-project-root':name==='SCM-Konfiguration'?'setup-scm-url':'setup-check-repository');
 if(!field.getClientRects().length||field.matches(':disabled,[readonly]')){
  const hint=document.getElementById('setup-status');hint.scrollIntoView({block:'center'});return;
 }
 field.scrollIntoView({block:'center'});field.focus({preventScroll:true});
}
function doctorFindings(summary,project){
 return (summary.findings||[]).map(c=>{
  const confirmed=c.name==='Branch-Protection (Release)'&&c.status==='warn'&&summary.operator_branch?.checked_at;
  const actionable=!confirmed&&['Branch-Protection (Release)','CI-Runner für Pull Requests','LLM-Provider','SCM-Konfiguration','SCM-Verbindung','Workflow-Labels','PROJECT_ROOT','Project binding (local source)'].includes(c.name);
  const title=c.name==='Branch-Protection (Release)'?'Branchschutz prüfen':c.name==='CI-Runner für Pull Requests'?'Runner im Zielrepository ansehen':c.name==='LLM-Provider'?'Modellzuweisungen öffnen':c.name==='Workflow-Labels'?'Workflow-Labels prüfen':c.name==='Project binding (local source)'?'Einrichtung und Betriebsstart prüfen':'Projekteinstellung öffnen';
  let detail=c.name==='Workspace-Speicher'&&project?.capacity_summary===c.detail?project.detail:c.detail;
  if(confirmed){
   detail='Branchschutz bestätigt · '+fmtTime(summary.operator_branch.checked_at)+' · separat geprüft. Der Runtime-Bot kann die Regel nicht selbst lesen. Der Nachweis gilt für dieses Ziel eine Stunde.';
  }
  return '<p class="finding '+(c.status==='fail'?'fail':'warn')+'"><strong>'+esc(c.status==='fail'?'Fehler':'Hinweis')+' · '+esc(c.name)+'</strong><br>'+(detail?esc(detail)+'<br>':'')+(confirmed?'':esc(c.fix))+(actionable?' <button data-remedy="'+esc(c.name)+'" onclick="doctorRemedy(this.dataset.remedy)">'+esc(title)+'</button>':'')+'</p>';
 }).join('');
}
async function loadDoctorStatus(){
 const out=document.getElementById('settings-doctor-status');
 try{
  const response=await apiFetch('/api/v1/dashboard/health');
  if(!response.ok)throw new Error();
  out.textContent=doctorMessage((await response.json()).qualification?.doctor);
 }catch{out.textContent='Projektprüfung ist für diese Sitzung nicht lesbar.';}
}
async function loadSelfCheck(){
 const out=document.getElementById('doctor-report');
 try{
  const response=await apiFetch('/api/v1/dashboard/health');
  if(!response.ok)throw new Error();
  const data=await response.json(), report=data.qualification?.doctor;
  const technical=data.technical_health?.status;
  const service=technical==='passed'?'Dienstprüfung bestanden':technical==='failed'?'Dienstprüfung fehlgeschlagen':'Aktuelle Dienstprüfung ausstehend';
  out.innerHTML='<p>'+esc(service)+'</p><strong>'+esc(doctorMessage(report))+'</strong>'+
   (report?.checked_at?'<small>Zuletzt geprüft · '+esc(fmtTime(report.checked_at))+'</small>':'')+
   (report?.current?doctorFindings(report.summary||{},data.operational_readiness?.project):'');
 }catch{out.textContent='Diagnose nicht lesbar. Sitzung und Berechtigung prüfen.';}
 await loadSystemDiagnostics();
}
async function runDiagnostic(button,kind){
 const out=document.getElementById('diagnostic-action');
 button.disabled=true;
 out.className='';out.textContent='Prüfung läuft …';
 try{
  const response=kind==='doctor'?await apiFetch('/api/v1/dashboard/doctor',{method:'POST'}):await apiFetch('/api/v1/dashboard/self_check');
  if(!response.ok)throw new Error(response.status===403?'Für diese Prüfung fehlt die Berechtigung.':'Prüfung konnte nicht abgeschlossen werden.');
  const data=await response.json();
  await loadSelfCheck();
  if(kind==='doctor'){
   const existing=document.getElementById('doctor-report');
   if(!existing.querySelector('strong')||existing.textContent.includes('noch nicht geprüft')||existing.textContent.includes('veraltet'))existing.innerHTML='<strong>'+esc(doctorMessage({current:true,summary:data}))+'</strong>'+doctorFindings(data);
   out.textContent='Projektprüfung abgeschlossen.';
  }else{
   const routes=data.provider_probe?.routes||[];
   out.className=!routes.length?'warn':routes.every(row=>row.passed)?'ok':'err';
   out.textContent=routes.length?routes.map(row=>row.task+' · '+row.provider+' · '+(row.passed?'OK':'Zugang prüfen')).join(' | '):'Für die Modellprüfung liegt kein Ergebnis vor.';
  }
 }catch(e){out.className='err';out.textContent=e.message;}
 finally{button.disabled=false;}
}

setInterval(()=>{
 if(!autoRefresh){document.getElementById('countdown').textContent='-';return;}
 cd--;document.getElementById('countdown').textContent=cd;
 if(cd<=0){cd=REFRESH_INTERVAL;if(currentTab!=='report'&&(currentTab!=='setup'||!setupStartFollowing))loadTabData(currentTab)}
},1000);
document.getElementById('auto-refresh-btn').textContent='auto-refresh: '+(autoRefresh?'on':'off');
applyTheme(document.documentElement.dataset.theme);
showTab(currentTab);
checkFirstRun();
</script>
</body>
</html>
"""


def render_dashboard_html(product_version: str | None = None, *, timezone: str = "UTC") -> str:
    """Render the public shell with the canonical product version visible.

    Build revision and dirty state stay on the authenticated status path.  The
    browser still refreshes all build fields after authentication, but a
    failed or not-yet-completed API load can no longer erase the product
    version from the initial operator-visible surface.
    """

    visible_version = str(product_version or "0+unknown")
    return DASHBOARD_HTML.replace(
        _PRODUCT_VERSION_MARKER,
        escape_html(visible_version, quote=True),
        1,
    ).replace(
        'data-timezone="UTC"',
        f'data-timezone="{escape_html(timezone, quote=True)}"',
        1,
    )


class SAMUELRequestHandler(BaseHTTPRequestHandler):
    rest_api: RestAPI
    webhook_adapter: WebhookIngressAdapter
    dashboard: DashboardHandler
    setup_handler: SetupHandler
    doctor_check: Callable[..., dict[str, Any]]
    webhook_diagnostic: Callable[[bool], dict[str, Any]]
    update_preview: Any = None
    auth_middleware: DashboardAuth | None = None
    auth_actor: AuthenticatedActor | None = None

    def log_message(self, format: str, *args: Any) -> None:
        log.debug(format, *args)

    def _send_json(
        self, status: int, data: Any, *, headers: list[tuple[str, str]] | None = None
    ) -> None:
        body = json.dumps(data, default=str).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        for name, value in headers or []:
            self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def _send_html(self, html: str) -> None:
        body = html.encode()
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Cache-Control", "no-store")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    host_handoff: DashboardHandoff

    def _read_body(self) -> dict:
        length = int(self.headers.get("Content-Length", 0))
        if length == 0:
            self._raw_request_body = b""
            return {}
        raw = self.rfile.read(length)
        self._raw_request_body = raw
        try:
            value = json.loads(raw)
            return value if isinstance(value, dict) else {}
        except json.JSONDecodeError:
            return {}

    # Paths that are reachable without API-key auth even when auth is enabled.
    # Webhook uses HMAC, not API key. Everything else (including the HTML
    # dashboard) requires the key when SAMUEL_API_KEY is set.
    # #402: Die HTML-Shell (/ und /dashboard) ist auth-frei, damit der Browser
    # die Seite ueberhaupt laden kann; alle DATEN kommen ueber /api/* und bleiben
    # geschuetzt. Das JS fragt bei einem 401 einmal nach dem API-Key. Webhook
    # ist signatur-validiert (eigener Pfad).
    _AUTH_EXEMPT_ROUTES: set[tuple[str, str]] = {
        ("POST", "/api/v1/webhook"),
        ("POST", "/api/v1/auth/login"),
        ("GET", "/api/v1/auth/mode"),
        ("HEAD", "/api/v1/auth/mode"),
        ("GET", "/"),
        ("HEAD", "/"),
        ("GET", "/dashboard"),
        ("HEAD", "/dashboard"),
    }

    def _authorize_current(self) -> bool:
        """Authenticate and authorize the concrete endpoint before dispatch."""

        auth = getattr(self.__class__, "auth_middleware", None)
        if auth is None:
            self.auth_actor = None
            return True
        route = (self.command.upper(), urlsplit(self.path).path)
        if route in self._AUTH_EXEMPT_ROUTES:
            self.auth_actor = None
            return True
        self.auth_actor = None
        try:
            decision = auth.authorize(self.command, self.path, dict(self.headers))
        except StateStoreError as exc:
            # An unavailable identity store must reject dispatch, including writes.
            # Never fall back to a stale actor, legacy key, or implicit retry.
            self._send_json(
                503,
                {
                    "error": "Identitätsprüfung derzeit nicht möglich; Anfrage nicht ausgeführt.",
                    "code": exc.code,
                },
            )
            return False
        self.auth_actor = decision.actor
        if decision.allowed:
            return True
        self._send_json(
            decision.status,
            {
                "error": "unauthorized" if decision.status == 401 else "forbidden",
                "code": decision.code,
            },
        )
        return False

    @staticmethod
    def _principal_payload(principal: Any) -> dict[str, Any]:
        return {
            "principal_id": principal.principal_id,
            "username": principal.username,
            "kind": principal.kind,
            "disabled": principal.disabled,
            "roles": list(principal.roles),
            "created_at": principal.created_at.isoformat(),
            "updated_at": principal.updated_at.isoformat(),
        }

    def _local_auth(self) -> LocalIdentityService | None:
        auth = getattr(self.__class__, "auth_middleware", None)
        return auth.local if auth is not None else None

    def _local_identity_active(self) -> bool:
        auth = getattr(self.__class__, "auth_middleware", None)
        # The identity store also exists before the explicit access-mode cutover.
        return auth is not None and auth.config.access_mode == "local_identity"

    def _session_cookie_headers(self, session_token: str, csrf_token: str) -> list[tuple[str, str]]:
        auth = getattr(self.__class__, "auth_middleware", None)
        if auth is None:
            return []
        secure = "; Secure" if auth.config.secure_cookies else ""
        return [
            (
                "Set-Cookie",
                f"{auth.cookie_name}={session_token}; Path=/; HttpOnly; SameSite=Strict{secure}",
            ),
            (
                "Set-Cookie",
                f"samuel_csrf={csrf_token}; Path=/; SameSite=Strict{secure}",
            ),
        ]

    def _clear_session_cookie_headers(self) -> list[tuple[str, str]]:
        auth = getattr(self.__class__, "auth_middleware", None)
        secure = "; Secure" if auth is not None and auth.config.secure_cookies else ""
        cookie_name = auth.cookie_name if auth is not None else "samuel_session"
        return [
            (
                "Set-Cookie",
                f"{cookie_name}=; Path=/; HttpOnly; SameSite=Strict; Max-Age=0{secure}",
            ),
            ("Set-Cookie", f"samuel_csrf=; Path=/; SameSite=Strict; Max-Age=0{secure}"),
        ]

    def _admin_host_control(self) -> bool:
        actor = self.auth_actor
        return bool(
            self._local_identity_active()
            and actor
            and actor.authentication == "session"
            and "administrator" in actor.roles
            and self.host_handoff.available()
        )

    def _interactive_session_required(self) -> bool:
        local = self._local_auth()
        actor = self.auth_actor
        if local is None or actor is None:
            self._send_json(409, {"error": "local identity mode required"})
            return False
        if actor.authentication != "session":
            self._send_json(
                403,
                {"error": "forbidden", "code": "session_required"},
            )
            return False
        return True

    def _send_identity_error(self, exc: IdentityError) -> None:
        status = 400
        if exc.code == "authentication_failed":
            status = 401
        elif exc.code == "authentication_rate_limited":
            status = 429
        elif exc.code in {
            "identity_username_conflict",
            "identity_last_administrator",
            "identity_not_active",
            "identity_recovery_not_pending",
        }:
            status = 409
        self._send_json(status, {"error": str(exc), "code": exc.code})

    def _actor_payload(self) -> dict[str, Any]:
        actor = self.auth_actor
        if actor is None:
            return {}
        return {
            "principal_id": actor.principal_id,
            "username": actor.username,
            "kind": actor.kind,
            "roles": list(actor.roles),
            "permissions": sorted(actor.permissions),
            "authentication": actor.authentication,
            "expires_at": actor.expires_at.isoformat() if actor.expires_at else None,
        }

    @staticmethod
    def _session_payload(session: Any) -> dict[str, Any]:
        return {
            "session_id": session.session_id,
            "principal_id": session.principal_id,
            "created_at": session.created_at.isoformat(),
            "authenticated_at": session.authenticated_at.isoformat(),
            "last_seen_at": session.last_seen_at.isoformat(),
            "expires_at": session.expires_at.isoformat() if session.expires_at else None,
            "revoked_at": session.revoked_at.isoformat() if session.revoked_at else None,
            "revoked_by": session.revoked_by,
        }

    def _setup_access_allowed(self) -> bool:
        """Allow setup via existing auth, or locally during the first run."""

        if getattr(self.__class__, "auth_middleware", None) is not None:
            return True
        try:
            return ipaddress.ip_address(self.client_address[0]).is_loopback
        except (ValueError, IndexError):
            return False

    def do_GET(self) -> None:
        if self.path == "/" or self.path == "/dashboard":
            self._send_html(
                render_dashboard_html(
                    __build_info__.product_version, timezone=self.dashboard.get_display_timezone()
                )
            )
            return

        if urlsplit(self.path).path == "/api/v1/auth/mode":
            auth = getattr(self.__class__, "auth_middleware", None)
            self._send_json(
                200,
                auth.status()
                if auth is not None
                else {
                    "access_mode": "disabled",
                    "secure_cookies": False,
                    "transport": "test_only",
                    "identity_status": "disabled",
                    "legacy_fallback": False,
                },
            )
            return

        if not self._authorize_current():
            return

        if self.path == "/api/v1/auth/check":
            self._send_json(
                200,
                {
                    "authenticated": True,
                    "auth_required": self.auth_middleware is not None,
                },
            )
            return

        if self.path == "/api/v1/auth/session":
            self._send_json(200, {"actor": self._actor_payload()})
            return

        if self.path == "/api/v1/admin/users":
            local = self._local_auth()
            if local is None:
                self._send_json(409, {"error": "local identity is unavailable"})
                return
            self._send_json(
                200, {"users": [self._principal_payload(row) for row in local.list_principals()]}
            )
            return

        if self.path.startswith("/api/v1/admin/sessions"):
            local = self._local_auth()
            if local is None:
                self._send_json(409, {"error": "local identity is unavailable"})
                return
            from urllib.parse import parse_qs

            query = parse_qs(urlsplit(self.path).query)
            principal_values = query.get("principal_id")
            principal_id = principal_values[0] if principal_values else None
            self._send_json(
                200,
                {
                    "sessions": [
                        self._session_payload(row) for row in local.list_sessions(principal_id)
                    ]
                },
            )
            return

        if self.path == "/api/v1/admin/tokens":
            local = self._local_auth()
            if local is None:
                self._send_json(409, {"error": "local identity is unavailable"})
                return
            principals = {
                principal.principal_id: principal for principal in local.list_principals()
            }
            self._send_json(
                200,
                {
                    "tokens": [
                        {
                            "token_id": token.token_id,
                            "principal_id": token.principal_id,
                            "username": (
                                principals[token.principal_id].username
                                if token.principal_id in principals
                                else "unknown"
                            ),
                            "permissions": list(token.permissions),
                            "created_at": token.created_at.isoformat(),
                            "expires_at": token.expires_at.isoformat(),
                            "revoked_at": (
                                token.revoked_at.isoformat() if token.revoked_at else None
                            ),
                        }
                        for token in local.list_automation_tokens()
                    ]
                },
            )
            return

        if self.path == "/api/v1/dashboard/diagnostics":
            self._send_json(
                200, {**self.dashboard.get_diagnostics(), "webhook": self.webhook_diagnostic(False)}
            )
            return
        if self.path == "/api/v1/dashboard/update":
            try:
                self._send_json(200, self.update_preview.status())
            except (OSError, ValueError, RuntimeError):
                self._send_json(409, {"error": "Updatezustand nicht zuverlässig lesbar."})
            return
        if self.path == "/api/v1/dashboard/webhook":
            self._send_json(200, self.webhook_diagnostic(False))
            return

        if self.path == "/api/v1/setup/status":
            if not self._setup_access_allowed():
                self._send_json(403, {"error": "setup is restricted to localhost"})
                return
            status = self.setup_handler.dashboard_status()
            status["dashboard_access"] = dashboard_access()
            status["dashboard_host_port"] = (
                os.environ.get("SAMUEL_DASHBOARD_HOST_PORT")
                or cast(ThreadingHTTPServer, self.server).server_port
            )
            status["can_configure"] = self.auth_actor is None or self.auth_actor.permits(
                WRITE_CONFIGURATION
            )
            status["can_manage_accounts"] = (
                self._local_identity_active()
                and self.auth_actor is not None
                and "administrator" in self.auth_actor.roles
            )
            status["managed_start_result"] = self.host_handoff.installation_result(
                status.get("managed_start_request", ""),
                previous=status.get("managed_start_retry") is True,
            )
            status["host_control"] = self._admin_host_control()
            if status["host_control"]:
                status["host_result"] = self.host_handoff.result()
            status["operator_required"] = False
            self._send_json(200, status)
            return

        if self.path == "/api/v1/dashboard/status":
            if self.auth_actor is not None and self.auth_actor.authentication != "legacy_api_key":
                self._send_json(200, self.dashboard.get_viewer_status())
            else:
                self._send_json(200, self.dashboard.get_status())
            return

        if self.path == "/api/v1/dashboard/metrics":
            self._send_json(200, self.dashboard.get_metrics())
            return

        if self.path == "/api/v1/dashboard/transfer_warnings":
            self._send_json(200, {"transfer_warnings": self.dashboard.get_transfer_warnings()})
            return

        if self.path == "/api/v1/dashboard/health":
            self._send_json(200, self.dashboard.get_health())
            return

        if urlsplit(self.path).path == "/api/v1/dashboard/system-report":
            from urllib.parse import parse_qs

            actor = self.auth_actor
            details = actor is not None and actor.permits(READ_DIAGNOSTICS)
            attempt = parse_qs(urlsplit(self.path).query).get("attempt", [None])[0]
            if actor is None or (attempt is not None and not details):
                self._send_json(403, {"error": "forbidden"})
                return
            data = self.dashboard.system_report(attempt, details=details)
            self._send_json(
                200, {**data, "details": details}, headers=[("Cache-Control", "no-store")]
            )
            return

        if self.path == "/api/v1/dashboard/logs":
            self._send_json(200, self.dashboard.get_logs())
            return

        if self.path == "/api/v1/dashboard/problems":
            self._send_json(200, self.dashboard.get_problems())
            return

        if self.path == "/api/v1/dashboard/security":
            self._send_json(200, self.dashboard.get_security())
            return

        if self.path == "/api/v1/dashboard/compliance/legend":
            # #252: OWASP Top-10 Agentic AI + EU AI Act Artikel-Erklärungen
            self._send_json(200, self.dashboard.get_compliance_legend())
            return

        if self.path == "/api/v1/dashboard/dlq":
            # #334: Dead-Letter-Queue (read-only; Replay via CLI)
            self._send_json(200, self.dashboard.get_dlq())
            return

        if self.path.startswith("/api/v1/issues/") and self.path.endswith("/recovery"):
            try:
                issue = int(self.path.split("/")[4])
            except (ValueError, IndexError):
                self._send_json(400, {"error": "invalid issue number"})
                return
            result = self.dashboard.get_recovery(issue)
            self._send_json(409 if "error" in result else 200, result)
            return

        if self.path == "/api/v1/dashboard/workflow":
            self._send_json(200, self.dashboard.get_workflow())
            return

        if self.path.startswith("/api/v1/dashboard/workflow/"):
            tail = self.path[len("/api/v1/dashboard/workflow/") :]
            try:
                issue_num = int(tail.split("/", 1)[0])
            except ValueError:
                self._send_json(400, {"error": "invalid issue number"})
                return
            detail = self.dashboard.get_workflow_detail(issue_num)
            if "error" in detail:
                self._send_json(404, detail)
                return
            self._send_json(200, detail)
            return

        if self.path == "/api/v1/dashboard/llm":
            self._send_json(200, self.dashboard.get_llm())
            return

        if self.path == "/api/v1/dashboard/quality":
            self._send_json(200, self.dashboard.get_quality())
            return

        if self.path == "/api/v1/dashboard/activity":
            self._send_json(200, self.dashboard.get_activity())
            return

        if self.path == "/api/v1/dashboard/llm/schedule":
            from samuel.slices.dashboard.data import get_llm_routing_schedule

            cfg = getattr(self.dashboard, "_config", None)
            cdir = "config"
            if cfg is not None:
                try:
                    cdir = str(cfg.get("agent.config_dir", "config"))
                except Exception as exc:  # noqa: BLE001
                    log.warning("Dashboard config_dir lookup failed: %s", exc)
            self._send_json(200, get_llm_routing_schedule(cfg, config_dir=cdir))
            return

        # #311: OpenRouter-Models + Cache-Info
        if self.path.startswith("/api/v1/dashboard/llm/models"):
            from urllib.parse import parse_qs, urlparse

            from samuel.adapters.llm.costs import (
                get_model_cost_advisory,
                get_model_reasoning_info,
                get_model_suitability,
                get_models_for_provider,
            )

            qs = parse_qs(urlparse(self.path).query)
            provider = (qs.get("provider") or [""])[0].lower()
            task = (qs.get("task") or [""])[0].strip()
            try:
                threshold = float((qs.get("threshold") or ["50"])[0])
                margin_ratio = float((qs.get("margin") or ["0.2"])[0])
            except (TypeError, ValueError):
                self._send_json(400, {"error": "threshold and margin must be numeric"})
                return
            if not 0 <= threshold <= 100:
                self._send_json(400, {"error": "threshold must be between 0 and 100"})
                return
            if not 0 <= margin_ratio <= 1:
                self._send_json(400, {"error": "margin must be between 0 and 1"})
                return
            advisory_raw = (qs.get("cost_advisory") or ["true"])[0].lower()
            if advisory_raw not in {"true", "false"}:
                self._send_json(400, {"error": "cost_advisory must be true or false"})
                return
            advisory_enabled = advisory_raw == "true"
            # #328: base_url-Query-Param — der Editor zeigt vielleicht eine andere
            # URL als die Config (z.B. LMStudio auf Remote-Host). Ohne Override
            # baut der Adapter mit der Default-URL und kann die Modelle nicht laden.
            base_url_q = (qs.get("base_url") or [""])[0].strip()
            if not provider:
                self._send_json(400, {"error": "provider query param required"})
                return
            # API-Provider: OpenRouter-Cache. Local: temporary adapter.list_models()
            if provider in ("ollama", "lmstudio", "manual"):
                try:
                    from unittest.mock import MagicMock

                    from samuel.adapters.llm.factory import _build_inner

                    cfg = getattr(self.dashboard, "_config", None)
                    if cfg is None:
                        self._send_json(200, {"provider": provider, "models": []})
                        return
                    secrets_stub = MagicMock()
                    secrets_stub.get.side_effect = lambda k: ""
                    adapter = _build_inner(
                        provider,
                        cfg,
                        secrets_stub,
                        base_url_override=base_url_q or None,
                    )
                    models = adapter.list_models() if hasattr(adapter, "list_models") else []
                except Exception as exc:
                    log.warning("list_models for %s failed: %s", provider, exc)
                    models = []
            else:
                models = get_models_for_provider(provider)
            if task:
                annotated_models = []
                for raw_model in models:
                    row = dict(raw_model)
                    model_id = str(row.get("model") or row.get("id") or "")
                    row["reasoning_info"] = get_model_reasoning_info(model_id)
                    row["suitability"] = get_model_suitability(
                        model_id,
                        task,
                        threshold=threshold,
                        overqualification_margin_ratio=margin_ratio,
                    )
                    row["cost_advisory"] = (
                        get_model_cost_advisory(
                            model_id,
                            task,
                            threshold=threshold,
                            overqualification_margin_ratio=margin_ratio,
                            enabled=advisory_enabled,
                        )
                        if provider == "openrouter"
                        else {
                            "enabled": advisory_enabled,
                            "status": "incomparable_provider",
                            "recommendation": None,
                        }
                    )
                    annotated_models.append(row)
                models = annotated_models
            from samuel.adapters.llm.costs import get_pricing_info

            self._send_json(
                200,
                {"provider": provider, "models": models, "cache": get_pricing_info()},
            )
            return

        if self.path == "/api/v1/dashboard/llm/pricing-info":
            from samuel.adapters.llm.costs import get_pricing_info

            self._send_json(200, get_pricing_info())
            return

        # #315/#338: Prompts-View (free) — list + read
        if self.path.startswith("/api/v1/dashboard/llm/prompts"):
            from urllib.parse import parse_qs, urlparse

            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            scope_values = qs.get("scope")
            scope_param = scope_values[0] if scope_values else None
            cdir = "config"
            cfg = getattr(self.dashboard, "_config", None)
            if cfg is not None:
                try:
                    cdir = str(cfg.get("agent.config_dir", "config"))
                except Exception as exc:  # noqa: BLE001
                    log.warning("Dashboard config_dir lookup failed: %s", exc)

            if parsed.path == "/api/v1/dashboard/llm/prompts":
                from samuel.adapters.llm.prompts import list_available_prompts

                self._send_json(
                    200,
                    {
                        "prompts": list_available_prompts(cdir, scope=scope_param),
                        "scope": scope_param or "generic",
                    },
                )
                return

            if parsed.path.startswith("/api/v1/dashboard/llm/prompts/"):
                from samuel.adapters.llm.prompts import (
                    load_prompt_at_scope,
                    load_system_prompt,
                    resolve_prompt_source,
                )

                name = unquote(parsed.path[len("/api/v1/dashboard/llm/prompts/") :])
                if not name or "/" in name or "\\" in name or ".." in name:
                    self._send_json(400, {"error": "invalid prompt name"})
                    return
                if qs.get("draft") == ["1"]:
                    from samuel.adapters.llm.prompts import prompt_file_key, resolve_prompt

                    session = self.dashboard._configuration_authority.session
                    state = session.state() if session is not None else {}
                    if state.get("phase") != "editing":
                        self._send_json(409, {"error": "Kein bearbeitbarer Entwurf"})
                        return
                    try:
                        prompt_file_key(name, scope_param)
                        parts = (scope_param or "generic").split(":", 1)
                        resolved = resolve_prompt(
                            name,
                            cdir,
                            overrides=state["draft"]["prompts"],
                            provider=parts[1] if parts[0] == "provider" else None,
                            model=parts[1] if parts[0] == "model" else None,
                            warn=False,
                        )
                    except ValueError as exc:
                        self._send_json(400, {"error": str(exc)})
                        return
                    self._send_json(
                        200,
                        {
                            "name": name,
                            "content": resolved["content"],
                            "source": {k: resolved[k] for k in ("source", "path", "mtime")},
                        },
                    )
                    return
                # When scope is given, load only that specific override (no
                # cascade fallback) so the modal shows what is actually
                # written there. Otherwise: legacy cascade load.
                if scope_param:
                    content = load_prompt_at_scope(name, cdir, scope=scope_param)
                    src_info = resolve_prompt_source(name, cdir, scope=scope_param)
                    self._send_json(
                        200,
                        {
                            "name": name,
                            "content": content,  # may be empty when no override at this scope
                            "scope": scope_param,
                            "source": src_info,
                        },
                    )
                    return
                content = load_system_prompt(name, cdir)
                if not content:
                    self._send_json(404, {"error": f"prompt not found: {name}"})
                    return
                src_info = resolve_prompt_source(name, cdir)
                self._send_json(
                    200,
                    {
                        "name": name,
                        "content": content,
                        "source": src_info,
                    },
                )
                return

        if self.path == "/api/v1/dashboard/settings":
            settings = self.dashboard.get_settings()
            settings["can_configure"] = self.auth_actor is None or self.auth_actor.permits(
                WRITE_CONFIGURATION
            )
            settings["host_control"] = self._admin_host_control()
            settings["managed_first_start"] = bool(os.environ.get("SAMUEL_MANAGED_PROJECT_HOST"))
            self._send_json(200, settings)
            return

        if self.path == "/api/v1/dashboard/self_check":
            self._send_json(200, self.dashboard.get_self_check())
            return

        # #319: Self-Mode-Health (Hang-Patterns, Erfolgsquote)
        if self.path == "/api/v1/dashboard/self-mode/health":
            self._send_json(200, self.dashboard.get_self_mode_health())
            return

        resp = self.rest_api.handle_request("GET", self.path, headers=dict(self.headers))
        self._send_json(resp.get("status", 200), resp.get("data", resp))

    def do_HEAD(self) -> None:  # noqa: N802
        if not self._authorize_current():
            return
        # Minimal HEAD: say 200 for known GET-paths, else 404
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.end_headers()

    _setup_actions = {
        "/api/v1/setup/configure": "configure",
        "/api/v1/setup/check-repository": "check-repository",
        "/api/v1/setup/check-model": "check-model",
        "/api/v1/setup/add-provider": "add-provider",
        "/api/v1/setup/propose-ci": "propose-ci",
    }

    def do_POST(self) -> None:
        if self.path in self._setup_actions or self.path in {
            "/api/v1/setup/host-claim",
            "/api/v1/setup/host-transition",
            "/api/v1/dashboard/update/prepare",
        }:
            content_type = self.headers.get("Content-Type", "").partition(";")[0].strip().lower()
            if content_type != "application/json":
                self._send_json(415, {"error": "application/json required"})
                return
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if length < 0:
                    self._send_json(400, {"error": "invalid content length"})
                    return
                if length > 65_536:
                    self._send_json(413, {"error": "request too large"})
                    return
            except ValueError:
                self._send_json(400, {"error": "invalid content length"})
                return

        body = self._read_body()

        if self.path == "/api/v1/auth/login":
            local = self._local_auth()
            auth = getattr(self.__class__, "auth_middleware", None)
            if auth is None or auth.config.access_mode != "local_identity" or local is None:
                self._send_json(409, {"error": "local identity login is not active"})
                return
            try:
                issued = local.login(
                    str(body.get("username", "")),
                    str(body.get("password", "")),
                    client_key=str(self.client_address[0]),
                )
            except IdentityError as exc:
                self._send_identity_error(exc)
                return
            self.auth_actor = issued.actor
            self._send_json(
                200,
                {"authenticated": True, "actor": self._actor_payload()},
                headers=self._session_cookie_headers(issued.session_token, issued.csrf_token),
            )
            return

        if self.path == "/api/v1/setup/host-claim":
            valid = all(isinstance(body.get(k), str) for k in ("operation", "request", "proof"))
            accepted = valid and self.host_handoff.claim(
                body["operation"], body["request"], body["proof"]
            )
            self._send_json(200 if accepted else 403, {"accepted": accepted})
            return

        if not self._authorize_current():
            return

        if self.path == "/api/v1/dashboard/watch":
            if not self.auth_actor or "administrator" not in self.auth_actor.roles:
                self._send_json(403, {"error": "Nur als Admin möglich."})
                return
            if not self._interactive_session_required():
                return
            service = self.dashboard._bus.dashboard_watch
            if service is None:
                self._send_json(
                    409, {"error": "Watch ist im gestarteten Betriebsdashboard verfügbar."}
                )
                return
            if not isinstance(body, dict) or type(body.get("enabled")) is not bool:
                self._send_json(400, {"error": "Startart ungültig."})
                return
            try:
                service.configure(body["enabled"])
            except OSError:
                self._send_json(
                    503,
                    {"error": "Startart konnte nicht gespeichert werden. Datenverzeichnis prüfen."},
                )
                return
            self._send_json(200, service.status())
            return

        if self.path == "/api/v1/setup/host-transition":
            if (
                not self._local_identity_active()
                or not self.auth_actor
                or "administrator" not in self.auth_actor.roles
            ):
                self._send_json(403, {"error": "Nur als Admin möglich."})
                return
            if not self._interactive_session_required():
                return
            operation = body.get("operation")
            authority = self.setup_handler._configuration_authority
            if operation not in ("setup", "start") or not self.host_handoff.available():
                self._send_json(409, {"error": "Hostübergabe nicht verfügbar."})
                return
            if authority.writable != (operation == "start") or not authority.session:
                self._send_json(409, {"error": "Dienstzustand geändert. Einrichtung neu öffnen."})
                return
            state = authority.session.state()
            reasons = (
                authority.session.host_blockers(state, "setup")
                if operation == "setup"
                else authority.session.blockers(state, include_external=False)
            )
            if reasons:
                self._send_json(
                    409, {"error": " · ".join(reasons) + ". Vor dem Speichern den Workflow prüfen."}
                )
                return
            try:
                identifier = self.host_handoff.request(operation)
            except (OSError, ValueError) as exc:
                self._send_json(409, {"error": f"Hostübergabe fehlgeschlagen: {exc}"})
                return
            self._send_json(202, {"request": identifier})
            return

        if self.path == "/api/v1/dashboard/doctor":
            try:
                if body:
                    if (
                        not self._local_identity_active()
                        or self.auth_actor is None
                        or not self.auth_actor.permits(WRITE_CONFIGURATION)
                    ):
                        self._send_json(
                            403, {"error": "Zum Prüfen mit separatem Zugang als Admin anmelden."}
                        )
                        return
                    if not self._interactive_session_required():
                        return
                    token = body.get("branch_token")
                    if (
                        not isinstance(token, str)
                        or not token
                        or len(token) > 4096
                        or any(char.isspace() for char in token)
                    ):
                        self._send_json(
                            400, {"error": "Ungültiger Zugang für die Branchschutzprüfung."}
                        )
                        return
                    result = self.doctor_check(token, body.get("server"), body.get("repository"))
                else:
                    result = self.doctor_check()
                self._send_json(200, result)
            except (OSError, ValueError):
                self._send_json(
                    503,
                    {
                        "error": "Projektprüfung nicht möglich. Konfiguration und Datenverzeichnis prüfen."
                    },
                )
            return

        if self.path == "/api/v1/dashboard/webhook/read":
            self._send_json(200, self.webhook_diagnostic(True))
            return

        if self.path.startswith("/api/v1/issues/") and self.path.endswith("/recovery"):
            if self._local_identity_active() and not self._interactive_session_required():
                return
            try:
                issue = int(self.path.split("/")[4])
            except (ValueError, IndexError):
                self._send_json(400, {"error": "invalid issue number"})
                return
            actor = self.auth_actor
            result = self.dashboard.recovery_action(
                issue, body, actor.principal_id if actor else "internal-test"
            )
            self._send_json(200 if result.get("updated") else 409, result)
            return

        if self.path == "/api/v1/settings/routing":
            actor = self.auth_actor
            if actor is None or "operator" not in actor.roles or actor.authentication != "session":
                self._send_json(403, {"error": "Operator-Anmeldung erforderlich."})
                return
            if not self._interactive_session_required():
                return
            result = (
                self.dashboard.save_configuration(body, actor.principal_id, routing_only=True)
                if body.get("action") == "save"
                else self.dashboard.routing_action(body, actor.principal_id)
            )
            self._send_json(200 if result.get("updated") else 409, result)
            return

        if self.path in {"/api/v1/settings/configuration", "/api/v1/settings/configuration/probe"}:
            if self._local_identity_active() and not self._interactive_session_required():
                return
            actor = self.auth_actor
            actor_id = actor.principal_id if actor is not None else "internal-test"
            result = (
                self.dashboard.configuration_probe(body, actor_id)
                if self.path.endswith("/probe")
                else self.dashboard.save_configuration(body, actor_id, routing_only=False)
                if body.get("action") == "save"
                else self.dashboard.configuration_action(body, actor_id)
            )
            self._send_json(200 if result.get("updated") else 409, result)
            return

        local = self._local_auth()
        actor = self.auth_actor
        try:
            if self.path == "/api/v1/auth/logout":
                if local is not None and actor is not None:
                    local.logout(actor)
                self._send_json(
                    200,
                    {"authenticated": False},
                    headers=self._clear_session_cookie_headers(),
                )
                return

            if self.path == "/api/v1/admin/users":
                if local is None or actor is None:
                    self._send_json(409, {"error": "local identity is unavailable"})
                    return
                if not self._interactive_session_required():
                    return
                roles = body.get("roles", [])
                principal = local.create_user(
                    actor,
                    str(body.get("username", "")),
                    str(body.get("password", "")),
                    tuple(str(role) for role in roles) if isinstance(roles, list) else (),
                )
                self._send_json(201, self._principal_payload(principal))
                return

            if self.path.startswith("/api/v1/admin/users/"):
                if local is None or actor is None:
                    self._send_json(409, {"error": "local identity is unavailable"})
                    return
                if not self._interactive_session_required():
                    return
                principal_id = urlsplit(self.path).path.rsplit("/", 1)[-1]
                roles_value = body.get("roles")
                roles = (
                    tuple(str(role) for role in roles_value)
                    if isinstance(roles_value, list)
                    else None
                )
                principal = local.update_user(
                    actor,
                    principal_id,
                    roles=roles,
                    disabled=body.get("disabled")
                    if isinstance(body.get("disabled"), bool)
                    else None,
                    password=(str(body["password"]) if "password" in body else None),
                )
                self._send_json(200, self._principal_payload(principal))
                return

            if self.path == "/api/v1/admin/sessions/revoke-all":
                if local is None or actor is None:
                    self._send_json(409, {"error": "local identity is unavailable"})
                    return
                if not self._interactive_session_required():
                    return
                if body.get("confirmation") != "REVOKE ALL SESSIONS":
                    self._send_json(
                        400, {"error": "explicit global revocation confirmation required"}
                    )
                    return
                count = local.revoke_all_sessions(actor)
                self._send_json(
                    200,
                    {"revoked": count},
                    headers=self._clear_session_cookie_headers(),
                )
                return

            if self.path == "/api/v1/admin/tokens":
                if local is None or actor is None:
                    self._send_json(409, {"error": "local identity is unavailable"})
                    return
                if not self._interactive_session_required():
                    return
                permissions = body.get("permissions", [])
                issued_token = local.create_automation_token(
                    actor,
                    str(body.get("name", "")),
                    tuple(str(value) for value in permissions)
                    if isinstance(permissions, list)
                    else (),
                    lifetime_seconds=int(body.get("lifetime_seconds", 0)),
                )
                self._send_json(
                    201,
                    {
                        "token": issued_token.token,
                        "token_id": issued_token.token_id,
                        "principal_id": issued_token.principal_id,
                        "username": issued_token.username,
                        "permissions": list(issued_token.permissions),
                        "expires_at": issued_token.expires_at.isoformat(),
                    },
                )
                return
        except (IdentityError, ValueError) as exc:
            if isinstance(exc, IdentityError):
                self._send_identity_error(exc)
            else:
                self._send_json(400, {"error": "invalid request value"})
            return

        if self.path == "/api/v1/dashboard/update/prepare":
            if (
                set(body) != {"version"}
                or not isinstance(body["version"], str)
                or len(body["version"]) > 80
            ):
                self._send_json(400, {"error": "Nur eine kanonische Zielversion ist zulässig."})
                return
            try:
                result = self.update_preview.prepare(body["version"])
            except (OSError, ValueError, RuntimeError) as exc:
                self._send_json(409, {"error": str(exc), "installation_performed": False})
                return
            self._send_json(200, result)
            return

        if self.path in self._setup_actions:
            if not self._setup_access_allowed():
                self._send_json(403, {"error": "setup is restricted to localhost"})
                return
            if (
                isinstance(body, dict)
                and (
                    body.get("sync_project_labels") is True
                    or (self.path == "/api/v1/setup/propose-ci" and body.get("ci_preview"))
                )
                and (self.auth_actor is None or not self.auth_actor.permits(RUN_OPERATIONS))
            ):
                self._send_json(
                    403, {"error": "Keine Berechtigung für diese Änderung im Repository."}
                )
                return
            result = self.setup_handler.configure_dashboard(
                body,
                action=self._setup_actions[self.path],
                live_probe=self._local_identity_active()
                and bool(self.auth_actor and "administrator" in self.auth_actor.roles)
                and self.host_handoff.available(),
            )
            if (
                self.path == "/api/v1/setup/configure"
                and result.get("configured")
                and os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") != "1"
                and not os.environ.get("SAMUEL_MANAGED_PROJECT_HOST")
            ):
                result["native_dashboard_restart"] = True
            status = 200 if result.get("configured") else 400
            if result.get("code") == "configuration_frozen":
                status = 409
            self._send_json(status, result)
            return

        if self.path in {
            "/api/v1/dashboard/llm/models/refresh",
            "/api/v1/dashboard/llm/benchmarks/refresh",
        }:
            from samuel.adapters.llm.costs import refresh_pricing

            result = refresh_pricing(
                scope="benchmarks" if self.path.endswith("/benchmarks/refresh") else "models",
                api_key=(
                    os.environ.get("OPENROUTER_API_KEY")
                    if self.path.endswith("/benchmarks/refresh")
                    else None
                ),
                config=getattr(self.dashboard, "_config", None),
            )
            self._send_json(200 if not result.get("error") else 502, result)
            return

        if self.path == "/api/v1/webhook":
            gitea_event = self.headers.get("X-Gitea-Event", "")
            provider = "gitea" if gitea_event else "github"
            event_type = gitea_event or self.headers.get("X-GitHub-Event", "")
            event_subtype = self.headers.get("X-Gitea-Event-Type", "") or self.headers.get(
                "X-GitHub-Event-Type", ""
            )
            signature = (
                self.headers.get("X-Gitea-Signature", "")
                if provider == "gitea"
                else self.headers.get("X-Hub-Signature-256", "")
            )
            delivery_id = self.headers.get("X-Gitea-Delivery", "") or self.headers.get(
                "X-GitHub-Delivery", ""
            )
            resp = self.webhook_adapter.handle_webhook(
                event_type,
                body,
                signature,
                raw_body=getattr(self, "_raw_request_body", None),
                provider=provider,
                event_subtype=event_subtype,
                delivery_id=delivery_id,
            )
            self._send_json(resp.get("status", 200), resp)
            return

        # #315/#338: Prompt writes remain protected by dashboard API auth.
        if self.path.startswith("/api/v1/dashboard/llm/prompts/"):
            from samuel.adapters.llm.prompts import write_prompt

            blocked = self.dashboard.configuration_mutation_blocked()
            if blocked is not None:
                self._send_json(409, blocked)
                return

            name = unquote(self.path[len("/api/v1/dashboard/llm/prompts/") :])
            content = (body or {}).get("content", "")
            scope = (body or {}).get("scope")
            cdir = "config"
            cfg = getattr(self.dashboard, "_config", None)
            if cfg is not None:
                try:
                    cdir = str(cfg.get("agent.config_dir", "config"))
                except Exception as exc:  # noqa: BLE001
                    log.warning("Dashboard config_dir lookup failed: %s", exc)
            result = self._write_prompt_configuration(
                lambda: write_prompt(name, content, cdir, scope=scope)
            )
            if result.get("saved"):
                self.dashboard.mark_configuration_persisted()
            self._send_json(
                409
                if result.get("code") == "configuration_frozen"
                else 200
                if result.get("saved")
                else 400,
                result,
            )
            return

        resp = self.rest_api.handle_request(
            "POST", self.path, body=body, headers=dict(self.headers)
        )
        self._send_json(resp.get("status", 200), resp.get("data", resp))

    def _write_prompt_configuration(self, operation: Any) -> dict:
        """Legacy setup writes must share the same workflow/configuration fence."""
        from samuel.core.configuration_session import ConfigurationConflict

        authority = self.dashboard._configuration_authority
        session = authority.session
        if session is None:
            return authority.blocked_result() or dict(operation())
        try:
            with session.configuration_write(setup=True):
                blocked = authority.blocked_result()
                if blocked is not None:
                    return blocked
                reasons = session.blockers(session.state())
                if reasons:
                    raise ConfigurationConflict("; ".join(reasons))
                return dict(operation())
        except ConfigurationConflict as exc:
            return {"code": "configuration_frozen", "error": str(exc)}

    def do_DELETE(self) -> None:  # noqa: N802
        if not self._authorize_current():
            return

        local = self._local_auth()
        actor = self.auth_actor
        if self.path.startswith("/api/v1/admin/sessions/"):
            if local is None or actor is None or not self._interactive_session_required():
                return
            session_id = urlsplit(self.path).path.rsplit("/", 1)[-1]
            self._send_json(200, {"revoked": local.revoke_session(actor, session_id)})
            return
        if self.path.startswith("/api/v1/admin/tokens/"):
            if local is None or actor is None or not self._interactive_session_required():
                return
            token_id = urlsplit(self.path).path.rsplit("/", 1)[-1]
            self._send_json(200, {"revoked": local.revoke_automation_token(actor, token_id)})
            return

        # #338 Schicht C: Reset-to-Default — entfernt einen Operator-Override.
        if self.path.startswith("/api/v1/dashboard/llm/prompts/"):
            from urllib.parse import parse_qs, urlparse

            from samuel.adapters.llm.prompts import delete_prompt

            blocked = self.dashboard.configuration_mutation_blocked()
            if blocked is not None:
                self._send_json(409, blocked)
                return

            parsed = urlparse(self.path)
            qs = parse_qs(parsed.query)
            scope_values = qs.get("scope")
            scope_param = scope_values[0] if scope_values else None
            name = unquote(parsed.path[len("/api/v1/dashboard/llm/prompts/") :])
            if not name or "/" in name or "\\" in name or ".." in name:
                self._send_json(400, {"error": "invalid prompt name"})
                return
            cdir = "config"
            cfg = getattr(self.dashboard, "_config", None)
            if cfg is not None:
                try:
                    cdir = str(cfg.get("agent.config_dir", "config"))
                except Exception as exc:  # noqa: BLE001
                    log.warning("Dashboard config_dir lookup failed: %s", exc)
            result = self._write_prompt_configuration(
                lambda: delete_prompt(name, cdir, scope=scope_param)
            )
            if result.get("deleted"):
                self.dashboard.mark_configuration_persisted()
            # #364: idempotent — delete_prompt liefert ``deleted=False`` mit
            # ``reason="no override at this scope"`` als No-op-Erfolg, nicht
            # als Fehler. HTTP 400 nur bei echten Fehlern (``error``-Field).
            status = (
                409
                if result.get("code") == "configuration_frozen"
                else 400
                if result.get("error")
                else 200
            )
            self._send_json(status, result)
            return

        self._send_json(404, {"error": "not found"})


def create_server(
    bus: Bus,
    host: str = "0.0.0.0",
    port: int = 7777,
    scm: Any = None,
    config: Any = None,
    setup_scm_tester: Any = None,
    setup_llm_tester: Any = None,
    configuration_mode: str | None = None,
    authentication: DashboardAuth | Literal[False] | None = None,
) -> ThreadingHTTPServer:
    config_dir = Path(str(config.get("agent.config_dir", "config"))) if config else Path("config")
    if authentication is False:
        _auth = None
        log.warning("Dashboard authentication disabled by an internal test injection")
    elif isinstance(authentication, DashboardAuth):
        _auth = authentication
    else:
        auth_config = AuthRuntimeConfig.load(config_dir)
        api_key = os.environ.get("SAMUEL_API_KEY", "")
        state_store = getattr(bus, "state_store", None)
        identity_store = getattr(state_store, "identity", None)
        local_auth = None
        if identity_store is not None:
            assert state_store is not None
            runtime_state_store = state_store

            def _instance_uuid() -> str:
                return str(runtime_state_store.status().authority_instance)

            def _identity_audit(event: str, actor: str, metadata: dict[str, Any]) -> None:
                from uuid import uuid4

                from samuel.core.events import AuditEvent

                bus.publish(
                    AuditEvent(
                        source="dashboard",
                        payload={
                            "evt": event,
                            "event_id": str(uuid4()),
                            "cat": "identity",
                            "lvl": "info",
                            "msg": event.replace("_", " "),
                            "trigger": actor,
                            "source": "dashboard",
                            "meta": {"actor": actor, **metadata},
                        },
                    )
                )

            local_auth = LocalIdentityService(
                identity_store,
                instance_uuid=_instance_uuid,
                login_attempts=auth_config.login_attempts,
                login_window_seconds=auth_config.login_window_seconds,
                audit=_identity_audit,
            )
        legacy = APIKeyAuth([api_key]) if api_key else None
        _auth = DashboardAuth(auth_config, legacy=legacy, local=local_auth)
        log.info("Dashboard access mode: %s", auth_config.access_mode)
    webhook_secret = os.environ.get("SLICE_HMAC_KEY", "")
    public_url = os.getenv("SAMUEL_DASHBOARD_PUBLIC_URL")
    if public_url and (
        _auth is None
        or _auth.config.access_mode != "local_identity"
        or _auth.config.secure_cookies != public_url.startswith("https://")
        or _auth.status()["identity_status"] != "active"
        or not webhook_secret.strip()
    ):
        raise ValueError(
            "Dashboard-Netzwerkzugriff erfordert aktive lokale Konten, passende Cookie-Einstellungen und einen Webhook-Schlüssel."
        )
    # #230: Bot-User aus der SCM-Config -> actor_type-Klassifikation (bot vs
    # human) fuer den Activity-Stream. Fehlt die Config, bleibt es leer.
    _bot_user = ""
    _webhook_scm_config = None
    try:
        from samuel.core.config import load_scm_config

        _webhook_scm_config = load_scm_config()
        _bot_user = _webhook_scm_config.bot_user
    except ValueError:
        # An absent SCM configuration is a supported standalone mode and was
        # already reported by bootstrap.  It is not a runtime problem here.
        log.debug("SCM bot user unavailable because SCM is not configured")
    except Exception as exc:  # noqa: BLE001
        log.warning("SCM bot user could not be loaded: %s", exc)
    _webhooks = WebhookIngressAdapter(bus, secret=webhook_secret, bot_user=_bot_user)
    _webhook_read: dict[str, Any] | None = None

    def _webhook_diagnostic(read: bool) -> dict[str, Any]:
        nonlocal _webhook_read
        cfg = _webhook_scm_config
        if read:
            _webhook_read = read_webhook_configuration(
                cfg.provider if cfg else "",
                cfg.url if cfg else "",
                cfg.token if cfg else "",
                cfg.repo if cfg else "",
            )
        return build_webhook_report(
            cfg.provider if cfg else "unknown",
            bool(webhook_secret),
            hook_read=_webhook_read,
            observations=_webhooks.observations.snapshot(),
        )

    # Build transfer warning function from privacy config
    transfer_warning_fn = None
    try:
        from pathlib import Path as _Path

        from samuel.slices.privacy.handler import (
            TransferWarning,
            load_configured_provider_names,
        )

        _config_dir = (
            _Path(str(config.get("agent.config_dir", "config"))) if config else _Path("config")
        )
        _privacy_path = _config_dir / "privacy.json"
        if _privacy_path.exists():
            _privacy_data = json.loads(_privacy_path.read_text(encoding="utf-8"))
        else:
            _privacy_data = {}
        _tw = TransferWarning(
            _privacy_data,
            providers=load_configured_provider_names(_config_dir),
        )
        transfer_warning_fn = _tw.check_all_providers
    except Exception as e:
        log.warning("Failed to load transfer warning config: %s", e)

    def _connection_tester(provider: str, cfg: dict, secret: str | None = None) -> dict:
        from samuel.adapters.llm.factory import _build_inner
        from samuel.core.config import FileConfig
        from samuel.slices.setup.env_io import LLM_PROVIDER_ENV_KEYS

        local = provider in {"ollama", "lmstudio"}
        if cfg.get("base_url") and not local:
            return {
                "valid": False,
                "detail": "Für diesen Cloudanbieter die feste API-Adresse verwenden.",
                "balance": None,
            }
        # Setup passes only the candidate credential for this provider. Active
        # probes use the same adapter with the effective process environment.
        env_key = LLM_PROVIDER_ENV_KEYS.get(provider, "")
        keys = {env_key: secret if secret is not None else os.environ.get(env_key, "")}
        try:
            from samuel.core.ports import ISecretsProvider

            class ProbeSecret(ISecretsProvider):
                def get(self, key: str) -> str:
                    return keys.get(key, "")

            adapter = _build_inner(
                provider,
                config or FileConfig(config_dir),
                ProbeSecret(),
                model_override=cfg.get("model") or None,
                base_url_override=cfg.get("base_url") or None,
                timeout_override=int(cfg["timeout"]) if cfg.get("timeout") else None,
            )
            validator = getattr(adapter, "validate", None)
            result = validator() if callable(validator) else {}
            if not isinstance(result, dict) or not result.get("valid"):
                return {
                    "valid": False,
                    "detail": "Zugang nicht bestätigt. Schlüssel, Anbieter und Erreichbarkeit prüfen.",
                    "balance": None,
                }
            if cfg.get("verify_model") and provider != "manual":
                try:
                    adapter.complete([{"role": "user", "content": "OK"}], max_tokens=8)
                except Exception as exc:
                    log.info("Modellprobe fehlgeschlagen (%s)", type(exc).__name__)
                    return {
                        "valid": False,
                        "detail": "Zugang bestätigt. Das gewählte Modell konnte keine Testanfrage ausführen. Modell-ID, Berechtigung und Guthaben prüfen.",
                        "balance": result.get("balance"),
                    }
            return {
                "valid": True,
                "detail": "Modellanfrage erfolgreich."
                if cfg.get("verify_model")
                else "Der Anbieter hat den Zugang bestätigt.",
                "balance": result.get("balance"),
            }
        except Exception as exc:
            log.warning("Modellzugangsprüfung fehlgeschlagen (%s)", type(exc).__name__)
            return {
                "valid": False,
                "detail": "Anbieter nicht erreichbar oder Zugang ungültig.",
                "balance": None,
            }

    def _setup_scm_adapter(
        provider: str,
        url: str,
        token: str,
        repo: str,
    ) -> GiteaAdapter | GitHubAdapter:
        from samuel.adapters.auth.static_token import StaticTokenAuth
        from samuel.adapters.gitea.adapter import GiteaAdapter
        from samuel.adapters.github.adapter import GitHubAdapter

        if provider not in {"gitea", "github"}:
            raise ValueError("Unsupported setup SCM provider")
        auth = StaticTokenAuth(token)
        return (
            GiteaAdapter(url, repo, auth)
            if provider == "gitea"
            else GitHubAdapter(repo, auth, base_url=url)
        )

    def _configured_label_scm() -> IVersionControl | None:
        # Label sync is an explicit setup action. Use the saved connection,
        # without activating a different adapter in the running workflow bus.
        from samuel.slices.setup.env_io import parse_env

        path = config_dir.parent / ".env"
        if not path.exists() and not path.is_symlink():
            return cast(IVersionControl | None, scm)
        saved = parse_env(SetupHandler._read_regular_bytes(path).decode("utf-8"))
        required = ("SCM_URL", "SCM_TOKEN", "SCM_REPO")
        if not any(key in saved for key in required):
            return cast(IVersionControl | None, scm)
        if not all(saved.get(key) for key in required):
            raise ValueError("Saved SCM connection is incomplete")
        return _setup_scm_adapter(
            saved.get("SCM_PROVIDER") or "gitea",
            saved["SCM_URL"],
            saved["SCM_TOKEN"],
            saved["SCM_REPO"],
        )

    def _default_setup_scm_tester(
        provider: str,
        url: str,
        token: str,
        repo: str,
        context: str,
    ) -> dict[str, Any]:
        try:
            adapter = _setup_scm_adapter(provider, url, token, repo)
            labels = adapter.list_labels()
            from samuel.doctor import _scm_probe

            repository = _scm_probe(provider, url, token, repo)
            protection = repository.get("branch_protection") or {}
            from samuel.adapters.actions_readiness import inspect_actions

            actions = inspect_actions(provider, url, token, repo, context)

            diagnostic = PermissionDiagnostic(
                PermissionActor.RUNTIME,
                PermissionOperation.LABEL_READ,
                PermissionOutcome.SUCCEEDED,
                method="GET",
                endpoint="/repos/{owner}/{repo}/labels",
            )
            return {
                "valid": True,
                "detail": diagnostic.summary(),
                "permission_diagnostic": diagnostic.to_dict(),
                "repository": adapter.repository_identity,
                **_setup.label_inventory(labels),
                **actions,
                "default_branch": repository.get("default_branch"),
                "branch_rule": "present"
                if protection.get("configured")
                else "unconfirmed"
                if protection.get("configured") is False
                else "unreadable",
            }
        except Exception as exc:  # noqa: BLE001
            status = getattr(exc, "status", None)
            status = status if type(status) is int and 100 <= status <= 599 else None
            diagnostic = PermissionDiagnostic(
                PermissionActor.RUNTIME,
                PermissionOperation.LABEL_READ,
                PermissionOutcome.DENIED if status in {401, 403} else PermissionOutcome.UNKNOWN,
                status,
                "GET",
                "/repos/{owner}/{repo}/labels",
            )
            log.warning("Dashboard setup SCM probe failed: %s", type(exc).__name__)
            return {
                "valid": False,
                "detail": diagnostic.summary()
                + " "
                + " ".join(diagnostic.describe()["next_steps"]),
                "permission_diagnostic": diagnostic.to_dict(),
            }

    # #348: prompt_source_resolver — Wiring-Schicht darf den Adapter
    # direkt importieren; die Slice (data.py) darf das nicht. Damit kann
    # der Editor pro Task ausweisen, welche Cascade-Stufe gerade greift
    # (package / operator-generic / operator-provider:X / operator-model:Y).
    from samuel.adapters.llm.prompts import resolve_prompt_source

    def _prompt_source_resolver(
        name: str,
        cdir: str,
        provider: str | None,
        model: str | None,
        by_provider: dict | None = None,
    ) -> dict:
        return resolve_prompt_source(
            name,
            cdir,
            provider=provider,
            model=model,
            by_provider=by_provider,
        )

    def _model_quality_resolver(
        model: str, task: str, threshold: float, margin_ratio: float
    ) -> dict:
        from samuel.adapters.llm.costs import (
            get_model_reasoning_info,
            get_model_suitability,
        )

        return {
            "reasoning": get_model_reasoning_info(model),
            "suitability": get_model_suitability(
                model,
                task,
                threshold=threshold,
                overqualification_margin_ratio=margin_ratio,
            ),
        }

    def _model_cache_status_resolver() -> dict:
        from samuel.adapters.llm.costs import get_pricing_info

        return get_pricing_info()

    from samuel.core.configuration_mode import ConfigurationAuthority

    _configuration_authority = ConfigurationAuthority.resolve(config_dir, configuration_mode)
    _configuration_authority.session = bus.configuration_session

    # Bootstrap owns the durable registry. Isolated server tests may omit it.
    _quality_registry = getattr(bus, "quality_registry", None)
    from samuel.project_binding import configured_project_status

    def _project_status() -> dict[str, Any]:
        return configured_project_status(config_dir)

    from samuel.adapters.state.sqlite import SCHEMA_VERSION, resolve_data_dir
    from samuel.local_release import OCIUpdatePreview

    def _update_snapshot(external: bool) -> dict[str, Any]:
        import hashlib

        from samuel.build_info import product_version_from_tag

        session = bus.configuration_session
        store = bus.state_store
        supported = os.environ.get("SAMUEL_PROJECT_BINDING_REQUIRED") == "1"
        blockers: list[str] = []
        binding: dict[str, Any] = {
            "version": __build_info__.product_version,
            "revision": __build_info__.revision,
            "state_schema": None,
            "instance": None,
        }
        if not supported:
            blockers.append("Dieser Updateweg gilt ausschließlich für OCI-Installationen.")
        if (
            product_version_from_tag(f"v{__build_info__.product_version}") is None
            or __build_info__.dirty
        ):
            supported = False
            blockers.append("Die laufende Version ist kein unverändertes Produktrelease.")
        if store is None or session is None:
            supported = False
            blockers.append("Dauerhafter State oder Wartungszulassung nicht verfügbar.")
        else:
            state_status = store.status()
            supported = supported and state_status.healthy
            binding.update(
                state_schema=state_status.schema_version,
                instance=state_status.authority_instance,
            )
            state = session.state()
            binding["configuration_revision"] = state["revision"]
            blockers += session.blockers(state, include_external=False)
            if state["phase"] != "idle" or state.get("maintenance"):
                blockers.append("Konfiguration oder Hostwartung ist noch nicht abgeschlossen.")
        from samuel.core.project_binding import read_project_binding

        project_binding = read_project_binding(config_dir)
        if project_binding is None:
            blockers.append("Projektbindung ist noch nicht registriert; Hostprüfung erforderlich.")
        binding["project_sha256"] = (
            hashlib.sha256(json.dumps(project_binding, sort_keys=True).encode()).hexdigest()
            if project_binding
            else None
        )
        return {
            "binding": binding,
            "supported": supported,
            "blockers": blockers,
            "external_blockers": session.external_blockers() if external and session else [],
            "external_checks": "observed" if external and session else "not_verified",
        }

    _update_preview = OCIUpdatePreview(
        config_dir / "release-source.json",
        resolve_data_dir(
            config.get("agent.data_dir", "data") if config else "data", config_dir=config_dir
        )
        / "release-cache",
        _update_snapshot,
        SCHEMA_VERSION,
    )

    _dash = DashboardHandler(
        bus,
        scm=scm,
        config=config,
        transfer_warning_fn=transfer_warning_fn,
        connection_tester=_connection_tester,
        prompt_source_resolver=_prompt_source_resolver,
        model_quality_resolver=_model_quality_resolver,
        model_cache_status_resolver=_model_cache_status_resolver,
        llm_activity_resolver=getattr(bus, "llm_activity_resolver", None),
        quality_registry=_quality_registry,
        observation_store=getattr(bus, "observation_store", None),
        run_projection_store=getattr(bus, "run_projection_store", None),
        product_version=__build_info__.product_version,
        build_revision=__build_info__.revision,
        build_dirty=__build_info__.dirty,
        build_revision_source=__build_info__.revision_source,
        configuration_authority=_configuration_authority,
        project_status=_project_status,
    )
    if bus.configuration_session is not None and bus.llm_runtime is not None:
        from samuel.llm_configuration import LLMConfigurationArea

        bus.configuration_session.areas["llm"] = LLMConfigurationArea(
            config_dir, bus.llm_runtime, _dash
        )

    from samuel.adapters.git_transport.managed_checkout import prepare_checkout
    from samuel.slices.ac_verification.handler import probe_local_execution

    _setup = SetupHandler(
        bus,
        local_execution_probe=probe_local_execution,
        config=config,
        project_root=config_dir.parent,
        scm=scm,
        label_scm=_configured_label_scm,
        managed_checkout=prepare_checkout,
        scm_tester=setup_scm_tester or _default_setup_scm_tester,
        ci_proposal=lambda provider, url, token, repo, runner, preview: _setup_scm_adapter(
            provider, url, token, repo
        ).propose_python_ci(runner, preview),
        llm_tester=setup_llm_tester or _connection_tester,
        configuration_authority=_configuration_authority,
        project_status=_project_status,
    )
    # The HTTP handler already authenticates and authorizes each concrete route.
    # RestAPI keeps its own optional auth hook for direct adapter consumers.
    _rest = RestAPI(bus, setup_handler=_setup, dashboard_handler=_dash)

    def _doctor_check(
        token: str | None = None, server: str | None = None, repository: str | None = None
    ) -> dict[str, Any]:
        from samuel.doctor import doctor_environment, inspect_installation

        root = config_dir.resolve()
        get = doctor_environment(root, setup=_configuration_authority.writable)
        if token and (server != get("SCM_URL") or repository != get("SCM_REPO")):
            raise ValueError("Repository seit Anzeige geändert")
        _, summary = inspect_installation(root, get, token)
        return summary

    _handoff = DashboardHandoff()

    class Handler(SAMUELRequestHandler):
        host_handoff = _handoff
        doctor_check = staticmethod(_doctor_check)
        rest_api = _rest
        webhook_adapter = _webhooks
        dashboard = _dash
        setup_handler = _setup
        webhook_diagnostic = staticmethod(_webhook_diagnostic)
        update_preview = _update_preview
        auth_middleware = _auth

    server = ThreadingHTTPServer((host, port), Handler)
    bound_host, bound_port = server.server_address[:2]
    log.info("HTTP-Server auf %s:%d", bound_host, bound_port)
    return server
