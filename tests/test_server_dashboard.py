"""Integration tests for the Phase 14.6 dashboard server wiring.

Covers:
- HTML + /api/* routes require API key when SAMUEL_API_KEY is set
- No auth in dev-mode (SAMUEL_API_KEY not set)
- /api/v1/dashboard/self_check returns checks list
- /api/v1/setup/labels reachable via RestAPI (delegates to SetupHandler)
"""

from __future__ import annotations

import hashlib
import hmac
import json
import threading
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from contextlib import contextmanager
from html.parser import HTMLParser
from http.server import HTTPServer
from pathlib import Path

import pytest

from samuel import __build_info__, __version__
from samuel.core.bus import Bus
from samuel.core.commands import HealthCheckCommand
from samuel.core.events import Event
from samuel.server import DASHBOARD_HTML, create_server, render_dashboard_html

# Includes starting Node on a busy CI runner. These checks exercise behavior.
NODE_TEST_TIMEOUT_SECONDS = 30


def test_project_analysis_distinguishes_scope_block_from_successful_precheck():
    import shutil
    import subprocess

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the project analysis display")
    section = DASHBOARD_HTML.split("const analysis=document.getElementById('wd-analysis');", 1)[
        1
    ].split("const stages=d.stages", 1)[0]
    script = (
        """
const assert=require('node:assert/strict'),esc=String;
function render(plan){
  const analysis={},d={pre_check:{overall_pass:true},stages:{plan}};
"""
        + section
        + """
  return analysis.innerHTML;
}
assert.match(render({}), /Vorprüfung bestanden/);
const blocked=render({event:"PlanBlocked",reason:"scope_guard: Plan referenziert Out-of-Scope-Dateien"});
assert.match(blocked, /Änderungsumfang nicht belegt/);
assert.doesNotMatch(blocked, /Vorprüfung bestanden/);
"""
    )
    subprocess.run([node, "-e", script], check=True, timeout=NODE_TEST_TIMEOUT_SECONDS)


@pytest.mark.parametrize(
    "scenario",
    [
        "loading",
        "reverse-success",
        "reverse-error",
        "http-error",
        "malformed",
        "close-reopen",
        "view-race",
    ],
)
def test_prompt_modal_read_is_bound_and_cannot_overwrite_operator_edits(scenario):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the asynchronous prompt editor regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    names = {
        b"_refreshPromptModalContent",
        b"closePromptModal",
        b"viewSystemPrompt",
        b"savePromptModal",
    }
    functions = [
        (statement.text or b"").decode()
        for script in collector.scripts
        for statement in parser.parse(script.encode()).root_node.named_children
        if statement.type == "function_declaration"
        and (name := statement.child_by_field_name("name")) is not None
        and name.text in names
    ]
    assert len(functions) == len(names)
    harness = r"""
const assert=require('node:assert/strict');
const scenario=JSON.parse(require('fs').readFileSync(0,'utf8'));
const elements=new Map();
for(const id of ['prompt-modal','pm-content','pm-source','pm-save','pm-reset','pm-reference','pm-scope','pm-error','pm-saveas','pm-saveas-row','pm-title','ed-sp-planning']){
 elements.set(id,{value:'',textContent:'',innerHTML:'',disabled:false,readOnly:false,style:{display:'flex'},dataset:{}});
}
const document={getElementById:id=>elements.get(id)};
const ta=elements.get('pm-content'),save=elements.get('pm-save'),scope=elements.get('pm-scope');
ta.dataset={promptName:'planner.md',task:'planning'};ta.value='original';scope.value='generic';elements.get('ed-sp-planning').value='planner.md';
const window={__configurationSession:{phase:'editing'}};
const pending=[],writes=[];
const apiFetch=(url,options)=>new Promise((resolve,reject)=>pending.push({url,options,resolve,reject}));
const configurationAction=async(...args)=>{writes.push(args);return false;};
const showToast=()=>{},esc=value=>String(value),_llmPromptsModal=()=>elements.get('prompt-modal');
const reply=(content,status=200)=>({ok:status===200,json:async()=>({content,source:{source:'operator-generic',path:'planner.md'}})});
(async()=>{
 if(scenario==='loading'){
  const load=_refreshPromptModalContent();assert.equal(ta.readOnly,true);assert.equal(save.disabled,true);
  await savePromptModal();assert.equal(writes.length,0);
  pending.shift().resolve(reply('loaded'));await load;assert.equal(ta.readOnly,false);assert.equal(save.disabled,false);assert.equal(ta.value,'loaded');
 }else if(['http-error','malformed'].includes(scenario)){
  const load=_refreshPromptModalContent();pending.shift().resolve(scenario==='http-error'?reply('',503):reply({unexpected:true}));await load;
  assert.equal(ta.readOnly,true);assert.equal(save.disabled,true);assert.equal(ta.value,'original');assert.match(elements.get('pm-source').textContent,/Fehler/);
 }else{
  const old=scenario==='view-race'?viewSystemPrompt('planning'):_refreshPromptModalContent();const first=pending.shift();
  if(scenario==='close-reopen')closePromptModal();
  scope.value='model:chosen';const current=_refreshPromptModalContent();pending.shift().resolve(reply('current scope'));await current;
  assert.equal(ta.readOnly,false);ta.value='new unsaved operator edit';const label=elements.get('pm-source').innerHTML;
  if(scenario==='reverse-error')first.reject(new Error('old network error'));else first.resolve(reply('stale scope'));
  await old;assert.equal(ta.value,'new unsaved operator edit');assert.equal(ta.readOnly,false);assert.equal(save.disabled,false);assert.equal(elements.get('pm-source').innerHTML,label);
  assert.equal(elements.get('pm-source').textContent.includes('old network error'),false);
 }
 process.stdout.write('PASS');
})().catch(error=>{console.error(error);process.exitCode=1;});
"""
    completed = subprocess.run(
        [node, "-e", "\n".join(functions) + harness],
        input=json.dumps(scenario),
        text=True,
        capture_output=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
        check=False,
    )
    assert completed.returncode == 0, completed.stderr
    assert completed.stdout == "PASS"


@pytest.mark.parametrize("action", ["write", "delete", "reference"])
@pytest.mark.parametrize("outcome", ["success", "rejected", "closed"])
def test_prompt_mutation_preserves_inputs_and_current_modal(action, outcome):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the asynchronous prompt editor regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    required = {
        b"_refreshPromptModalContent",
        b"savePromptModal",
        b"resetPromptToDefault",
        b"restoreReferencePrompt",
        b"closePromptModal",
    }
    functions = {}
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if statement.type == "function_declaration" and name:
                if name.text in required | {b"_stagePromptModal"}:
                    functions[name.text] = (statement.text or b"").decode()
    assert required <= functions.keys()
    harness = r"""
const assert=require('node:assert/strict');
const scenario=JSON.parse(require('fs').readFileSync(0,'utf8'));
const elements=new Map();
for(const id of ['prompt-modal','pm-content','pm-source','pm-save','pm-reset','pm-reference','pm-scope','pm-error','pm-saveas','pm-saveas-row','pm-title'])elements.set(id,{value:'',textContent:'',innerHTML:'',disabled:false,readOnly:false,style:{display:'flex'},dataset:{}});
const document={getElementById:id=>elements.get(id)},ta=elements.get('pm-content'),scope=elements.get('pm-scope');
ta.dataset={promptName:'planner.md',task:'planning'};ta.value='operator draft';scope.value='generic';
const window={__configurationSession:{phase:'editing',draft:{'llm/defaults.json':{tasks:{planning:{system_prompt:'planner.md'}}}}}};
let finish;const writes=[],pending=[];
const configurationAction=(...args)=>{writes.push(args);return new Promise(resolve=>{finish=resolve;});};
const apiFetch=url=>new Promise(resolve=>pending.push({url,resolve}));
const showToast=()=>{},esc=String;
const reply=content=>({ok:true,json:async()=>({content,source:{source:'operator-generic'}})});
(async()=>{
 const mutation=scenario.action==='write'?savePromptModal():scenario.action==='delete'?resetPromptToDefault():restoreReferencePrompt();
 assert.equal(ta.readOnly,true,'pending mutation must not accept edits that its reload would discard');
 for(const id of ['pm-save','pm-reset','pm-reference','pm-saveas','pm-scope'])assert.equal(elements.get(id).disabled,true,id);
 await savePromptModal();assert.equal(writes.length,1,'second mutation blocked while first is pending');
 if(scenario.outcome==='closed'){
  closePromptModal();ta.dataset.promptName='other.md';scope.disabled=false;
  const load=_refreshPromptModalContent();pending.shift().resolve(reply('current modal'));await load;
  ta.value='unsaved current modal';finish(true);await mutation;
  assert.equal(ta.dataset.promptName,'other.md');assert.equal(ta.value,'unsaved current modal');assert.equal(pending.length,0);assert.equal(ta.readOnly,false);
 }else{
  finish(scenario.outcome==='success');await Promise.resolve();await Promise.resolve();
  if(scenario.outcome==='success'){assert.equal(pending.length,1);pending.shift().resolve(reply('confirmed draft'));}
  await mutation;assert.equal(ta.value,scenario.outcome==='success'?'confirmed draft':'operator draft');assert.equal(ta.readOnly,false);
  for(const id of ['pm-save','pm-reset','pm-reference','pm-saveas','pm-scope'])assert.equal(elements.get(id).disabled,false,id);
 }
 process.stdout.write('PASS');
})().catch(error=>{console.error(error);process.exitCode=1;});
"""
    result = subprocess.run(
        [node, "-e", "\n".join(functions.values()) + harness],
        input=json.dumps({"action": action, "outcome": outcome}),
        text=True,
        capture_output=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "PASS"


@pytest.mark.parametrize(
    "case",
    [
        "initial-read",
        "initial-write",
        "expired-read",
        "expired-write",
        "changed-before",
        "changed-during",
        "forbidden",
        "legacy",
    ],
)
def test_dashboard_login_never_replays_local_writes_or_changes_actor(case):
    import shutil
    import subprocess

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the authentication UI regression")
    script = DASHBOARD_HTML.split("async function apiFetch(", 1)[1].split(
        "async function logoutIdentity", 1
    )[0]
    harness = """
const assert=require('node:assert/strict');
const c=process.argv[1],write=c.includes('write')||c==='legacy'||c.startsWith('changed');
const authMode=c==='legacy'?'legacy_api_key':'local_identity';
let marker=c==='changed-before'?'other':'session';
let currentActor=c.startsWith('initial')||c==='legacy'?null:{principal_id:'old'};
let prompted=0,ended=0,sent=0;
const actorCookie='session',cookieValue=()=>marker,ensureAuthMode=async()=>authMode;
const apiHeaders=()=>({}),sessionStorage={removeItem(){}},updateActor=a=>currentActor=a;
const endDashboardSession=()=>ended++,requestApiKey=async()=>{prompted++;return true;};
const fetch=async()=>{sent++;if(c==='changed-during')marker='other';
 return {status:c==='forbidden'?403:sent===1?401:200};};
(async()=>{
 try{await apiFetch('/operation',{method:write?'POST':'GET'});}catch(e){if(!c.startsWith('changed'))throw e;}
 if(c.startsWith('expired'))assert.deepEqual([ended,prompted,sent],[1,0,1]);
 if(c==='initial-read'||c==='legacy')assert.deepEqual([ended,prompted,sent],[0,1,2]);
 if(c==='initial-write')assert.deepEqual([ended,prompted,sent],[0,1,1]);
 if(c==='forbidden')assert.deepEqual([ended,prompted,sent],[0,0,1]);
 if(c.startsWith('changed'))assert.deepEqual([ended,prompted,sent],[1,0,c==='changed-before'?0:1]);
})().catch(err=>{console.error(err);process.exitCode=1;});
"""
    subprocess.run(
        [node, "-e", "async function apiFetch(" + script + harness, case],
        timeout=NODE_TEST_TIMEOUT_SECONDS,
        check=True,
    )


@pytest.mark.parametrize("status", ["accepted", "not_materialized", "unknown", "not_recorded"])
def test_plan_approval_ui_renders_state_and_escapes_diagnostics(status):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    function = next(
        (statement.text or b"").decode()
        for script in collector.scripts
        for statement in parser.parse(script.encode()).root_node.named_children
        if statement.type == "function_declaration"
        and (name := statement.child_by_field_name("name")) is not None
        and name.text == b"renderPlanApproval"
    )
    value = {
        "status": status,
        "message": "<img src=x onerror=alert(1)>",
        "next_action": "<script>private()</script>",
        "last_delivery": {"observed_at": "2026-10-19T10:01:00Z", "message": "<b>ignored</b>"},
    }
    harness = (
        "const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');"
        "const fmtTime=String;"
        + function
        + "process.stdout.write(renderPlanApproval(JSON.parse(require('fs').readFileSync(0,'utf8'))));"
    )
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps(value),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    assert "Menschliche Planfreigabe" in result.stdout
    assert "Nächster Schritt" in result.stdout
    assert "Ein status:approved-Label allein" in result.stdout
    assert "&lt;img" in result.stdout
    assert "<img" not in result.stdout
    assert "<script>" not in result.stdout
    if status == "accepted":
        assert "Angenommen" in result.stdout
    else:
        assert "Angenommen" not in result.stdout


def _suggestion_script():
    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    names = {
        b"buildScheduleSection",
        b"routingOperator",
        b"openLLMTaskEditor",
        b"modelSuggestionFields",
        b"loadModelsForProvider",
        b"loadScheduleModels",
        b"addSetupProvider",
        b"updateSetupProvider",
        b"setupValue",
        b"checkSetupSection",
        b"updateModelAssessment",
        b"refreshVisibleModelSuggestions",
        b"refreshOpenRouterCache",
        b"renderModelCacheStatus",
    }
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if statement.type == "function_declaration" and name and name.text in names:
                functions.append((statement.text or b"").decode())
    assert len(functions) == len(names)
    return "\n".join(functions)


def _run_suggestion_ui(scenario, body):
    import shutil
    import subprocess

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    harness = r"""
const currentActor=null;
const scenario=JSON.parse(require('fs').readFileSync(0,'utf8'));
const elements=new Map();
const document={getElementById(id){return elements.get(id)||null;}};
const esc=value=>String(value).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const fmt=String,fmtTime=String,showToast=()=>{};
let setupLoaded=true;
const window={__llmCfg:[{task:'planning',model:'custom-unknown-model',model_override:'custom-unknown-model',schedule:{active:true,provider:'openrouter',model:'saved-schedule-model'}}]};
const LLM_PROVIDERS=['openrouter','ollama'],LLM_PROMPTS=[''];
const _ensurePromptListLoaded=async()=>{},loadPromptsForTask=()=>{},onLLMProviderChange=()=>{};
const _promptSourceBadge=()=>'',_buildPromptByProviderSection=()=>'';
function make(id,value=''){
 const el={value,innerHTML:'',textContent:'',style:{display:'block'},dataset:{},
 get options(){return Array.from(this.innerHTML.matchAll(/<option value="([^"]*)" data-assessment="([^"]*)">/g),m=>({value:m[1],dataset:{assessment:m[2]}}));}};
 elements.set(id,el);return el;
}
for(const surface of ['task','schedule']){
 const ids=modelSuggestionFields('planning',surface);
 for(const key of ['provider','model','list','note','url'])if(!elements.has(ids[key]))make(ids[key]);
 document.getElementById(ids.provider).value='openrouter';
 document.getElementById(ids.model).value='custom-unknown-model';
}
make('llm-edit-planning');make('l-model-cache');
const pending=[],requests=[];
function apiFetch(url,options){requests.push({url,options});return new Promise((resolve,reject)=>pending.push({resolve,reject,url}));}
function response(models=[],ok=true,cache={status:'fresh'}){return {ok,status:ok?200:503,json:async()=>({models,cache})};}
function view(surface){
 const ids=modelSuggestionFields('planning',surface);
 return {value:document.getElementById(ids.model).value,html:document.getElementById(ids.list).innerHTML,note:document.getElementById(ids.note).textContent};
}
"""
    result = subprocess.run(
        [node, "-e", _suggestion_script() + harness + body],
        input=json.dumps(scenario),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    return json.loads(result.stdout)


@pytest.mark.parametrize("surface", ["task", "schedule"])
@pytest.mark.parametrize("status", ["fresh", "stale", "missing", "unreadable", "upgrade_required"])
def test_model_editors_render_nonempty_response_with_own_cache_metadata(surface, status):
    observed = _run_suggestion_ui(
        {"surface": surface, "status": status},
        r"""
(async()=>{
 const job=loadModelsForProvider('planning',undefined,scenario.surface);
 pending[0].resolve(response([{id:'vendor/current-model',suitability:{available:false}}],true,{status:scenario.status}));
 await job;process.stdout.write(JSON.stringify({view:view(scenario.surface),requests}));
})().catch(error=>{process.stderr.write(String(error));process.exitCode=1;});
""",
    )
    assert observed["view"]["value"] == "custom-unknown-model"
    assert 'value="vendor/current-model"' in observed["view"]["html"]
    assert status in observed["view"]["note"]
    assert "Provider-/Kontoverfügbarkeit unbekannt" in observed["view"]["note"]
    assert "provider=openrouter" in observed["requests"][0]["url"]
    assert "options" not in observed["requests"][0]


@pytest.mark.parametrize("surface", ["task", "schedule"])
@pytest.mark.parametrize(
    "case",
    [
        "empty",
        "network",
        "http",
        "removed",
        "race_success",
        "race_error",
        "closed",
        "typing",
        "endpoint",
    ],
)
def test_model_discovery_preserves_free_input_and_ignores_stale_response(surface, case):
    observed = _run_suggestion_ui(
        {"surface": surface, "case": case},
        r"""
(async()=>{
 const surface=scenario.surface,ids=modelSuggestionFields('planning',surface);
 const first=loadModelsForProvider('planning',undefined,surface);
 let prior=null;
 if(scenario.case.startsWith('race')){
  document.getElementById(ids.provider).value='deepseek';
  const second=loadModelsForProvider('planning',undefined,surface);
  pending[1].resolve(response([{id:'second-model'}]));await second;prior=view(surface);
 }else if(scenario.case==='closed'){
  elements.delete(ids.model);make(ids.model,'new-editor-model');prior=view(surface);
 }else if(scenario.case==='typing'){
  document.getElementById(ids.model).value='typed-during-request';
 }else if(scenario.case==='endpoint'){
  document.getElementById(ids.url).value='http://different-endpoint.test';prior=view(surface);
 }
 if(['network','race_error'].includes(scenario.case))pending[0].reject(new Error('network unavailable'));
 else pending[0].resolve(response(scenario.case==='empty'?[]:[{id:'first-model'}],scenario.case!=='http'));
 await first;process.stdout.write(JSON.stringify({prior,after:view(surface),requests}));
})().catch(error=>{process.stderr.write(String(error));process.exitCode=1;});
""",
    )
    after = observed["after"]
    if case.startswith("race") or case in {"closed", "endpoint"}:
        assert after == observed["prior"]
    else:
        assert after["value"] == (
            "typed-during-request" if case == "typing" else "custom-unknown-model"
        )
        assert "UNKNOWN" in after["note"]
        if case in {"network", "http"}:
            assert "nicht erreichbar" in after["note"]
            assert "first-model" not in after["html"]
        elif case == "removed":
            assert 'value="first-model"' in after["html"]
    assert all("options" not in request for request in observed["requests"])


def test_setup_provider_rows_keep_keys_separate_without_model_requests():
    actual = _run_suggestion_ui(
        {},
        r"""
let setupWritable=true;
const loadSetupWizard=async()=>{};
const save=make('setup-save');
make('setup-status');
const selectors=[],groups=[];
function group(provider){
 const select={value:provider,options:Array(6)},key={value:'sample-'+provider},out={};
 const row={select,key,out,querySelector(q){return q==='select'?select:q==='input[type=password]'?key:out}};
 selectors.push(select);groups.push(row);return row;
}
const primary=group('deepseek');
elements.set('setup-llm-provider',primary.select);
make('setup-llm-base-url','http://local.invalid');
make('setup-local-url');make('setup-cloud-key');make('setup-provider-save');
make('setup-add-provider');
make('setup-extra-template').content={cloneNode:()=>group('')};
const extras=make('setup-extra-rows');extras.append=()=>{};
Object.defineProperty(extras,'childElementCount',{get(){return groups.length-1}});
extras.querySelector=()=>selectors[1];
document.querySelectorAll=q=>q==='.setup-provider select'?selectors:groups;
const submitSetup=async(action,data)=>{
 if(!groups.every(group=>group.disabled)||!save.disabled)throw Error('not locked');
 requests.push([action,data]);return {ok:true,json:async()=>({configured:true})};
};
async function submit(row){await checkSetupSection({closest:()=>row},'add-provider')}
(async()=>{
 for(let n=0;n<3;n++)addSetupProvider();
 const initial=groups.length;
 addSetupProvider();
 const other=groups[4];
 await submit(primary);
 other.select.value='deepseek';await submit(other);
 other.select.value='openai';other.key.value='sample-openai';await submit(other);
 primary.select.value='ollama';updateSetupProvider();
 const local=document.getElementById('setup-cloud-key').hidden&&!document.getElementById('setup-local-url').hidden;
 primary.select.value='manual';updateSetupProvider();
 process.stdout.write(JSON.stringify({initial,count:groups.length,requests,keys:groups.map(g=>g.key.value),
  local,manual:document.getElementById('setup-provider-save').hidden,
  unlocked:groups.every(g=>!g.disabled)&&!save.disabled}));
})().catch(error=>{process.stderr.write(String(error));process.exitCode=1;});
""",
    )
    assert (actual["initial"], actual["count"]) == (4, 5)
    assert actual["requests"] == [
        ["add-provider", {"llm_provider": "deepseek", "llm_api_key": "sample-deepseek"}],
        ["add-provider", {"llm_provider": "openai", "llm_api_key": "sample-openai"}],
    ]
    assert actual["keys"] == ["", "sample-", "sample-", "sample-", ""]
    assert actual["unlocked"] and actual["local"] and actual["manual"]


@pytest.mark.parametrize("failed", [False, True])
def test_catalog_refresh_updates_all_open_forms_without_model_replacement(failed):
    observed = _run_suggestion_ui(
        {"failed": failed},
        r"""
(async()=>{
 const cache={status:'fresh',benchmark_count:0,benchmark_error:'HTTPError:403'};
 async function loadLLMStub(){renderModelCacheStatus(document.getElementById('l-model-cache'),cache);}
 globalThis.loadLLM=loadLLMStub;
 const stale=loadModelsForProvider('planning');
 const refresh=refreshOpenRouterCache();
 if(scenario.failed)pending[1].reject(new Error('unreachable'));
 else pending[1].resolve({ok:true,json:async()=>({count:1,benchmark_count:0,benchmark_error:'HTTPError:403'})});
 for(let i=0;i<8;i++)await Promise.resolve();
 for(const request of pending.slice(2))request.resolve(response([{id:'new-generation-model'}],true,cache));
 try{await refresh;}catch(error){}
 pending[0].resolve(response([{id:'old-generation-model'}]));await stale;
 process.stdout.write(JSON.stringify({views:['task','schedule'].map(view),panel:document.getElementById('l-model-cache').innerHTML,requests}));
})().catch(error=>{process.stderr.write(String(error));process.exitCode=1;});
""",
    )
    assert len(observed["requests"]) == 4
    assert observed["requests"][1]["options"] == {"method": "POST"}
    for view in observed["views"]:
        assert view["value"] == "custom-unknown-model"
        assert "new-generation-model" in view["html"]
        assert "old-generation-model" not in view["html"]
        if failed:
            assert "Letzte Katalogaktualisierung fehlgeschlagen" in view["note"]
    if not failed:
        assert "Modellkatalog · aktuell" in observed["panel"]
        assert "Benchmarks · noch nicht abgerufen" in observed["panel"]
        assert "Kostenloser OpenRouter-API-Key erforderlich" in observed["panel"]


def test_model_suggestions_escape_untrusted_ids_and_benchmark_errors():
    observed = _run_suggestion_ui(
        {},
        r"""
(async()=>{
 const job=loadModelsForProvider('planning');pending[0].resolve(response([{id:'<script>bad</script>'}]));await job;
 renderModelCacheStatus(document.getElementById('l-model-cache'),{status:'fresh',benchmark_error:'<img src=x onerror=bad>'});
 process.stdout.write(JSON.stringify({view:view('task'),panel:document.getElementById('l-model-cache').innerHTML}));
})().catch(error=>{process.stderr.write(String(error));process.exitCode=1;});
""",
    )
    assert "<script>" not in observed["view"]["html"]
    assert "<img src=x" not in observed["panel"]
    assert "&lt;script>" in observed["view"]["html"]


def test_llm_activity_http_reads_bound_runtime_without_workflow_effects():
    bus = Bus()
    events: list[Event] = []
    bus.subscribe("*", events.append)
    bus.llm_activity_resolver = lambda: {
        "status": "idle",
        "calls": [],
        "last_call": {
            "task": "review",
            "provider": "deepseek",
            "model": "actual-model",
            "outcome": "response_received",
            "started_at": "2026-10-04T07:49:00+00:00",
            "finished_at": "2026-10-04T07:49:40.754394+00:00",
        },
    }
    srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
    with (
        _serve(srv),
        urllib.request.urlopen(_url(srv, "/api/v1/dashboard/llm"), timeout=2) as response,
    ):
        result = json.loads(response.read())
    data = result.get("data", result)
    assert data["activity"]["status"] == "idle"
    assert data["activity"]["last_call"]["model"] == "actual-model"
    assert data["activity"]["last_call"]["finished_at"] == "2026-10-04T07:49:40.754394+00:00"
    assert events == []
    assert "Konfigurierter Default-Provider" in DASHBOARD_HTML
    assert "kein Parser-, Task-, Gate- oder Qualification-PASS" in DASHBOARD_HTML


def test_webhook_verifies_native_gitea_signature_against_raw_request_bytes(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    secret = "native-gitea-test-secret"
    monkeypatch.setenv("SLICE_HMAC_KEY", secret)
    bus = Bus()
    srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
    raw_body = b'{\n  "private": "raw-spacing-matters"\n}'
    signature = hmac.new(secret.encode(), raw_body, hashlib.sha256).hexdigest()
    request = urllib.request.Request(
        _url(srv, "/api/v1/webhook"),
        data=raw_body,
        method="POST",
        headers={
            "Content-Type": "application/json",
            "X-Gitea-Event": "unknown",
            "X-Gitea-Event-Type": "unknown",
            "X-Gitea-Delivery": "server-raw-body-test",
            "X-Gitea-Signature": signature,
        },
    )

    with _serve(srv):
        response = urllib.request.urlopen(request, timeout=2)
        result = json.loads(response.read())

    assert response.status == 200
    assert result["action"] == "ignored"


def test_long_webhook_keeps_dashboard_and_mutating_health_reachable() -> None:
    entered = threading.Event()
    release = threading.Event()
    webhook_calls = []
    health_calls = []
    workflow_events: list[Event] = []

    class BlockingWebhook:
        def handle_webhook(self, *_args, **_kwargs):
            webhook_calls.append(1)
            entered.set()
            assert release.wait(4)
            return {"status": 202, "action": "handled"}

    bus = Bus()

    def health(command: HealthCheckCommand) -> dict[str, bool]:
        health_calls.append(command)
        return {"healthy": True}

    bus.register_command("HealthCheck", health)
    bus.subscribe("*", workflow_events.append)
    srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
    srv.RequestHandlerClass.webhook_adapter = BlockingWebhook()
    request = urllib.request.Request(
        _url(srv, "/api/v1/webhook"),
        data=b"{}",
        method="POST",
        headers={"Content-Type": "application/json"},
    )

    with _serve(srv), ThreadPoolExecutor(max_workers=2) as pool:
        webhook = pool.submit(lambda: urllib.request.urlopen(request, timeout=5).read())
        try:
            assert entered.wait(2)
            for path in (
                "/api/v1/dashboard/workflow",
                "/api/v1/dashboard/status",
                "/api/v1/health",
            ):
                with urllib.request.urlopen(_url(srv, path), timeout=2) as response:
                    assert response.status == 200
                    assert isinstance(json.loads(response.read()), dict)
            assert not webhook.done()
        finally:
            release.set()
        assert json.loads(webhook.result(timeout=3))["action"] == "handled"

    assert len(webhook_calls) == 1
    assert len(health_calls) == 1  # The existing Health API dispatches a command.
    assert workflow_events == []  # Dashboard reads do not dispatch workflow events.


class _InlineScriptCollector(HTMLParser):
    """Collect inline JavaScript exactly as browsers receive it."""

    def __init__(self) -> None:
        super().__init__()
        self._inline_script = False
        self.scripts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "script":
            return
        self._inline_script = not any(name.lower() == "src" for name, _ in attrs)
        if self._inline_script:
            self.scripts.append("")

    def handle_endtag(self, tag: str) -> None:
        if tag.lower() == "script":
            self._inline_script = False

    def handle_data(self, data: str) -> None:
        if self._inline_script:
            self.scripts[-1] += data


class _DashboardSurfaceCollector(HTMLParser):
    """Collect the stable operator-facing dashboard tab contract."""

    def __init__(self) -> None:
        super().__init__()
        self.navigation_tabs: set[str] = set()
        self.content_tabs: set[str] = set()

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = set((attributes.get("class") or "").split())
        element_id = attributes.get("id") or ""
        onclick = attributes.get("onclick") or ""

        if tag.lower() == "button" and "tab" in classes:
            prefix = "showTab('"
            suffix = "')"
            if onclick.startswith(prefix) and onclick.endswith(suffix):
                self.navigation_tabs.add(onclick[len(prefix) : -len(suffix)])
        if tag.lower() == "div" and "tab-content" in classes and element_id.startswith("tab-"):
            self.content_tabs.add(element_id.removeprefix("tab-"))


def _unescaped_string_linebreak(script: str) -> tuple[int, int] | None:
    """Return the first raw line break in a normal JavaScript string.

    JavaScript comments and template literals are separate lexical contexts;
    line breaks there are valid and must not create false positives. Escaped
    line continuations in single- and double-quoted strings are valid too.
    """

    state = "code"
    line = 1
    column = 1
    index = 0
    while index < len(script):
        char = script[index]
        following = script[index + 1] if index + 1 < len(script) else ""

        if state in {"single", "double", "template"} and char == "\\":
            if following == "\r" and index + 2 < len(script) and script[index + 2] == "\n":
                index += 3
                line += 1
                column = 1
            elif following in {"\r", "\n"}:
                index += 2
                line += 1
                column = 1
            else:
                index += 2
                column += 2
            continue

        if state in {"single", "double"}:
            if char in {"\r", "\n"}:
                return line, column
            expected = "'" if state == "single" else '"'
            if char == expected:
                state = "code"
        elif state == "template":
            if char == "`":
                state = "code"
        elif state == "line_comment":
            if char in {"\r", "\n"}:
                state = "code"
        elif state == "block_comment":
            if char == "*" and following == "/":
                index += 2
                column += 2
                state = "code"
                continue
        elif char == "/" and following == "/":
            state = "line_comment"
            index += 2
            column += 2
            continue
        elif char == "/" and following == "*":
            state = "block_comment"
            index += 2
            column += 2
            continue
        elif char == "'":
            state = "single"
        elif char == '"':
            state = "double"
        elif char == "`":
            state = "template"

        if char == "\n":
            line += 1
            column = 1
        elif char == "\r":
            if following != "\n":
                line += 1
                column = 1
        else:
            column += 1
        index += 1
    return None


@contextmanager
def _serve(srv: HTTPServer):
    thread = threading.Thread(target=srv.serve_forever, daemon=True)
    thread.start()
    try:
        yield srv
    finally:
        srv.shutdown()
        srv.server_close()


def _url(srv: HTTPServer, path: str) -> str:
    host, port = srv.server_address[:2]
    # host may be bytes/0.0.0.0 — normalise
    host_str = "127.0.0.1" if str(host) in ("0.0.0.0", "", "b''") else str(host)
    return f"http://{host_str}:{port}{path}"


class TestServerAuthEnabled:
    def test_dashboard_html_served_without_auth(self, monkeypatch: pytest.MonkeyPatch) -> None:
        # #402: Die HTML-Shell ist bewusst auth-frei (sonst kommt der Browser nie
        # an die Seite, um den Key einzugeben). Daten bleiben ueber /api/* geschuetzt
        # (siehe test_api_dashboard_endpoints_require_auth). Das JS fragt bei 401
        # nach dem Key.
        monkeypatch.setenv("SAMUEL_API_KEY", "secret-xyz")
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0)
        with _serve(srv):
            resp = urllib.request.urlopen(_url(srv, "/"), timeout=2)
            assert resp.status == 200
            assert b"S.A.M.U.E.L." in resp.read()
            resp2 = urllib.request.urlopen(_url(srv, "/dashboard"), timeout=2)
            assert resp2.status == 200

    def test_api_dashboard_endpoints_require_auth(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SAMUEL_API_KEY", "abc-123")
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0)
        with _serve(srv):
            req = urllib.request.Request(_url(srv, "/api/v1/dashboard/status"))
            with pytest.raises(urllib.error.HTTPError) as exc_info:
                urllib.request.urlopen(req, timeout=2)
            assert exc_info.value.code == 401

            req2 = urllib.request.Request(
                _url(srv, "/api/v1/dashboard/status"),
                headers={"Authorization": "Bearer abc-123"},
            )
            resp = urllib.request.urlopen(req2, timeout=2)
            assert resp.status == 200

    def test_auth_check_validates_key_immediately(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.setenv("SAMUEL_API_KEY", "abc-123")
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0)
        with _serve(srv):
            bad = urllib.request.Request(
                _url(srv, "/api/v1/auth/check"),
                headers={"X-API-Key": "wrong"},
            )
            with pytest.raises(urllib.error.HTTPError) as exc_info:
                urllib.request.urlopen(bad, timeout=2)
            assert exc_info.value.code == 401

            good = urllib.request.Request(
                _url(srv, "/api/v1/auth/check"),
                headers={"X-API-Key": "abc-123"},
            )
            response = urllib.request.urlopen(good, timeout=2)
            assert response.status == 200
            assert json.loads(response.read()) == {
                "authenticated": True,
                "auth_required": True,
            }

    def test_dashboard_html_has_immediate_shared_login_flow(
        self, monkeypatch: pytest.MonkeyPatch
    ) -> None:
        monkeypatch.setenv("SAMUEL_API_KEY", "abc-123")
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0)
        with _serve(srv):
            html = urllib.request.urlopen(_url(srv, "/"), timeout=2).read().decode()
        assert "/api/v1/auth/check" in html
        assert "API-Key akzeptiert" in html
        assert "authPromptPromise" in html
        assert 'id="auth-overlay"' in html
        assert 'id="auth-key" type="password"' in html
        assert "SAMUEL_API_KEY" in html
        assert "nur für diesen Browser-Tab" in html
        assert "API-Key vergessen" not in html
        assert "forgetApiKey" not in html
        assert "prompt('API-Key" not in html
        assert "bp.error==='permission_denied'" in html
        assert "EINGESCHRAENKT" in html
        assert 'id="theme-toggle"' in html
        assert "samuel-theme" in html
        assert 'html[data-theme="light"]' in html
        assert "localStorage.setItem('samuel-theme',normalized)" in html
        assert "aria-pressed" in html
        assert "/api/v1/settings/llm/global" in html
        assert "Default/Fallback gespeichert" in html
        assert "/api/v1/dashboard/llm/models/refresh" in html
        assert "Modelldaten aktualisieren" in html
        assert "Benchmarkdaten aktualisieren" in html
        assert "0 = keine explizite Steuerung" in html
        assert "Provider-Default · 0 ist nicht „aus“" in html
        assert "data-assessment" in html
        assert "Reasoning: ja" in html
        assert "Qualität: keine Daten" in html
        assert "updateModelAssessment" in html
        assert 'id="tab-problems"' in html
        assert "/api/v1/dashboard/problems" in html
        assert 'id="prob-debug"' in html
        assert 'id="tab-setup"' in html
        assert "/api/v1/setup/status" in html
        assert "submitSetup('configure',payload,out)" in html
        assert 'type="password"' in html


class TestServerDevMode:
    @pytest.mark.parametrize("path", ["/", "/dashboard"])
    def test_dashboard_version_is_visible_before_auth_and_matches_status(
        self, monkeypatch: pytest.MonkeyPatch, path: str
    ) -> None:
        monkeypatch.setenv("SAMUEL_API_KEY", "version-test-key")
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0)
        with _serve(srv):
            shell_response = urllib.request.urlopen(_url(srv, path), timeout=2)
            html = shell_response.read().decode()
            cache_control = shell_response.headers.get("Cache-Control")
            request = urllib.request.Request(
                _url(srv, "/api/v1/dashboard/status"),
                headers={"X-API-Key": "version-test-key"},
            )
            response = urllib.request.urlopen(request, timeout=2)
            status = json.loads(response.read())

        assert status["build"] == __build_info__.as_dict()
        assert status["build"]["product_version"] == __version__
        assert f'id="product-version">{__version__}</span>' in html
        assert cache_control == "no-store"
        if __build_info__.revision:
            assert __build_info__.revision not in html
        assert "v2.0.0-alpha" not in html
        assert "build.product_version" in html
        assert "build.revision" in html

    def test_dashboard_template_has_no_hardcoded_current_product_version(self) -> None:
        assert "__SAMUEL_PRODUCT_VERSION__" in DASHBOARD_HTML
        assert "2.0.0-alpha" not in DASHBOARD_HTML
        assert "2.0.0a0" not in DASHBOARD_HTML
        assert "2.0.0a1" not in DASHBOARD_HTML

    def test_dashboard_version_rendering_escapes_metadata_and_has_honest_fallback(
        self,
    ) -> None:
        rendered = render_dashboard_html('<script data-secret="x">')

        assert '<script data-secret="x">' not in rendered
        assert "&lt;script data-secret=&quot;x&quot;&gt;" in rendered
        assert 'id="product-version">0+unknown</span>' in render_dashboard_html("")

    def test_legacy_mode_fails_closed_when_key_unset(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        with pytest.raises(ValueError, match="requires SAMUEL_API_KEY"):
            create_server(bus, host="127.0.0.1", port=0)

    @pytest.mark.ci_preflight
    def test_first_run_setup_persists_for_restart_without_hot_reload(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path
    ) -> None:
        from unittest.mock import MagicMock

        for key in (
            "SCM_PROVIDER",
            "SCM_URL",
            "SCM_TOKEN",
            "SCM_REPO",
            "SCM_REQUIRED_STATUS_CONTEXT",
            "SAMUEL_API_KEY",
            "SLICE_HMAC_KEY",
            "SAMUEL_AUDIT_HMAC_KEY",
            "DEEPSEEK_API_KEY",
        ):
            monkeypatch.delenv(key, raising=False)
        config = MagicMock()
        config.get.side_effect = lambda key, default=None: (
            str(tmp_path / "config") if key == "agent.config_dir" else default
        )
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus,
            host="127.0.0.1",
            port=0,
            config=config,
            setup_scm_tester=lambda *_args: {"valid": True, "detail": "ok"},
            setup_llm_tester=lambda *_args: {"valid": True, "detail": "ok"},
            configuration_mode="setup",
            authentication=False,
        )
        payload = {
            "scm_provider": "gitea",
            "scm_url": "https://gitea.example.test",
            "scm_token": "scm-secret",
            "scm_repo": "owner/repo",
            "scm_required_status_context": "CI / demo-tests (pull_request)",
            "dashboard_port": "7777",
            "timezone": "Europe/Berlin",
            "llm_provider": "deepseek",
            "llm_api_key": "llm-secret",
            "llm_model": "unknown-manually-entered-model",
        }
        with _serve(srv):
            status = urllib.request.urlopen(_url(srv, "/api/v1/setup/status"), timeout=2)
            assert json.loads(status.read())["first_run"] is True
            request = urllib.request.Request(
                _url(srv, "/api/v1/setup/configure"),
                data=json.dumps(payload).encode(),
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            # Setup exercises the real TEST executor twice, each with a 10-second limit.
            result = json.loads(urllib.request.urlopen(request, timeout=30).read())
            key = result["api_key"]
            assert result["configured"] is True
            assert key

            final = json.loads(
                urllib.request.urlopen(_url(srv, "/api/v1/setup/status"), timeout=2).read()
            )
            assert final["values"]["scm_required_status_context"] == (
                "CI / demo-tests (pull_request)"
            )
            assert final["values"]["scm_required_status_context_source"] == "configured"
            assert final["values"]["llm_model"] == "unknown-manually-entered-model"
            assert final["values"]["timezone"] == "Europe/Berlin"
            assert (
                json.loads((tmp_path / "config/agent.json").read_bytes())["timezone"]
                == "Europe/Berlin"
            )
            assert final["first_run"] is False
            assert "scm-secret" not in json.dumps(final)
            assert "llm-secret" not in json.dumps(final)

        assert (tmp_path / ".env").stat().st_mode & 0o777 == 0o600
        assert (tmp_path / "config" / "llm.json").exists()

    def test_setup_write_is_denied_remotely_without_auth(self) -> None:
        from samuel.server import SAMUELRequestHandler

        handler = object.__new__(SAMUELRequestHandler)
        handler.client_address = ("192.0.2.20", 12345)
        assert handler._setup_access_allowed() is False
        handler.client_address = ("127.0.0.1", 12345)
        assert handler._setup_access_allowed() is True

    def test_problems_endpoint_returns_filterable_shape(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path
    ) -> None:
        from unittest.mock import MagicMock

        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        config = MagicMock()
        config.get.side_effect = lambda key, default=None: (
            str(tmp_path) if key == "agent.data_dir" else default
        )
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0, config=config, authentication=False)

        with _serve(srv):
            response = urllib.request.urlopen(_url(srv, "/api/v1/dashboard/problems"), timeout=2)
            body = json.loads(response.read())

        assert body == {
            "problems": [],
            "counts": {"error": 0, "warn": 0, "historical": 0},
        }


class TestSelfCheckRoute:
    def test_self_check_endpoint_returns_checks(self, monkeypatch: pytest.MonkeyPatch) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        bus = Bus()
        bus.register_command(
            "HealthCheck",
            lambda cmd: {
                "healthy": True,
                "checks": {"python": {"passed": True, "version": "3.12"}},
            },
        )
        srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
        with _serve(srv):
            import json as _json

            resp = urllib.request.urlopen(_url(srv, "/api/v1/dashboard/self_check"), timeout=2)
            body = _json.loads(resp.read())
            assert body["healthy"] is True
            assert any(c["name"] == "python" for c in body["checks"])

    def test_health_endpoint_matches_real_health_handler_contract(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path: Path,
    ) -> None:
        from unittest.mock import MagicMock

        from samuel.adapters.state.sqlite import SQLiteStateStore
        from samuel.slices.health.handler import HealthHandler

        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        bus = Bus()
        state = SQLiteStateStore(tmp_path)
        bus.state_store = state
        bus.run_projection_store = state.projections
        scm = MagicMock()
        scm.list_issues.return_value = []
        config = MagicMock()
        config.get.side_effect = lambda key, default=None: default
        health_handler = HealthHandler(
            bus,
            scm=scm,
            llm=None,
            config=config,
            state=state,
            projection_store=state.projections,
        )
        bus.register_command("HealthCheck", health_handler.handle)
        health_handler.handle(HealthCheckCommand())
        scm.reset_mock()
        srv = create_server(
            bus,
            host="127.0.0.1",
            port=0,
            scm=scm,
            config=config,
            authentication=False,
        )

        with _serve(srv):
            response = urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/health"),
                timeout=2,
            )
            body = json.loads(response.read())

        assert body["healthy"] is False
        assert body["checks"] == {
            "python": True,
            "git": True,
            "config": True,
            "execution_provider": True,
            "scm": True,
            "llm": False,
            "state": True,
            "authority": True,
        }
        assert body["passive"] is True
        scm.list_issues.assert_not_called()


class TestSettingsFlagRoute:
    def test_production_mode_rejects_flag_before_mutation(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path
    ) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        from samuel.core.config import FileConfig

        (tmp_path / "agent.json").write_text(
            json.dumps({"config_dir": str(tmp_path)}), encoding="utf-8"
        )
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        cfg = FileConfig(tmp_path)
        srv = create_server(bus, host="127.0.0.1", port=0, config=cfg, authentication=False)
        with _serve(srv):
            req = urllib.request.Request(
                _url(srv, "/api/v1/settings/flag"),
                data=json.dumps({"name": "eval", "enabled": True}).encode(),
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            with pytest.raises(urllib.error.HTTPError) as exc_info:
                urllib.request.urlopen(req, timeout=2)
            body = json.loads(exc_info.value.read())

        assert exc_info.value.code == 409
        assert body["code"] == "configuration_frozen"
        assert not (tmp_path / "features.json").exists()

    def test_setup_mode_persists_flag_for_restart(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path
    ) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        from samuel.core.config import FileConfig

        (tmp_path / "agent.json").write_text(
            json.dumps({"config_dir": str(tmp_path)}), encoding="utf-8"
        )
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        cfg = FileConfig(tmp_path)
        srv = create_server(
            bus,
            host="127.0.0.1",
            port=0,
            config=cfg,
            configuration_mode="setup",
            authentication=False,
        )
        with _serve(srv):
            import json as _json

            data = _json.dumps({"name": "eval", "enabled": True}).encode()
            req = urllib.request.Request(
                _url(srv, "/api/v1/settings/flag"),
                data=data,
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            resp = urllib.request.urlopen(req, timeout=2)
            body = _json.loads(resp.read())
            assert body.get("updated") is True
            assert cfg.feature_flag("eval") is False
            assert _json.loads((tmp_path / "features.json").read_text())["eval"] is True


class TestLLMModelsRoute:
    """#328: /api/v1/dashboard/llm/models must use base_url query param so the
    LLM-Editor can show models for a remote LMStudio/Ollama instance."""

    def _make_config(self):
        from unittest.mock import MagicMock

        cfg = MagicMock()
        cfg.get.side_effect = lambda k, d=None: d
        return cfg

    def test_llm_models_endpoint_uses_query_base_url(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path,
    ) -> None:
        """#328-AC: name matches issue-body anchor."""
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)

        captured: dict = {}

        class _FakeAdapter:
            def list_models(self):
                return [{"id": "remote-model-1", "model": "remote-model-1"}]

        def _fake_build_inner(provider, config, secrets, **kwargs):
            captured["provider"] = provider
            captured["base_url_override"] = kwargs.get("base_url_override")
            return _FakeAdapter()

        # server.py uses `from samuel.adapters.llm.factory import _build_inner`
        # lazily inside the GET handler — patching the module-level symbol
        # works because the import happens at request time.
        import samuel.adapters.llm.factory as _factory

        monkeypatch.setattr(_factory, "_build_inner", _fake_build_inner)

        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus, host="127.0.0.1", port=0, config=self._make_config(), authentication=False
        )
        with _serve(srv):
            from urllib.parse import quote

            url = _url(
                srv,
                "/api/v1/dashboard/llm/models?provider=lmstudio&base_url="
                + quote("http://192.0.2.21:1234"),
            )
            resp = urllib.request.urlopen(url, timeout=2)
            import json as _json

            body = _json.loads(resp.read())
            assert body["provider"] == "lmstudio"
            assert body["models"] == [{"id": "remote-model-1", "model": "remote-model-1"}]
            # Backend must have forwarded the base_url to _build_inner
            assert captured["base_url_override"] == "http://192.0.2.21:1234"

    def test_llm_models_endpoint_without_base_url_uses_config_default(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """If base_url query is omitted, the override is None — adapter falls back to config."""
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)

        captured: dict = {}

        class _FakeAdapter:
            def list_models(self):
                return []

        def _fake_build_inner(provider, config, secrets, **kwargs):
            captured["base_url_override"] = kwargs.get("base_url_override")
            return _FakeAdapter()

        import samuel.adapters.llm.factory as _factory

        monkeypatch.setattr(_factory, "_build_inner", _fake_build_inner)

        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus, host="127.0.0.1", port=0, config=self._make_config(), authentication=False
        )
        with _serve(srv):
            url = _url(srv, "/api/v1/dashboard/llm/models?provider=ollama")
            resp = urllib.request.urlopen(url, timeout=2)
            assert resp.status == 200
            assert captured["base_url_override"] is None

    def test_model_choices_include_task_specific_reasoning_and_suitability(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        from samuel.adapters.llm import costs

        monkeypatch.setattr(
            costs,
            "get_models_for_provider",
            lambda provider: [{"id": "vendor/reasoner", "model": "vendor/reasoner"}],
        )
        monkeypatch.setattr(
            costs,
            "get_model_reasoning_info",
            lambda model: {
                "is_reasoning": True,
                "source": "openrouter_metadata",
                "metadata": {"supported_efforts": ["high"]},
            },
        )
        seen: dict = {}

        def _suitability(model, task, *, threshold=50.0, overqualification_margin_ratio=None):
            seen.update(
                model=model,
                task=task,
                threshold=threshold,
                margin=overqualification_margin_ratio,
            )
            return {
                "available": True,
                "status": "below_threshold",
                "index": "coding_index",
                "score": 41.0,
                "threshold": threshold,
            }

        monkeypatch.setattr(costs, "get_model_suitability", _suitability)
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus, host="127.0.0.1", port=0, config=self._make_config(), authentication=False
        )
        with _serve(srv):
            response = urllib.request.urlopen(
                _url(
                    srv,
                    "/api/v1/dashboard/llm/models?provider=openrouter"
                    "&task=implementation&threshold=55",
                ),
                timeout=2,
            )
            body = json.loads(response.read())

        assert seen == {
            "model": "vendor/reasoner",
            "task": "implementation",
            "threshold": 55.0,
            "margin": 0.2,
        }
        assert body["models"][0]["reasoning_info"]["is_reasoning"] is True
        assert body["models"][0]["suitability"]["status"] == "below_threshold"
        assert body["models"][0]["cost_advisory"]["recommendation"] is None

    @pytest.mark.parametrize(
        "query",
        (
            "provider=openrouter&task=planning&margin=1.1",
            "provider=openrouter&task=planning&cost_advisory=maybe",
        ),
    )
    def test_model_choices_reject_invalid_advisory_controls(
        self, monkeypatch: pytest.MonkeyPatch, query: str
    ) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus, host="127.0.0.1", port=0, config=self._make_config(), authentication=False
        )
        with _serve(srv), pytest.raises(urllib.error.HTTPError) as exc:
            urllib.request.urlopen(
                _url(
                    srv,
                    "/api/v1/dashboard/llm/models?" + query,
                ),
                timeout=2,
            )

        assert exc.value.code == 400

    @pytest.mark.parametrize(
        "scope,expected_key", [("models", None), ("benchmarks", "benchmark-key")]
    )
    def test_model_refresh_endpoint_calls_real_cache_refresh(
        self,
        scope,
        expected_key,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        monkeypatch.setenv("OPENROUTER_API_KEY", "benchmark-key")
        from samuel.adapters.llm import costs

        seen: dict = {}

        def _refresh(*, api_key=None, config=None, scope=None):
            seen["scope"] = scope
            seen["api_key"] = api_key
            seen["config"] = config
            return {
                "count": 420,
                "benchmark_count": 125,
                "benchmark_error": None,
                "fetched_at": 1,
                "error": None,
            }

        monkeypatch.setattr(costs, "refresh_pricing", _refresh)
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus, host="127.0.0.1", port=0, config=self._make_config(), authentication=False
        )
        with _serve(srv):
            request = urllib.request.Request(
                _url(srv, f"/api/v1/dashboard/llm/{scope}/refresh"),
                data=b"{}",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            response = urllib.request.urlopen(request, timeout=2)
            body = json.loads(response.read())

        assert response.status == 200
        assert seen["api_key"] == expected_key
        assert seen["scope"] == scope
        assert seen["config"] is srv.RequestHandlerClass.dashboard._config
        assert body["count"] == 420
        assert body["benchmark_count"] == 125


@pytest.mark.parametrize(
    "provider,model", [("ollama", "llama3"), ("openrouter", "anthropic/claude-sonnet-4.6")]
)
@pytest.mark.parametrize("local_execution", [False, True])
def test_first_run_probes_and_persists_the_inherited_model(
    tmp_path, monkeypatch, provider, model, local_execution
):
    from samuel.adapters.llm import factory
    from samuel.core.config import FileConfig
    from samuel.slices.dashboard.data import get_llm_routing

    for key in ("SAMUEL_API_KEY", "SCM_URL", "SCM_TOKEN", "SCM_REPO", "SAMUEL_LLM_PROVIDER"):
        monkeypatch.delenv(key, raising=False)
    directory = tmp_path / "config"
    (directory / "llm").mkdir(parents=True)
    (directory / "agent.json").write_text(json.dumps({"config_dir": str(directory)}))
    tasks: dict[str, dict] = {
        task: {} for task in ("planning", "implementation", "review", "healing", "evaluation")
    }
    (directory / "llm/defaults.json").write_text(json.dumps({"tasks": tasks}))
    probed = []

    class Adapter:
        def __init__(self, selection):
            self.selection = selection

        def validate(self):
            return {"valid": True}

        def complete(self, messages, **kwargs):
            probed.append(self.selection)
            if self.selection != model:
                raise ValueError("unavailable")

    monkeypatch.setattr(factory, "_build_inner", lambda *_args, **kw: Adapter(kw["model_override"]))
    srv = create_server(
        Bus(),
        host="127.0.0.1",
        port=0,
        config=FileConfig(directory),
        configuration_mode="setup",
        authentication=False,
        setup_scm_tester=lambda *args: {"valid": True},
    )
    payload = {
        "scm_url": "https://scm.invalid",
        "scm_repo": "example/demo",
        "scm_token": "fixture",
        "llm_provider": provider,
        "llm_api_key": "fixture",
    }
    if local_execution:
        payload["local_project_execution"] = True
    with _serve(srv):

        def send(action, values):
            request = urllib.request.Request(
                _url(srv, "/api/v1/setup/" + action),
                data=json.dumps(values).encode(),
                headers={"Content-Type": "application/json"},
            )
            with urllib.request.urlopen(request, timeout=10) as response:
                return json.load(response)

        with pytest.raises(urllib.error.HTTPError) as failed:
            send("configure", {**payload, "llm_model": "unavailable"})
        assert failed.value.code == 400
        assert not (directory / "llm.json").exists()
        assert send("check-model", payload)["model"] == model
        if provider == "openrouter":
            saved_access = send(
                "add-provider", {"llm_provider": provider, "llm_api_key": "fixture"}
            )
            assert saved_access["configured"] and not (directory / "llm.json").exists()
            assert probed == ["unavailable", model]
            payload["llm_api_key"] = ""
        probe = send("configure", payload)["probes"]["execution"]
        if local_execution:
            assert probe["valid"] is True
        else:
            assert probe["status"] == "disabled" and probe["valid"] is None

    assert probed == ["unavailable", model, model]
    saved = json.loads((directory / "llm.json").read_text())
    assert saved["default"]["provider"] == provider
    assert saved[provider]["model"] == model
    routes = get_llm_routing(FileConfig(directory), str(directory))
    assert {row["task"] for row in routes} == set(tasks)
    assert all(row["provider"] == provider and row["model"] == model for row in routes)
    assert all(not row["provider_override"] and not row["model_override"] for row in routes)


class TestSetupLabelsRoute:
    def test_setup_labels_route_reachable(self, monkeypatch: pytest.MonkeyPatch, tmp_path) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)

        class _FakeSCM:
            def __init__(self):
                self.labels = []

            def list_labels(self):
                return list(self.labels)

            def create_label(self, name, color, description=""):
                label = {"id": 1, "name": name, "color": color, "description": description}
                self.labels.append(label)
                return label

        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})

        # Stage labels.json inside tmp_path/config, and chdir into tmp_path so
        # SetupHandler (project_root=.) picks it up.
        (tmp_path / "config").mkdir()
        import json as _json

        (tmp_path / "config" / "labels.json").write_text(
            _json.dumps({"labels": [{"name": "ready-for-agent", "color": "0e8a16"}]})
        )
        monkeypatch.chdir(tmp_path)

        srv = create_server(
            bus,
            host="127.0.0.1",
            port=0,
            scm=_FakeSCM(),
            configuration_mode="setup",
            authentication=False,
        )
        with _serve(srv):
            req = urllib.request.Request(
                _url(srv, "/api/v1/setup/labels"),
                data=b"",
                method="POST",
                headers={"Content-Type": "application/json"},
            )
            resp = urllib.request.urlopen(req, timeout=2)
            body = _json.loads(resp.read())
            assert body.get("synced") is True
            assert "ready-for-agent" in body.get("created", [])

    def test_saved_scm_can_sync_labels_in_same_setup_process(self, tmp_path, monkeypatch):
        from samuel.core.config import FileConfig

        for key in ("SAMUEL_API_KEY", "SCM_URL", "SCM_TOKEN", "SCM_REPO", "SCM_PROVIDER"):
            monkeypatch.delenv(key, raising=False)
        config = tmp_path / "config"
        config.mkdir()
        (config / "agent.json").write_text(json.dumps({"config_dir": str(config)}))
        (config / "labels.json").write_text(
            json.dumps({"labels": [{"name": "ready-for-agent", "color": "abcdef"}]})
        )
        calls: list[tuple[str, str]] = []

        def create_label(adapter, name, color, description):
            calls.append((adapter.repository_identity, name))
            return {"id": 1, "name": name}

        def list_labels(adapter):
            return [{"name": name} for repo, name in calls if repo == adapter.repository_identity]

        monkeypatch.setattr("samuel.adapters.gitea.adapter.GiteaAdapter.list_labels", list_labels)
        monkeypatch.setattr(
            "samuel.adapters.gitea.adapter.GiteaAdapter.workflow_files", lambda s: []
        )
        monkeypatch.setattr("samuel.doctor._scm_probe", lambda *args: {"reachable": True})
        monkeypatch.setattr(
            "samuel.adapters.gitea.adapter.GiteaAdapter.create_label",
            create_label,
        )
        srv = create_server(
            Bus(),
            host="127.0.0.1",
            port=0,
            config=FileConfig(config),
            setup_scm_tester=lambda *args: {"valid": True},
            configuration_mode="setup",
            authentication=False,
        )
        with _serve(srv):
            # The second save also must not keep using the previously saved SCM.
            for repo in ("fixture/first", "fixture/second"):
                for path, payload in (
                    (
                        "/api/v1/setup/configure",
                        {
                            "scm_provider": "gitea",
                            "scm_url": "https://scm.invalid",
                            "scm_repo": repo,
                            "scm_token": "synthetic-secret",
                            "llm_provider": "manual",
                        },
                    ),
                    ("/api/v1/setup/labels", {}),
                ):
                    req = urllib.request.Request(
                        _url(srv, path),
                        data=json.dumps(payload).encode(),
                        method="POST",
                        headers={"Content-Type": "application/json"},
                    )
                    with urllib.request.urlopen(req, timeout=3) as response:
                        body = json.loads(response.read())
                    assert body.get("configured", body.get("synced")) is True, body
        assert calls == [
            ("https://scm.invalid/fixture/first", "ready-for-agent"),
            ("https://scm.invalid/fixture/second", "ready-for-agent"),
        ]

    @pytest.mark.parametrize("case", ["production", "incomplete", "symlink"])
    def test_labels_reject_frozen_or_unknown_saved_scm_without_old_adapter_fallback(
        self, tmp_path, monkeypatch, case
    ):
        from samuel.core.config import FileConfig

        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        config = tmp_path / "config"
        config.mkdir()
        (config / "agent.json").write_text(json.dumps({"config_dir": str(config)}))
        (config / "labels.json").write_text(json.dumps({"labels": [{"name": "ready-for-agent"}]}))
        env = tmp_path / ".env"
        env.write_text("SCM_URL=https://scm.invalid\nSCM_TOKEN=synthetic-secret\n")
        if case == "symlink":
            env.rename(tmp_path / "other-env")
            env.symlink_to(tmp_path / "other-env")

        class StaleSCM:
            def list_labels(self):
                raise AssertionError("Unknown saved SCM must not use the previous adapter")

        srv = create_server(
            Bus(),
            host="127.0.0.1",
            port=0,
            scm=StaleSCM(),
            config=FileConfig(config),
            configuration_mode="production" if case == "production" else "setup",
            authentication=False,
        )
        with _serve(srv):
            req = urllib.request.Request(
                _url(srv, "/api/v1/setup/labels"), data=b"{}", method="POST"
            )
            if case == "production":
                with pytest.raises(urllib.error.HTTPError) as error:
                    urllib.request.urlopen(req, timeout=3)
                assert error.value.code == 409
                raw = error.value.read()
            else:
                with urllib.request.urlopen(req, timeout=3) as response:
                    raw = response.read()
                assert json.loads(raw)["synced"] is False
                assert "Stored SCM configuration unavailable" in json.loads(raw)["error"]
            assert b"synthetic-secret" not in raw


# #359: Click-Expand fuer OWASP/AI-Act-Codes im Audit-Trail + Schranken-Protokoll
class TestClickExpandMarkers:
    def test_audit_trail_has_click_expand_markers(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """HTML enthaelt die Klassen + data-attributes fuer das
        Click-Expand-Pattern im Workflow-Issue-Detail Audit-Trail."""
        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        # Audit-Trail-Renderer
        assert "trail-info-cell" in html
        assert "trail-info-row" in html
        assert "data-trail-idx" in html
        assert "data-trail-info-for" in html
        # ⓘ-Symbol als visueller Hint (HTML-Entity)
        assert "&#9432;" in html

    def test_security_barrier_has_click_expand_markers(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """HTML enthaelt die Klassen + data-attributes fuer das
        Click-Expand-Pattern im Security-Tab Schranken-Protokoll."""
        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        assert "barrier-info-cell" in html
        assert "barrier-info-row" in html
        assert "data-barrier-idx" in html
        assert "data-barrier-info-for" in html

    def test_compliance_legend_helpers_defined(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """JS-Helpers fuer den lazy Legend-Lookup sind im HTML."""
        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        assert "ensureLegend" in html
        assert "owaspDesc" in html
        assert "aiActDesc" in html
        assert "complianceCache" in html

    def test_compliance_legend_endpoint_serves_owasp_and_ai_act(
        self,
        monkeypatch: pytest.MonkeyPatch,
    ) -> None:
        """End-to-end: Endpoint liefert die Daten die das JS erwartet —
        mind. ein OWASP- und ein AI-Act-Eintrag mit Beschreibung."""
        import json as _json

        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
        with _serve(srv):
            resp = urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/compliance/legend"),
                timeout=2,
            )
            body = _json.loads(resp.read())
        # Legende kommt direkt aus core.owasp / core.ai_act — Spotcheck.
        owasp = body.get("owasp") or []
        ai_act = body.get("ai_act") or []
        assert owasp, "owasp legend must not be empty"
        assert ai_act, "ai_act legend must not be empty"
        # Mindestens ein OWASP-Eintrag mit Description
        assert any(r.get("description") for r in owasp), "owasp entries need descriptions"
        assert any(r.get("description") or r.get("title") for r in ai_act), (
            "ai_act entries need descriptions"
        )


def test_workflow_row_reads_are_independent_and_bound_to_the_visible_issue():
    import shutil
    import subprocess

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the asynchronous dashboard regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    script = next(
        script for script in collector.scripts if "function loadWorkflowDetail(" in script
    )
    handlers = script[
        script.index("document.getElementById('w-issues').addEventListener") : script.index(
            "async function loadProblems("
        )
    ]
    harness = r"""
const assert=require('node:assert/strict');
const nodes=new Map(), requests=[], notices=[];
function element(){
 return {style:{},listeners:{},buttons:[],textContent:'',scrollIntoView(){},
  addEventListener(name,fn){this.listeners[name]=fn;},appendChild(child){this.buttons.push(child);},
  set innerHTML(html){this.html=html;this.buttons=[];},get innerHTML(){return this.html||'';}};
}
const document={createElement:element,querySelectorAll:()=>[],getElementById(id){
 if(!nodes.has(id))nodes.set(id,element());return nodes.get(id);
}};
const esc=String, fmt=String, fmtTime=String;
const showToast=message=>notices.push(message);
const apiFetch=(url,options={})=>new Promise((resolve,reject)=>{
 requests.push({url,options,reject,reply:(data,code=200)=>resolve({status:code,ok:code===200,json:async()=>data})});
});
const tick=()=>new Promise(resolve=>setImmediate(resolve));
const id=name=>document.getElementById(name);
const row=issue=>id('w-issues').listeners.click({target:{closest:()=>({dataset:{issue}})}});
const close=()=>id('wd-close').listeners.click();
function take(issue){
 const batch=requests.splice(0);assert.equal(batch.length,2);
 const detail=batch.find(r=>r.url==='/api/v1/dashboard/workflow/'+issue);
 const recovery=batch.find(r=>r.url==='/api/v1/issues/'+issue+'/recovery');
 assert.ok(detail&&recovery);return {detail,recovery};
}
"""
    checks = r"""
(async()=>{
 row(1);const one=take(1);
 assert.equal(id('w-detail').style.display,'block');assert.equal(id('wd-num').textContent,'#1');
 assert.equal(id('wd-summary').hidden,true);
 one.detail.reply({number:1,status:'first'});await tick();
 assert.equal(id('wd-summary').hidden,false);assert.equal(id('wd-status').textContent,'first');
 row(2);const two=take(2);assert.equal(id('wd-history').hidden,true);
 two.recovery.reply({version:'v2',actions:['resume']});await tick();
 assert.doesNotMatch(id('wd-recovery').innerHTML,/wr-reason|Planungsmodell/);
 const oldButton=id('wd-recovery').buttons[0];one.recovery.reject(Error('old read'));await tick();
 assert.equal(id('wd-recovery').buttons[0],oldButton);
 row(3);const three=take(3);await oldButton.listeners.click();assert.equal(requests.length,0);
 three.detail.reply({number:3,status:'third'});await tick();two.detail.reply({number:2,status:'stale'});await tick();
 assert.equal(id('wd-num').textContent,'#3');assert.equal(id('wd-status').textContent,'third');
 three.recovery.reject(Error('recovery unavailable'));await tick();
 assert.match(id('wd-recovery').textContent,/nicht geladen/);assert.equal(id('wd-summary').hidden,false);
 row(4);const four=take(4);four.recovery.reply({version:'v4',actions:['resume']});await tick();
 const write=id('wd-recovery').buttons[0].listeners.click();const [post]=requests.splice(0);
 assert.equal(post.url,'/api/v1/issues/4/recovery');assert.equal(post.options.method,'POST');
 assert.deepEqual(JSON.parse(post.options.body),{action:'resume',reason:'',version:'v4'});
 close();four.detail.reply({number:4,status:'closed'});post.reply({});await write;await tick();
 assert.equal(requests.length,0);assert.equal(notices.length,0);assert.equal(id('w-detail').style.display,'none');
 row(5);const five=take(5);five.detail.reply({},404);five.recovery.reply({actions:[]});await tick();
 assert.match(id('wd-read-status').textContent,/Keine Audit-Events/);assert.equal(id('wd-history').hidden,true);
 row(6);const six=take(6);six.recovery.reply({version:'v6',actions:['end','replan']});await tick();
 assert.match(id('wd-recovery').innerHTML,/Planungsmodell/);
 assert.match(id('wd-recovery').innerHTML,/Auftrag unverändert/);
 assert.match(id('wd-recovery').innerHTML,/wr-reason/);
 row(7);const seven=take(7);seven.recovery.reply({version:'v7',actions:['end']});await tick();
 assert.match(id('wd-recovery').innerHTML,/wr-reason/);
 assert.doesNotMatch(id('wd-recovery').innerHTML,/Planungsmodell/);
})().catch(error=>{console.error(error);process.exitCode=1;});
"""
    completed = subprocess.run(
        [node, "-e", harness + handlers + checks],
        capture_output=True,
        text=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    assert completed.returncode == 0, completed.stderr


class TestAcceptanceCheckRendering:
    def test_workflow_detail_renders_manual_pending_separately(self) -> None:
        """#514: Der vorhandene acceptance_checks-Slot ist im UI sichtbar.

        MANUAL wird dabei weder als PASS noch als FAIL dargestellt.
        """
        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        assert 'id="wd-acceptance-checks"' in html
        assert "d.acceptance_checks" in html
        assert "MANUAL PENDING" in html
        assert "state==='manual_pending'" in html


class TestWorkflowStageRendering:
    def test_gate_result_table_distinguishes_skip_from_failure(self) -> None:
        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        assert 'id="wd-gate-results"' in html
        assert "d.gate_results" in html
        assert "skipped_precondition:'SKIP'" in html
        assert "not_applicable:'N/A'" in html

    def test_blocked_and_not_attempted_stages_are_distinct_from_failure(self) -> None:
        """#578: the browser preserves the outcome-bound API taxonomy."""

        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        assert "st.status==='done'?'ok'" in html
        assert "st.status==='failed'?'err'" in html
        assert "st.status==='blocked'?'warn':'info'" in html
        assert "class=\"badge-'+tone+" in html
        assert "esc(st.status)" in html

    def test_workflow_detail_http_preserves_bound_stage_outcomes(
        self, monkeypatch: pytest.MonkeyPatch, tmp_path
    ) -> None:
        from unittest.mock import MagicMock

        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        log_dir = tmp_path / "logs"
        log_dir.mkdir()
        correlation_id = "run-578-http"
        rows: list[tuple[str, dict[str, object]]] = [
            ("GateEvaluationCompleted", {"blocked": True}),
            (
                "HealingClassified",
                {"classification": "not_healable", "reason": "ambiguous_failed_criteria"},
            ),
            ("WorkflowBlocked", {"reason": "bound_healing:ambiguous_failed_criteria"}),
            ("CreatePR", {}),
        ]
        (log_dir / "agent.jsonl").write_text(
            "".join(
                json.dumps(
                    {
                        "ts": f"t{index}",
                        "name": "AuditEvent",
                        "payload": {
                            "message_name": name,
                            "issue": 578,
                            "correlation_id": correlation_id,
                            **payload,
                        },
                    }
                )
                + "\n"
                for index, (name, payload) in enumerate(rows, start=1)
            ),
            encoding="utf-8",
        )
        config = MagicMock()
        config.get.side_effect = lambda key, default=None: (
            str(tmp_path) if key == "agent.data_dir" else default
        )
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0, config=config, authentication=False)

        with _serve(srv):
            response = urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/workflow/578"),
                timeout=2,
            )
            body = json.loads(response.read())

        assert response.status == 200
        assert body["stages"]["gates"]["status"] == "failed"
        assert body["stages"]["pr"]["status"] == "blocked"
        assert body["stages"]["healing"]["status"] == "not_attempted"
        assert body["stages"]["healing"]["count"] == 0


class TestPassiveScoreRendering:
    def test_bound_observation_is_never_rendered_as_pass_or_fail(self) -> None:
        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        assert "Qualitätsbeobachtung" in html
        assert "h.non_binding===true" in html
        assert "NICHT BINDEND" in html
        assert "LEGACY PASS" in html
        assert "LEGACY FAIL" in html


class TestQualitySeriesRendering:
    def test_quality_tables_name_series_and_attribution_buckets(self) -> None:
        import samuel.server as _srv

        html = _srv.DASHBOARD_HTML
        assert "Aktive Score-Serie" in html
        assert "Serien-Calls" in html
        assert "Unattrib." in html
        assert "Andere Serien" in html
        assert "qualitySeriesLabel" in html
        assert "unattributed_calls" in html
        assert "other_series_calls" in html
        assert "keine Legacy-/Policy-/Formelmischung" in html


class TestDashboardJavaScript:
    def test_operator_dashboard_keeps_all_declared_feature_tabs(self) -> None:
        """A dashboard edit must not silently drop an existing feature surface."""

        expected_tabs = {
            "status",
            "llm",
            "quality",
            "activity",
            "workflow",
            "problems",
            "report",
            "logs",
            "security",
            "compliance",
            "setup",
            "settings",
            "selfcheck",
        }
        collector = _DashboardSurfaceCollector()
        collector.feed(DASHBOARD_HTML)

        assert collector.navigation_tabs == expected_tabs
        assert collector.content_tabs == expected_tabs

    def test_every_inline_script_parses_as_javascript(self) -> None:
        import tree_sitter_javascript
        from tree_sitter import Language, Parser

        collector = _InlineScriptCollector()
        collector.feed(DASHBOARD_HTML)
        parser = Parser(Language(tree_sitter_javascript.language()))

        assert collector.scripts, "dashboard must contain inline JavaScript"
        for number, script in enumerate(collector.scripts, start=1):
            tree = parser.parse(script.encode("utf-8"))
            assert not tree.root_node.has_error, f"inline script {number} is invalid JavaScript"

    def test_linebreak_guard_distinguishes_javascript_lexical_contexts(self) -> None:
        valid_script = """// ' and \" are harmless in comments
/* so are ' and \" in block comments */
const template = `line one
' and \" remain template content`;
const continued = 'line one\\
line two';
"""
        invalid_script = "const broken = 'line one\nline two';"

        assert _unescaped_string_linebreak(valid_script) is None
        assert _unescaped_string_linebreak(invalid_script) is not None

    def test_problem_steps_use_an_escaped_javascript_linebreak(self) -> None:
        """#539: Python must not consume the JavaScript newline escape."""
        import samuel.server as _srv

        assert "map(s=>'• '+s).join('\\n')" in _srv.DASHBOARD_HTML

    def test_inline_scripts_have_no_raw_linebreaks_in_normal_strings(self) -> None:
        """#539: validate the complete JavaScript delivered to the browser."""
        import samuel.server as _srv

        collector = _InlineScriptCollector()
        collector.feed(_srv.DASHBOARD_HTML)
        assert collector.scripts, "dashboard must contain inline JavaScript"
        for number, script in enumerate(collector.scripts, start=1):
            finding = _unescaped_string_linebreak(script)
            assert finding is None, (
                f"inline script {number} has an unescaped line break in a normal "
                f"JavaScript string at line {finding[0]}, column {finding[1]}"
            )


class TestTransferWarningsRoute:
    def test_route_uses_same_provider_catalogue_as_config(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path,
    ) -> None:
        """#486: The dashboard must expose every configured provider.

        A provider without a privacy location must remain visible and fail
        closed as an unknown third-country transfer.
        """
        from unittest.mock import MagicMock

        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        (tmp_path / "llm").mkdir()
        (tmp_path / "llm" / "providers.json").write_text(
            json.dumps(
                {
                    "providers": {
                        "claude": {"model": "claude-sonnet-4-6"},
                        "new-provider": {"model": "example-model"},
                    }
                }
            ),
            encoding="utf-8",
        )
        (tmp_path / "privacy.json").write_text(
            json.dumps(
                {
                    "allowed_regions": ["EU", "EEA", "CH"],
                    "provider_locations": {"claude": "US"},
                }
            ),
            encoding="utf-8",
        )
        cfg = MagicMock()
        cfg.get.side_effect = lambda key, default=None: (
            str(tmp_path) if key == "agent.config_dir" else default
        )

        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0, config=cfg, authentication=False)
        with _serve(srv):
            response = urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/transfer_warnings"),
                timeout=2,
            )
            warnings = json.loads(response.read())["transfer_warnings"]

        by_provider = {entry["provider"]: entry for entry in warnings}
        assert set(by_provider) == {"claude", "new-provider"}
        assert by_provider["claude"]["location"] == "US"
        assert by_provider["new-provider"]["location"] == "unknown"
        assert by_provider["new-provider"]["allowed"] is False
        assert by_provider["new-provider"]["warning"]

    def test_disabled_flag_suppresses_warnings_in_route_and_status(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path,
    ) -> None:
        from unittest.mock import MagicMock

        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        (tmp_path / "llm").mkdir()
        (tmp_path / "llm" / "providers.json").write_text(
            json.dumps({"providers": {"openai": {"model": "gpt-4o-mini"}}}),
            encoding="utf-8",
        )
        (tmp_path / "privacy.json").write_text(
            json.dumps(
                {
                    "allowed_regions": ["EU", "EEA", "CH"],
                    "provider_locations": {"openai": "US"},
                    "transfer_warning": False,
                }
            ),
            encoding="utf-8",
        )
        cfg = MagicMock()
        cfg.get.side_effect = lambda key, default=None: (
            str(tmp_path) if key in {"agent.config_dir", "agent.data_dir"} else default
        )

        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(bus, host="127.0.0.1", port=0, config=cfg, authentication=False)
        with _serve(srv):
            response = urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/transfer_warnings"),
                timeout=2,
            )
            entries = json.loads(response.read())["transfer_warnings"]
            status_response = urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/status"),
                timeout=2,
            )
            status = json.loads(status_response.read())

        assert entries == [
            {
                "provider": "openai",
                "location": "US",
                "allowed": False,
                "warning": None,
            }
        ]
        assert status["transfer_warnings"] == []


# #364/#477: delete_prompt keeps idempotent semantics and remains protected by
# the dashboard API key after removal of the entitlement gate.
class TestPromptDeleteIdempotent:
    def _make_config_pointing_to(self, tmp_path):
        from unittest.mock import MagicMock

        cfg = MagicMock()
        cfg.get.side_effect = lambda k, d=None: str(tmp_path) if k == "agent.config_dir" else d
        return cfg

    def test_delete_prompt_returns_200_when_no_override_exists(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path,
    ) -> None:
        """#364-AC: idempotenter No-op kommt als HTTP 200 zurueck mit
        ``deleted=False`` + ``reason="no override at this scope"``."""
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)

        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus,
            host="127.0.0.1",
            port=0,
            config=self._make_config_pointing_to(tmp_path),
            configuration_mode="setup",
            authentication=False,
        )
        with _serve(srv):
            import json as _json

            req = urllib.request.Request(
                _url(srv, "/api/v1/dashboard/llm/prompts/nonexistent.md"),
                method="DELETE",
            )
            resp = urllib.request.urlopen(req, timeout=2)
            assert resp.status == 200
            body = _json.loads(resp.read())
            assert body.get("deleted") is False
            assert "no override" in body.get("reason", "")
            assert body.get("error") is None

    def test_delete_prompt_is_frozen_in_production(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path,
    ) -> None:
        monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
        prompt = tmp_path / "llm" / "prompts" / "planner.md"
        prompt.parent.mkdir(parents=True)
        prompt.write_text("operator override", encoding="utf-8")
        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus,
            host="127.0.0.1",
            port=0,
            config=self._make_config_pointing_to(tmp_path),
            authentication=False,
        )

        with _serve(srv):
            req = urllib.request.Request(
                _url(srv, "/api/v1/dashboard/llm/prompts/planner.md"),
                method="DELETE",
            )
            with pytest.raises(urllib.error.HTTPError) as exc_info:
                urllib.request.urlopen(req, timeout=2)
            body = json.loads(exc_info.value.read())

        assert exc_info.value.code == 409
        assert body["code"] == "configuration_frozen"
        assert prompt.read_text(encoding="utf-8") == "operator override"

    def test_delete_prompt_requires_dashboard_api_key(
        self,
        monkeypatch: pytest.MonkeyPatch,
        tmp_path,
    ) -> None:
        """#477: removing entitlements must not remove HTTP authorization."""
        monkeypatch.setenv("SAMUEL_API_KEY", "dashboard-secret")
        (tmp_path / "auth.json").write_text(
            (Path(__file__).parents[1] / "config" / "auth.json").read_text(encoding="utf-8"),
            encoding="utf-8",
        )
        prompt = tmp_path / "llm" / "prompts" / "planner.md"
        prompt.parent.mkdir(parents=True)
        prompt.write_text("protected", encoding="utf-8")

        bus = Bus()
        bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
        srv = create_server(
            bus,
            host="127.0.0.1",
            port=0,
            config=self._make_config_pointing_to(tmp_path),
        )
        with _serve(srv):
            import json as _json

            req = urllib.request.Request(
                _url(srv, "/api/v1/dashboard/llm/prompts/planner.md"),
                method="DELETE",
            )
            with pytest.raises(urllib.error.HTTPError) as exc_info:
                urllib.request.urlopen(req, timeout=2)
            assert exc_info.value.code == 401
            body = _json.loads(exc_info.value.read())
            assert "unauthorized" in body.get("error", "")
        assert prompt.read_text(encoding="utf-8") == "protected"


def test_native_diagnostic_occurrences_survive_passive_problem_http(tmp_path):
    import logging
    from unittest.mock import MagicMock

    from samuel.adapters.audit.jsonl import JSONLAuditSink
    from samuel.core.bus import AuditMiddleware
    from samuel.core.issue_context import issue_scope
    from samuel.core.logging import AuditDiagnosticHandler

    config = MagicMock()
    config.get.side_effect = lambda key, default=None: (
        str(tmp_path) if key == "agent.data_dir" else default
    )
    bus = Bus()
    bus.add_middleware(
        AuditMiddleware(JSONLAuditSink(tmp_path / "logs" / "agent.jsonl", rotation="none"))
    )
    mirror = AuditDiagnosticHandler(bus)
    logger = logging.getLogger("samuel.core.bootstrap")
    for index in range(30):
        record = logger.makeRecord(
            logger.name,
            logging.ERROR,
            "samuel/core/bootstrap.py",
            615,
            "Runtime run-projection backfill failed",
            (),
            (KeyError, KeyError("private missing key"), None),
        )
        with issue_scope(890, f"diagnostic-{index}"):
            mirror.emit(record)
    for name, fields in (
        ("GateFailed", {"gate": "diff_secret_scan", "reason": "assigned-secret@8"}),
        ("WorkflowBlocked", {"reason": "bound_healing:gate_11_not_failed"}),
    ):
        bus.publish(
            Event(name=name, correlation_id="gate-attempt", payload={"issue": 890, **fields})
        )
    audit_before = (tmp_path / "logs" / "agent.jsonl").read_bytes()
    events: list[Event] = []
    bus.subscribe("*", events.append)
    srv = create_server(bus, host="127.0.0.1", port=0, config=config, authentication=False)
    with (
        _serve(srv),
        urllib.request.urlopen(_url(srv, "/api/v1/dashboard/problems"), timeout=2) as response,
    ):
        payload = json.loads(response.read())
    data = payload.get("data", payload)
    row = next(p for p in data["problems"] if p["event"] == "DiagnosticRaised")
    assert row["count"] == 30
    assert row["reason"] == "Runtime run-projection backfill failed"
    assert row["exception"] == "KeyError"
    assert row["logger"] == "samuel.core.bootstrap"
    assert len(row["instances"]) == 20
    assert {i["correlation_id"] for i in row["instances"]} == {
        f"diagnostic-{i}" for i in range(10, 30)
    }
    assert "private missing key" not in json.dumps(data)
    stopped = next(p for p in data["problems"] if p["event"] == "WorkflowBlocked")
    assert "Healing" in stopped["title"]
    assert "Secret-Referenz" in " ".join(stopped["instances"][0]["related"][0]["next_steps"])
    assert (tmp_path / "logs" / "agent.jsonl").read_bytes() == audit_before
    assert events == []


def test_problem_view_renders_observed_detail_without_inventing_causality():
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip(
            "Node is needed only for executing the UI regression; HTTP and JS syntax checks remain mandatory"
        )
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            source = statement.text or b""
            if (
                statement.type == "function_declaration"
                and name
                and name.text in (b"filterProblems", b"fmtTime")
                or statement.type == "lexical_declaration"
                and source.startswith(b"const esc=")
            ):
                functions.append(source.decode())
    assert len(functions) == 3
    harness = (
        """
const elements = new Map();
const document = {
 getElementById(id) {if (!elements.has(id)) elements.set(id, {value:'',checked:false,innerHTML:''});return elements.get(id);},
 querySelectorAll() {return [];},
 createElement() {return {textContent:'',get innerHTML(){return String(this.textContent).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;');}};}
};
const allProblems = JSON.parse(require('fs').readFileSync(0, 'utf8'));
"""
        + "\n".join(functions)
        + "\nfilterProblems();process.stdout.write(document.getElementById('prob-body').innerHTML);"
    )
    row = {
        "title": "DiagnosticRaised",
        "reason": "operation failed <script>",
        "exception": "KeyError",
        "status": "active",
        "category": "system",
        "level": "error",
        "count": 30,
        "logger": "bootstrap",
        "cause": "Root Cause nicht belegt",
        "instances": [
            {
                "timestamp": "now",
                "issue": 890,
                "correlation_id": f"run-{i}",
                "reason": "operation failed <script>",
                "related": [
                    {
                        "event": "GateFailed",
                        "gate": "diff_secret_scan",
                        "reason": "assigned-secret@8 <script>",
                        "title": "Secret-Prüfung",
                        "next_steps": ["Secret-Referenz prüfen <script>"],
                    }
                ],
            }
            for i in range(30)
        ],
    }
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps([row]),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    html = result.stdout
    assert "Diagnose: operation failed &lt;script&gt;" in html
    assert "Klasse: KeyError" in html
    assert "Root Cause nicht belegt" in html
    assert "keine Kausalkette" in html
    assert "Was tun: Secret-Referenz prüfen &lt;script&gt;" in html
    assert "Korrelation belegt keine Kausalität" in html
    assert "Korrelation run-10" in html and "Korrelation run-29" in html
    assert "Korrelation run-9 ·" not in html
    assert "<script>" not in html


@pytest.mark.parametrize("writable", [False, True])
@pytest.mark.parametrize("registered", [False, True])
def test_setup_view_explains_existing_reconfiguration_lifecycle(writable, registered):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if (
                statement.type == "function_declaration"
                and name
                and name.text == b"loadSetupWizard"
            ):
                functions.append((statement.text or b"").decode())
    assert len(functions) == 1
    harness = (
        """
const authMode='local_identity';
const payload = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const elements = new Map();
const document = {querySelectorAll:()=>[],getElementById(id){
 if(!elements.has(id))elements.set(id,{textContent:'',value:'',disabled:false,style:{}});
 return elements.get(id);
}};
let setupLoaded=false,setupWritable=false,setupTransition=false,setupHostControl=false,setupRuntimeMode="";
const updateSetupProvider=()=>{};
const loadWebhookDiagnostics=async()=>{};
const apiFetch=async (path,options)=>{
 if(path!=='/api/v1/setup/status'||options)throw new Error('Unexpected product effect');
 return {ok:true,status:200,json:async()=>payload};
};
"""
        + functions[0]
        + """
loadSetupWizard().then(()=>process.stdout.write(JSON.stringify({
 text:document.getElementById('setup-status').textContent,
 disabled:document.getElementById('setup-save').disabled,
 fieldsDisabled:document.getElementById('setup-fields').disabled,
 completionDisabled:document.getElementById('setup-completion').disabled,
 projectHidden:document.getElementById('setup-project-preparation').style.display,
 host:document.getElementById('setup-project-host').value,
 hostDisabled:document.getElementById('setup-project-host').disabled
}))).catch(()=>process.exit(1));
"""
    )
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps(
            {
                "first_run": False,
                "configuration": {"writable": writable},
                "values": {},
                "oci_project_registration": True,
                "project": {"registered": registered},
                "project_preparation": {
                    "status": "prepared",
                    "request": {"host_source": "/srv/prepared"},
                },
            }
        ),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    view = json.loads(result.stdout)
    assert view["disabled"] is (not writable)
    assert view["completionDisabled"] is view["fieldsDisabled"]
    assert view["fieldsDisabled"] is (not writable)
    assert view["hostDisabled"] is registered
    assert view["projectHidden"] == ("none" if registered else "")
    assert view["host"] == "/srv/prepared"
    text = view["text"]
    assert ("Projektangaben vorbereitet" in text) is (not registered)
    if writable:
        assert "Schreibmodus aktiv" in text and "Neustart" in text
    else:
        steps = [
            "Produktionsdienst stoppen",
            "derselben Konfiguration",
            "--configuration-mode setup",
            "Setup beenden",
            "Produktionsruntime neu erzeugen",
            "gespeicherte/wirksame Werte",
        ]
        positions = [text.index(step) for step in steps]
        assert positions == sorted(positions)


@pytest.mark.parametrize("status", [200, 401, 403, 500])
def test_setup_fields_fail_closed_until_writable_status(status):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if (
                statement.type == "function_declaration"
                and name
                and name.text == b"loadSetupWizard"
            ):
                functions.append((statement.text or b"").decode())
    assert len(functions) == 1
    harness = (
        """
const authMode='local_identity';
const status=JSON.parse(require('fs').readFileSync(0,'utf8'));
const elements=new Map();
const document={querySelectorAll:()=>[],getElementById(id){
 if(!elements.has(id))elements.set(id,{textContent:'',value:'operator edit',disabled:false,style:{}});
 return elements.get(id);
}};
let setupLoaded=true,setupWritable=true,setupTransition=false,setupHostControl=false,setupRuntimeMode="";
const loadWebhookDiagnostics=async()=>{};
const apiFetch=async()=>({ok:status===200,status,json:async()=>({configuration:{},values:{}})});
"""
        + functions[0]
        + """
loadSetupWizard().then(()=>process.stdout.write(JSON.stringify({
 writable:setupWritable,fields:document.getElementById('setup-fields').disabled,
 save:document.getElementById('setup-save').disabled,
 value:document.getElementById('setup-scm-token').value
}))).catch(()=>process.exit(1));
"""
    )
    observed = json.loads(
        subprocess.run(
            [node, "-e", harness],
            input=json.dumps(status),
            text=True,
            capture_output=True,
            check=True,
            timeout=NODE_TEST_TIMEOUT_SECONDS,
        ).stdout
    )
    assert observed == {"writable": False, "fields": True, "save": True, "value": "operator edit"}


@pytest.mark.parametrize("mode", ["setup", "production"])
@pytest.mark.parametrize("outcome", ["running", "failed", "done", "stale", "malformed", "legacy"])
def test_initial_installation_status_is_read_only_without_host_worker(
    tmp_path, monkeypatch, outcome, mode
):
    from unittest.mock import MagicMock

    from samuel.adapters.api.auth import AuthRuntimeConfig, DashboardAuth
    from samuel.adapters.api.dashboard_handoff import DashboardHandoff
    from samuel.core.config import FileConfig
    from samuel.core.identity import READ_CONFIGURATION, AuthenticatedActor
    from samuel.core.project_binding import PROJECT_REQUEST_FILE

    if mode == "setup":
        monkeypatch.setenv("SAMUEL_MANAGED_PROJECT_HOST", "/srv/samuel/project")
    else:
        monkeypatch.delenv("SAMUEL_MANAGED_PROJECT_HOST", raising=False)
    monkeypatch.setenv("SAMUEL_PROJECT_BINDING_REQUIRED", "1")
    monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
    config = tmp_path / "config"
    config.mkdir()
    (config / "agent.json").write_text(json.dumps({"config_dir": str(config)}))
    project_request = config / PROJECT_REQUEST_FILE
    project_request.write_text(
        json.dumps(
            {
                "schema": "project-registration-request.v1",
                "host_source": "/srv/samuel/project",
                "container_target": "/workspace/project",
                "repository": "https://gitea.example.test/owner/repo",
                "initial_revision": "a" * 40,
            }
        )
        + "\n"
    )
    request_hash = hashlib.sha256(project_request.read_bytes()).hexdigest()
    (config / ".managed-start").write_text(request_hash + "\n")
    control = tmp_path / "control"
    control.mkdir()
    record = {
        "kind": "installation",
        "request": request_hash,
        "status": outcome if outcome in {"running", "failed", "done"} else "failed",
        "code": "production_health_failed",
        "reason": "Produktionsprüfung fehlgeschlagen.",
    }
    if outcome == "stale":
        record["request"] = "b" * 64
    raw = json.dumps(record)
    if outcome == "malformed":
        raw = "{"
    elif outcome == "legacy":
        raw = "c" * 32 + " failed"
    (control / "result").write_text(raw)
    (control / "result").chmod(0o400)
    actor = AuthenticatedActor(
        principal_id="reader",
        username="reader",
        kind="human",
        roles=("viewer",),
        permissions=frozenset({READ_CONFIGURATION}),
        authentication="session",
    )
    local = MagicMock()
    local.status.return_value = "active"
    local.list_principals.return_value = []
    local.authenticate_session.side_effect = lambda token: actor if token == "read-only" else None
    auth = DashboardAuth(AuthRuntimeConfig("local_identity", False, 5, 300), local=local)
    bus = Bus()
    srv = create_server(
        bus,
        host="127.0.0.1",
        port=0,
        config=FileConfig(config),
        configuration_mode=mode,
        authentication=auth,
    )
    handoff = DashboardHandoff(control)
    srv.RequestHandlerClass.host_handoff = handoff
    events: list[object] = []
    bus.subscribe("*", events.append)
    before = {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    with _serve(srv):
        with pytest.raises(urllib.error.HTTPError) as denied:
            urllib.request.urlopen(_url(srv, "/api/v1/setup/status"), timeout=2)
        assert denied.value.code == 401
        headers = {"Cookie": "samuel_session=read-only", "Content-Type": "application/json"}
        request = urllib.request.Request(_url(srv, "/api/v1/setup/status"), headers=headers)
        with urllib.request.urlopen(request, timeout=2) as response:
            status = json.loads(response.read())
        assert status["managed_start_request"] == request_hash
        assert status["managed_start_result"] == (
            record if outcome in {"running", "failed", "done"} else None
        )
        assert status["managed_start_pending"] is (mode == "setup")
        assert status["host_control"] is False
        assert status["can_configure"] is False
        assert "host_result" not in status
        assert status["configuration"]["mode"] == mode
        for path in ("configure", "host-transition"):
            request = urllib.request.Request(
                _url(srv, "/api/v1/setup/" + path),
                data=b"{}",
                headers=headers,
                method="POST",
            )
            with pytest.raises(urllib.error.HTTPError) as denied:
                urllib.request.urlopen(request, timeout=2)
            assert denied.value.code == 403
    assert not handoff.available()
    assert list(control.iterdir()) == [control / "result"]
    assert {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before
    assert events == []


@pytest.mark.parametrize(
    "scenario",
    [
        "failure-poll",
        "failure-production",
        "failure-reload",
        "failure-reload-reader",
        "released",
        "released-reader",
        "failure-reload-registered",
        "stale",
        "wrong-kind",
        "missing-marker",
        "legacy",
        "done",
        "network-loss",
        "http-loss",
        "forbidden",
        "unconfirmed",
        "running",
        "changed-request",
        "health-loss",
    ],
)
def test_initial_installation_browser_completion_contract(scenario):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the managed installation UI regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    names = {
        b"loadSetupWizard",
        b"followManagedStart",
        b"managedStartFailure",
        b"managedStartUnconfirmed",
    }
    functions = [
        (statement.text or b"").decode()
        for script in collector.scripts
        for statement in parser.parse(script.encode()).root_node.named_children
        if statement.type == "function_declaration"
        and (name := statement.child_by_field_name("name")) is not None
        and name.text in names
    ]
    assert len(functions) == len(names)
    harness = r"""
const assert=require('node:assert/strict');
const scenario=JSON.parse(require('fs').readFileSync(0,'utf8'));
const authMode='local_identity',elements=new Map();
const document={querySelectorAll:()=>[],getElementById(id){
 if(!elements.has(id))elements.set(id,{textContent:'',value:'operator edit',disabled:true,hidden:true,style:{},dataset:{},set innerHTML(value){assert.fail('HTML sink: '+value);}});
 return elements.get(id);
}};
let currentTab='setup',setupStartFollowing=false,setupWritable=false,setupLoaded=true;
let setupTransition=false,setupHostControl=false,setupRuntimeMode='',checks=0,healthChecks=0,ticks=0,reloads=0;
const setTimeout=resolve=>{assert.ok(++ticks<=180,'unbounded wait');resolve();};
const AbortSignal={timeout(ms){assert.equal(ms,10000);return {};}};
const out=document.getElementById('setup-result'),reason='<img src=x onerror="globalThis.xss=true"> Produktionsprüfung fehlgeschlagen.';
const request='a'.repeat(64),record={kind:'installation',request,status:'failed',code:'production_health_failed',reason};
const state={managed_project:true,managed_start_pending:true,managed_start_request:request,managed_start_result:record,
 configuration:{mode:'setup',writable:true},project:{registered:false,passed:false},values:{},can_configure:true};
const reply=value=>({ok:true,status:200,json:async()=>value});
async function apiFetch(path,options){
 assert.ok(!options?.method,'observation must not write or retry installation');
 if(path.endsWith('/health')){
  healthChecks++;
  if(scenario==='health-loss')throw Error('unobservable health');
  return reply({healthy:healthChecks>=2,technical_health:{status:healthChecks>=2?'passed':'failed'}});
 }
 assert.equal(path,'/api/v1/setup/status');checks++;
 if(scenario==='network-loss')throw Error('unobservable restart');
 if(scenario==='http-loss')return {ok:false,status:503};
 if(scenario==='forbidden')return {ok:false,status:403};
 const next=JSON.parse(JSON.stringify(state));
 if(scenario.startsWith('released')){
  next.managed_start_pending=false;next.managed_start_retry=true;
  next.can_configure=scenario==='released';
 }
 if(scenario==='failure-poll'&&checks===1)next.managed_start_result.status='running';
 if(scenario==='failure-production'||scenario==='failure-reload-registered'){
  next.configuration.mode='production';next.project={registered:true,passed:true};
 }
 if(scenario==='failure-reload-reader')next.can_configure=false;
 if(scenario==='stale')next.managed_start_result.request='b'.repeat(64);
 if(scenario==='wrong-kind')next.managed_start_result.kind='worker';
 if(scenario==='missing-marker')delete next.managed_start_request;
 if(scenario==='legacy'){delete next.managed_start_result;next.host_result='a'.repeat(32)+' failed';}
 if(scenario==='done')next.managed_start_result.status='done';
 if(scenario==='unconfirmed'||scenario==='health-loss')delete next.managed_start_result;
 if(scenario==='running'||(scenario==='changed-request'&&checks===1))next.managed_start_result.status='running';
 if(scenario==='running'){next.configuration.mode='production';next.project={registered:true,passed:true};}
 if(scenario==='changed-request'&&checks>1){next.managed_start_request='b'.repeat(64);next.managed_start_result.request='b'.repeat(64);next.configuration.mode='production';next.project={registered:true,passed:true};}
 if(['stale','wrong-kind','missing-marker','legacy','done'].includes(scenario)){
  next.configuration.mode=checks>=2?'production':'setup';
  next.project={registered:checks>=3,passed:checks>=4};
 }
 if(scenario==='health-loss'){next.configuration.mode='production';next.project={registered:true,passed:true};}
 return reply(next);
}
(async()=>{
 if(scenario.startsWith('released')){
  await loadSetupWizard();
  if(scenario==='released')assert.match(document.getElementById('setup-status').textContent,/erneut übergeben/);
 }else if(scenario.startsWith('failure-reload')){
  await loadSetupWizard();await loadSetupWizard();
  assert.equal(checks,2);assert.equal(ticks,0);assert.equal(healthChecks,0);
  assert.equal(setupWritable,false);assert.equal(document.getElementById('setup-fields').disabled,true);
  assert.equal(document.getElementById('setup-save').disabled,true);assert.equal(document.getElementById('setup-resume-host').hidden,true);
  assert.equal(document.getElementById('setup-completed').hidden,true);
  assert.ok(document.getElementById('setup-status').textContent.includes(reason));
 }else{
  const loadWizard=loadSetupWizard;loadSetupWizard=async()=>{reloads++;};
  await followManagedStart(out);
  if(scenario.startsWith('failure-')){
   assert.equal(checks,scenario==='failure-poll'?2:1);assert.equal(healthChecks,0);assert.equal(reloads,0);
  }else if(['stale','wrong-kind','missing-marker','legacy','done'].includes(scenario)){
   assert.equal(checks,5);assert.equal(healthChecks,2);assert.equal(reloads,1);
   assert.match(out.textContent,/Betrieb gestartet/);
  }else{
   assert.equal(checks,scenario==='forbidden'?1:['network-loss','http-loss'].includes(scenario)?30:180);
   assert.equal(reloads,0);assert.match(out.textContent,/Abschluss nicht bestätigt/);
   assert.equal(healthChecks,scenario==='health-loss'?180:0);
   assert.doesNotMatch(out.textContent,/fehlgeschlagen|Betrieb gestartet/);
   if(['unconfirmed','running'].includes(scenario)){
    await loadWizard();assert.equal(ticks,180);assert.equal(checks,181);
    assert.match(document.getElementById('setup-status').textContent,/Abschluss nicht bestätigt/);
   }
  }
 }
 if(scenario.startsWith('failure-')){assert.ok(out.textContent.includes(reason));assert.match(out.textContent,/Installation fehlgeschlagen/);}
 assert.equal(setupStartFollowing,false);assert.equal(setupWritable,scenario==='released');assert.equal(globalThis.xss,undefined);
 assert.equal(document.getElementById('setup-fields').disabled,scenario!=='released');assert.equal(document.getElementById('setup-save').disabled,scenario!=='released');
 assert.equal(document.getElementById('setup-scm-token').value,'operator edit');
 process.stdout.write('PASS');
})().catch(error=>{console.error(error);process.exitCode=1;});
"""
    result = subprocess.run(
        [node, "-e", "\n".join(functions) + harness],
        input=json.dumps(scenario),
        text=True,
        capture_output=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
        check=False,
    )
    assert result.returncode == 0, result.stderr
    assert result.stdout == "PASS"


def test_setup_waits_for_registered_healthy_service_across_a_slow_restart():
    import shutil
    import subprocess

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    start = DASHBOARD_HTML.index("async function followManagedStart(")
    end = DASHBOARD_HTML.index("async function checkFirstRun()", start)
    harness = """
let currentTab='setup',setupStartFollowing=false,checks=0,healthChecks=0;
const out={};
const statusField={textContent:'Installation fehlgeschlagen'};
const document={getElementById(id){
 if(id==='setup-status')return statusField;
 throw Error('unexpected element '+id);
}};
const setTimeout=(resolve)=>resolve();
const showToast=()=>{};
const loadSetupWizard=async()=>{out.reloaded=true;};
async function apiFetch(path){
 if(path.endsWith('/health'))return {ok:true,json:async()=>({healthy:++healthChecks>1})};
 checks++;
 if(checks>170)throw Error('unbounded probe');
 if(checks===1)throw Error('restarting');
 const project={registered:checks>=160,passed:checks>=161};
 return {ok:true,json:async()=>({configuration:{mode:'production'},project})};
}
"""
    result = subprocess.run(
        [
            node,
            "-e",
            harness
            + DASHBOARD_HTML[start:end]
            + """
const started=followManagedStart(out);
if(!statusField.textContent.includes('im Hintergrund')||statusField.textContent!==out.textContent){
 throw Error('previous failure still visible on retry');
}
started.then(()=>console.log(JSON.stringify([currentTab,checks,healthChecks,setupStartFollowing,out.reloaded])));
""",
        ],
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    assert json.loads(result.stdout) == ["setup", 162, 2, False, True]


@pytest.mark.parametrize("status", [400, 401, 403, 409])
def test_setup_save_surfaces_backend_error_and_preserves_authority(status):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if (
                statement.type == "function_declaration"
                and name
                and name.text in {b"setupValue", b"saveSetupWizard", b"submitSetup"}
            ):
                functions.append((statement.text or b"").decode())
    assert len(functions) == 3
    harness = (
        """
const status=JSON.parse(require('fs').readFileSync(0,'utf8'));
const elements=new Map(),effects=[];
const document={getElementById(id){
 if(!elements.has(id))elements.set(id,{value:'retained input',disabled:false,style:{},
 focus(options){effects.push(['focus',id,options]);},
 scrollIntoView(options){effects.push(['scroll',id,options]);}});
 return elements.get(id);
}};
let setupWritable=true,setupHostControl=false;
const showToast=()=>{};
const apiFetch=async(path,options)=>{
 if(!document.getElementById('setup-fields').disabled)throw Error('inputs enabled during save');
 if(path!=='/api/v1/setup/configure'||options.method!=='POST')throw Error('unexpected request');
 return {ok:false,status,json:async()=>status===400?
  {section:'scm',errors:['SCM_REQUIRED_STATUS_CONTEXT must not be empty']}:
  {code:status===409?'configuration_frozen':'access_denied',error:'access denied'}};
};
"""
        + "\n".join(functions)
        + """
saveSetupWizard().then(()=>process.stdout.write(JSON.stringify({
 text:document.getElementById('setup-result').textContent,effects,
 repositoryOpen:document.getElementById('setup-repository').open===true,
 fields:document.getElementById('setup-fields').disabled,
 save:document.getElementById('setup-save').disabled,
 token:document.getElementById('setup-scm-token').value
}))).catch(()=>process.exit(1));
"""
    )
    observed = json.loads(
        subprocess.run(
            [node, "-e", harness],
            input=json.dumps(status),
            text=True,
            capture_output=True,
            check=True,
            timeout=NODE_TEST_TIMEOUT_SECONDS,
        ).stdout
    )
    assert observed["fields"] is (status != 400)
    assert observed["save"] is (status != 400)
    assert observed["repositoryOpen"] is (status == 400)
    assert observed["token"] == "retained input"
    feedback = "setup-error-scm" if status == 400 else "setup-result"
    assert observed["effects"] == [
        ["focus", feedback, {"preventScroll": True}],
        ["scroll", feedback, {"block": "nearest"}],
    ]
    if status == 400:
        assert "SCM_REQUIRED_STATUS_CONTEXT must not be empty" in observed["text"]
        assert "korrigieren" in observed["text"]


def test_setup_markup_disables_inputs_before_status_and_explains_existing_test_policy():
    class SetupMarkup(HTMLParser):
        def __init__(self):
            super().__init__()
            self.in_fields = False
            self.controls = []
            self.fieldset = {}
            self.result = {}

        def handle_starttag(self, tag, attrs):
            attributes = dict(attrs)
            if tag == "fieldset" and attributes.get("id") in {"setup-fields", "setup-completion"}:
                assert "disabled" in attributes
                self.in_fields = True
                self.fieldset = attributes
            if self.in_fields and tag in {"input", "select", "button"}:
                self.controls.append(attributes.get("id"))
            if attributes.get("id") == "setup-result":
                self.result = attributes

        def handle_endtag(self, tag):
            if tag == "fieldset":
                self.in_fields = False

    import re

    markup = SetupMarkup()
    markup.feed(DASHBOARD_HTML)
    setup = DASHBOARD_HTML.split('id="tab-setup"', 1)[1].split("<!-- TAB: SETTINGS", 1)[0]
    assert setup.index("Repository prüfen") < setup.index('id="setup-fields"')
    assert setup.index("1. Repository und Arbeitskopie") < setup.index("2. Modellanbieter")
    assert setup.index("2. Modellanbieter") < setup.index('id="setup-operator-account"')
    assert setup.index('id="setup-operator-account"') < setup.index(
        "Einrichtung prüfen und abschließen"
    )
    assert "3. Einrichtung prüfen" not in setup
    assert "3. Weitere Konten (optional)" in DASHBOARD_HTML
    assert "Für die tägliche Arbeit" in setup and "weiteres Administratorkonto" in setup
    assert "Modellanbieter (Pflicht)" in setup
    assert "Modellanbieter (optional)" in setup and "API-Key (Pflicht)" in setup
    assert "Weitere hinzufügen" in setup and "Zugang prüfen und speichern" in setup
    assert "Anderes Modell wählen" not in setup and "Modellzugang prüfen" not in setup
    assert "setup-llm-model" not in DASHBOARD_HTML and "setup-model-choice" not in DASHBOARD_HTML
    assert "loadSetupModels(" not in DASHBOARD_HTML
    assert "for(let i=0;i<3;i++)addSetupProvider();" in DASHBOARD_HTML
    assert 'id="setup-repository" open><summary>' in setup
    assert 'id="setup-model" open><summary>' in setup
    repository, options = setup.split('id="setup-project-options">', 1)
    project, system = options.split('id="setup-system-options">', 1)
    assert 'id="setup-repository-feedback"' in repository
    assert "Weitere Projekteinstellungen (optional)" in project
    for field in (
        "setup-project-branch",
        "setup-label-choice",
        "setup-manual-labels",
        "setup-local-project-execution",
        "setup-runner-help",
        "setup-scm-required-status-context",
        "setup-ci-proposal",
    ):
        assert f'id="{field}"' in project
    assert "Systemeinstellungen (optional)" in system
    for field in ("setup-dashboard-port", "setup-log-level", "setup-timezone"):
        assert f'id="{field}"' in system.split("</details>", 1)[0]
    assert not re.search(r"<button[^>]+style=", setup)
    assert "disabled" in markup.fieldset
    assert {"setup-scm-token", "setup-llm-api-key", "setup-dashboard-api-key", "setup-save"} <= set(
        markup.controls
    )
    assert markup.result["tabindex"] == "-1"
    assert markup.result["aria-live"] == "polite"
    assert "config/eval.json" in DASHBOARD_HTML and "samuel-container toolchain" in DASHBOARD_HTML
    assert "Lokaler Projektordner" in DASHBOARD_HTML
    assert "data-native-only" in DASHBOARD_HTML and "data-oci-only" in DASHBOARD_HTML


@pytest.mark.parametrize(
    "mode, status, extra, expected_error",
    [
        ("setup", 400, {"scm_required_status_context": ""}, "SCM_REQUIRED_STATUS_CONTEXT"),
        ("setup", 400, {"timezone": "Unknown/Zone"}, "IANA timezone"),
        ("production", 409, {"timezone": "Europe/Berlin"}, "configuration_frozen"),
    ],
)
def test_setup_http_validation_and_freeze_precede_probes_and_writes(
    tmp_path, monkeypatch, mode, status, extra, expected_error
):
    from samuel.core.config import FileConfig

    for key in (
        "SAMUEL_API_KEY",
        "SCM_REQUIRED_STATUS_CONTEXT",
        "SCM_TOKEN",
        "SCM_URL",
        "SCM_REPO",
    ):
        monkeypatch.delenv(key, raising=False)
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "agent.json").write_text(json.dumps({"config_dir": str(config_dir)}))
    before = {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    probes = []

    def probe(*args):
        probes.append(args)
        raise AssertionError("Validation/freeze must run before live probes")

    bus = Bus()
    srv = create_server(
        bus,
        host="127.0.0.1",
        port=0,
        config=FileConfig(config_dir),
        setup_scm_tester=probe,
        setup_llm_tester=probe,
        configuration_mode=mode,
        authentication=False,
    )
    with _serve(srv):
        request = urllib.request.Request(
            _url(srv, "/api/v1/setup/configure"),
            data=json.dumps(
                {
                    "scm_provider": "gitea",
                    "scm_url": "https://example.test",
                    "scm_repo": "owner/repo",
                    "scm_token": "synthetic-secret",
                    "llm_provider": "manual",
                    **extra,
                }
            ).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request, timeout=2)
        raw = error.value.read()
        body = json.loads(raw)
    assert error.value.code == status
    if mode == "setup":
        assert any(expected_error in entry for entry in body["errors"])
    else:
        assert body["code"] == "configuration_frozen"
    assert b"synthetic-secret" not in raw
    assert probes == []
    assert {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize(
    "scope, subdir, expected_source",
    [
        ("generic", "", "operator-generic"),
        ("provider:deepseek", "provider/deepseek", "operator-provider:deepseek"),
        ("model:test-model", "model/test-model", "operator-model:test-model"),
    ],
)
@pytest.mark.parametrize("readable", [True, False])
def test_scoped_prompt_http_source_matches_exact_content(
    tmp_path, monkeypatch, scope, subdir, expected_source, readable
):
    from unittest.mock import MagicMock

    monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
    root = tmp_path / "llm" / "prompts"
    root.mkdir(parents=True)
    (root / "planner.md").write_text("GENERIC", encoding="utf-8")
    selected = root / subdir / "planner.md"
    selected.parent.mkdir(parents=True, exist_ok=True)
    if readable:
        selected.write_text("SELECTED", encoding="utf-8")
    else:
        selected.write_bytes(b"\xff")
    config = MagicMock()
    config.get.side_effect = lambda key, default=None: (
        str(tmp_path) if key == "agent.config_dir" else default
    )
    bus = Bus()
    bus.register_command("HealthCheck", lambda cmd: {"healthy": True, "checks": {}})
    srv = create_server(bus, host="127.0.0.1", port=0, config=config, authentication=False)
    with _serve(srv):
        response = urllib.request.urlopen(
            _url(srv, "/api/v1/dashboard/llm/prompts/planner.md?scope=" + scope),
            timeout=2,
        )
        body = json.loads(response.read())
    assert body["scope"] == scope
    assert body["content"] == ("SELECTED" if readable else "")
    if readable:
        assert body["source"]["source"] == expected_source
        assert body["source"]["path"] == str(selected)
    else:
        assert body["source"] == {"source": "none", "path": "", "mtime": 0.0}


@pytest.mark.parametrize(
    ("zone", "expected_zone"),
    [
        ("Europe/Berlin", "Europe/Berlin"),
        ("America/New_York", "America/New_York"),
        ("UTC", "UTC"),
        ("Invalid/Zone", "UTC"),
    ],
)
def test_dashboard_binds_existing_setup_timezone_without_workflow_effects(
    tmp_path, zone, expected_zone
):
    from samuel.cli import _write_agent_timezone
    from samuel.core.config import FileConfig

    _write_agent_timezone(tmp_path, zone)
    bus = Bus()
    bus.config = FileConfig(tmp_path)
    events: list[Event] = []
    bus.subscribe("*", events.append)
    srv = create_server(bus, host="127.0.0.1", port=0, config=bus.config, authentication=False)
    with _serve(srv):
        with urllib.request.urlopen(_url(srv, "/dashboard"), timeout=2) as response:
            html = response.read().decode()
        with urllib.request.urlopen(_url(srv, "/api/v1/dashboard/status"), timeout=2) as response:
            status = json.loads(response.read())
    assert f'data-timezone="{expected_zone}"' in html
    assert status["timezone"] == expected_zone
    assert events == []


@pytest.mark.parametrize(
    ("zone", "value", "expected"),
    [
        (
            "Europe/Berlin",
            "2026-10-04T07:49:40.754394+00:00",
            ["09:49:40", "GMT+2", "Europe/Berlin"],
        ),
        ("Europe/Berlin", "2026-01-04T07:49:40Z", ["08:49:40", "GMT+1", "Europe/Berlin"]),
        ("Europe/Berlin", "2026-10-25T00:30:00Z", ["02:30:00", "GMT+2"]),
        ("Europe/Berlin", "2026-10-25T01:30:00Z", ["02:30:00", "GMT+1"]),
        ("Europe/Berlin", "2026-10-04T09:49:40+02:00", ["09:49:40", "GMT+2"]),
        ("Europe/Berlin", "2026-10-04 07:49:40.754394+00:00", ["09:49:40", "GMT+2"]),
        ("UTC", "2026-10-04T07:49:40Z", ["07:49:40", "UTC"]),
        ("Invalid/Zone", "2026-10-04T07:49:40Z", ["07:49:40", "UTC", "nicht verfügbar"]),
        ("Europe/Berlin", "2026-10-04T07:49:40", ["2026-10-04T07:49:40", "Zeitzone unbekannt"]),
        ("Europe/Berlin", "invalid<script>", ["invalid<script>"]),
        ("Europe/Berlin", "", ["-"]),
    ],
)
def test_dashboard_time_format_uses_explicit_offset_not_browser_timezone(zone, value, expected):
    import os
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if statement.type == "function_declaration" and name and name.text == b"fmtTime":
                functions.append((statement.text or b"").decode())
    assert len(functions) == 1
    harness = (
        "const payload=JSON.parse(require('fs').readFileSync(0,'utf8'));"
        "const document={getElementById:()=>({dataset:{timezone:payload.zone}})};"
        + functions[0]
        + "process.stdout.write(fmtTime(payload.value));"
    )
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps({"zone": zone, "value": value}),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
        env={**os.environ, "TZ": "Pacific/Honolulu"},
    )
    for part in expected:
        assert part in result.stdout


def test_llm_view_formats_same_backend_call_without_altering_payload():
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if (
                statement.type == "function_declaration"
                and name
                and name.text in (b"fmtTime", b"loadLLM")
            ):
                functions.append((statement.text or b"").decode())
    assert len(functions) == 2
    harness = (
        """
const payload=JSON.parse(require('fs').readFileSync(0,'utf8'));
const original=JSON.stringify(payload);
const elements=new Map();
const document={getElementById(id){
 if(!elements.has(id))elements.set(id,{textContent:'',innerHTML:'',style:{},dataset:{timezone:'Europe/Berlin'}});
 return elements.get(id);
}};
const fmt=String,esc=String;
const renderModelCacheStatus=()=>{};
const apiFetch=async(path,options)=>{
 if(path!=='/api/v1/dashboard/llm'||options)throw new Error('Unexpected product effect');
 return {json:async()=>payload};
};
"""
        + "\n".join(functions)
        + """
loadLLM().then(()=>process.stdout.write(JSON.stringify({
 text:document.getElementById('l-last-call').textContent,
 unchanged:JSON.stringify(payload)===original
}))).catch(()=>process.exit(1));
"""
    )
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps(
            {
                "activity": {
                    "status": "idle",
                    "last_call": {
                        "task": "review",
                        "provider": "deepseek",
                        "model": "test-model",
                        "started_at": "2026-10-04T07:49:00+00:00",
                        "finished_at": "2026-10-04T07:49:40.754394+00:00",
                        "outcome": "response_received",
                    },
                }
            }
        ),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    result_view = json.loads(result.stdout)
    assert result_view["unchanged"] is True
    assert "09:49:00" in result_view["text"] and "09:49:40" in result_view["text"]
    assert "GMT+2" in result_view["text"] and "Europe/Berlin" in result_view["text"]
    assert "07:49" not in result_view["text"]


def test_setup_and_dashboard_share_passive_missing_project_status(tmp_path, monkeypatch):
    from unittest.mock import MagicMock

    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("PROJECT_ROOT", raising=False)
    monkeypatch.setenv("SAMUEL_PROJECT_BINDING_REQUIRED", "1")
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    config = MagicMock()
    config.get.side_effect = lambda key, default=None: (
        str(config_dir) if key == "agent.config_dir" else default
    )
    bus = Bus()
    bus.register_command("HealthCheck", lambda _: pytest.fail("passive GET ran active health"))
    srv = create_server(bus, host="127.0.0.1", port=0, config=config, authentication=False)
    before = {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    with _serve(srv):
        for _ in range(2):
            setup = json.loads(
                urllib.request.urlopen(_url(srv, "/api/v1/setup/status"), timeout=2).read()
            )
            health = json.loads(
                urllib.request.urlopen(_url(srv, "/api/v1/dashboard/health"), timeout=2).read()
            )
            assert setup["project"]["reason_code"] == "project_binding_missing"
            assert health["operational_readiness"]["status"] == "blocked"
            assert (
                health["operational_readiness"]["project"]["reason_code"]
                == "project_binding_missing"
            )
    after = {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}
    assert after == before


def test_llm_stored_and_process_snapshot_agree_across_authenticated_http_views(
    tmp_path: Path,
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    from samuel.core.config import FileConfig

    monkeypatch.setenv("SAMUEL_API_KEY", "synthetic-dashboard-key")
    monkeypatch.setenv("GEMINI_API_KEY", "synthetic-provider-secret")
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "auth.json").write_bytes(
        (Path(__file__).parents[1] / "config/auth.json").read_bytes()
    )
    (config_dir / "agent.json").write_text(
        json.dumps({"config_dir": str(config_dir), "data_dir": str(tmp_path / "data")})
    )
    (config_dir / "llm.json").write_text(
        json.dumps(
            {
                "default": {"provider": "gemini", "fallbacks": []},
                "gemini": {"model": "synthetic-model"},
            }
        )
    )
    config = FileConfig(config_dir)
    bus = Bus()
    bus.llm_routing_summary = {
        "default": "gemini",
        "default_source": "config",
        "fallbacks": [],
        "tasks": {"planning": "claude"},
    }
    events: list[Event] = []
    bus.subscribe("*", events.append)
    srv = create_server(bus, host="127.0.0.1", port=0, config=config, configuration_mode="setup")

    def request(path: str, payload: dict | None = None) -> dict:
        req = urllib.request.Request(
            _url(srv, path),
            data=None if payload is None else json.dumps(payload).encode(),
            headers={
                "Authorization": "Bearer synthetic-dashboard-key",
                "Content-Type": "application/json",
            },
        )
        with urllib.request.urlopen(req, timeout=2) as response:
            raw = response.read()
        assert b"synthetic-provider-secret" not in raw
        result = json.loads(raw)
        data = result.get("data", result)
        assert isinstance(data, dict)
        return data

    with _serve(srv):
        result = request(
            "/api/v1/settings/llm/global", {"provider": "deepseek", "fallbacks": ["ollama"]}
        )
        assert result["updated"] is True
        settings = request("/api/v1/dashboard/settings")
        status = request("/api/v1/dashboard/status")
        llm = request("/api/v1/dashboard/llm")
    global_config = settings["llm_global_config"]
    tile = next(row for row in status["tiles"] if row["key"] == "llm")
    assert global_config["provider"] == "deepseek"
    assert global_config["effective_provider"] == tile["value"] == llm["provider"] == "gemini"
    assert global_config["provider_source"] == tile["source"] == "config"
    assert global_config["restart_required"] and tile["restart_required"]
    assert (
        status["configuration"]["effective_config_digest"]
        == settings["configuration"]["effective_config_digest"]
    )
    assert status["build"]["revision"] == __build_info__.revision
    assert llm["activity"]["status"] == "unknown"
    assert config.get("llm.default.provider") == "gemini"
    assert events == []


def _render_settings_ui(payload):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if statement.type == "function_declaration" and name and name.text == b"loadSettings":
                functions.append((statement.text or b"").decode())
    assert len(functions) == 1
    harness = (
        """
const payload=JSON.parse(require('fs').readFileSync(0,'utf8'));
const currentActor={principal_id:'alex',permissions:payload.can_configure===false?[]:['configuration:write']};
function routingOperator(){return payload.can_configure===false;}
const elements=new Map();
const globalField={disabled:false};
const document={querySelectorAll(){return [];},getElementById(id){
 if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',style:{},dataset:{},addEventListener(){},querySelectorAll(){return id==='set-llm-global'?[globalField]:[];}});
 return elements.get(id);
}};
const window={};
const esc=value=>String(value).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
function loadDlq(){} function loadIdentityPanel(){}
const loadDoctorStatus=async()=>{};
const loadUpdatePreview=async()=>{};
async function apiFetch(path){return {json:async()=>path.includes('/settings')?payload:{transfer_warnings:[]}};}
"""
        + functions[0]
        + """
loadSettings().then(()=>process.stdout.write(JSON.stringify({html:elements.get('set-llm-global').innerHTML,
 mode:elements.get('settings-host-mode'),locked:globalField.disabled,
 applyLocked:Boolean(elements.get('configuration-apply')?.disabled),
 note:elements.get('settings-default-note').textContent,
 tasks:elements.get('settings-tasks-note').textContent,
 config:elements.get('set-config-mode').innerHTML,extension:elements.get('set-documentation-extension').innerHTML}))).catch(e=>{process.stderr.write(String(e));process.exit(1);});
"""
    )
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps(payload),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    return json.loads(result.stdout)


def test_settings_distinguishes_operator_routing_from_host_setup():
    session = {"phase": "maintenance", "maintenance": {"step": "setup"}}
    payload = {
        "can_configure": False,
        "configuration": {"mode": "setup", "writable": True, "session": session},
    }
    view = _render_settings_ui(payload)
    assert view["locked"] and "Betriebsstart" in view["note"]
    assert "configuration-enter" not in view["config"]
    assert " disabled" in view["extension"]
    payload["can_configure"] = True
    view = _render_settings_ui(payload)
    assert not view["locked"] and "configuration-enter" in view["config"]
    assert " disabled" not in view["extension"]


@pytest.mark.parametrize("owner", ["alex", "other"])
def test_settings_keeps_draft_actions_with_the_owner(owner):
    session = {"phase": "editing", "version": 4, "owner": owner}
    view = _render_settings_ui({"configuration": {"mode": "production", "session": session}})
    assert view["locked"] is (owner != "alex")
    assert bool(view["applyLocked"]) is (owner != "alex")
    assert ("anderes Konto" in view["tasks"]) is (owner != "alex")
    assert "configuration-recover" in view["config"]


@pytest.mark.parametrize("url", ["", "http://localhost:11434"])
def test_operator_default_lock_keeps_model_routing_available(url):
    view = _render_settings_ui(
        {
            "can_configure": False,
            "configuration": {"mode": "production", "session": {"phase": "idle"}},
            "llm_config": [{"task": "plan", "base_url": url}],
        }
    )
    assert view["locked"] is bool(url)
    assert ("Serveradresse" in view["note"]) is bool(url)
    assert "zuordnen" in view["tasks"]


def test_dashboard_actions_and_outcomes_share_both_palettes():
    import re

    css = DASHBOARD_HTML.split("<style>", 1)[1].split("</style>", 1)[0]
    assert "button:not(.tab):disabled" in css
    assert "button:not(.tab){background:var(--accent)" in css
    assert ":focus-visible" in css
    assert not re.search(r'<button\b[^>\n]*style="[^"]*(?:color|background):', DASHBOARD_HTML)
    for selector in (":root", 'html[data-theme="light"]'):
        palette = css.split(selector + "{", 1)[1].split("}", 1)[0]
        colors = dict(re.findall(r"--([a-z-]+):#([a-f0-9]{6})", palette))
        assert len({colors[k] for k in ("ok", "err", "warn", "accent")}) == 4
        for key in ("ok", "err", "warn"):
            red, green, _ = bytes.fromhex(colors[key])
            if key == "ok":
                assert green > red
            if key == "err":
                assert red > green
            assert f"var(--{key}-bg)" in css


@pytest.mark.parametrize("adapter_fact", [True, False])
def test_delivered_settings_js_separates_stored_default_from_process_fact(adapter_fact):
    payload = {
        "configuration": {"writable": False, "restart_required": True},
        "llm_global_config": {
            "provider": "deepseek",
            "effective_provider": "gemini",
            "provider_source": "config",
            "effective_status": "runtime_adapter" if adapter_fact else "process_configuration",
            "restart_required": True,
            "fallbacks": ["ollama"],
            "providers": ["gemini", "deepseek"],
        },
    }
    html = _render_settings_ui(payload)["html"]
    assert "Prozessdefault</label><div><strong>gemini</strong>" in html
    assert 'value="deepseek" selected' in html
    assert "Gespeicherter Default" in html and "Gespeicherte Fallback-Kette" in html
    assert "Neustart ausstehend" in html
    assert ("Adapter erzeugt; Nutzung nur durch Call-Facts belegt." in html) is adapter_fact
    assert ("kein Adapter-Nachweis" in html) is not adapter_fact


@pytest.mark.parametrize(
    ("mode", "host_control", "operation"),
    [("production", True, "setup"), ("setup", True, "start"), ("production", False, None)],
)
def test_settings_offers_the_managed_edit_and_apply_actions(mode, host_control, operation):
    writable = mode == "setup"
    session = (
        {"phase": "maintenance", "maintenance": {"step": "setup"}}
        if writable
        else {"phase": "idle"}
    )
    view = _render_settings_ui(
        {
            "configuration": {"mode": mode, "writable": writable, "session": session},
            "host_control": host_control,
        }
    )["mode"]
    assert view["hidden"] is (operation is None)
    assert view["dataset"].get("operation") == operation
    assert 'onclick="changeSettingsMode(this)"' in DASHBOARD_HTML


@pytest.mark.parametrize("mode", ["setup", "production"])
def test_authenticated_prompt_http_never_reads_or_lists_external_symlinks(
    tmp_path, monkeypatch, mode
):
    from unittest.mock import MagicMock

    key = "synthetic-prompt-test-credential"
    monkeypatch.setenv("SAMUEL_API_KEY", key)
    directory = tmp_path / "config/llm/prompts"
    directory.mkdir(parents=True)
    outside = tmp_path / "outside"
    outside.mkdir()
    (outside / "external.md").write_text("PRIVATE")
    (directory / "provider").symlink_to(outside, target_is_directory=True)
    (outside / "test").mkdir()
    victim = outside / "test/external.md"
    victim.write_text("PRIVATE")
    config = MagicMock()
    config.get.side_effect = lambda k, d=None: (
        str(tmp_path / "config") if k == "agent.config_dir" else d
    )
    auth_root = tmp_path / "config"
    (auth_root / "auth.json").write_text(
        (Path(__file__).parents[1] / "config/auth.json").read_text(), encoding="utf-8"
    )
    srv = create_server(Bus(), host="127.0.0.1", port=0, config=config, configuration_mode=mode)
    with _serve(srv):
        for path in [
            "/api/v1/dashboard/llm/prompts/external.md?scope=provider:test",
            "/api/v1/dashboard/llm/prompts?scope=provider:test",
        ]:
            request = urllib.request.Request(_url(srv, path), headers={"X-API-Key": key})
            with urllib.request.urlopen(request, timeout=2) as response:
                body = json.loads(response.read())
            assert body.get("content", "") == ""
            assert body.get("prompts", []) == []
        for method in ["POST", "DELETE"]:
            path = "/api/v1/dashboard/llm/prompts/external.md"
            if method == "DELETE":
                path += "?scope=provider:test"
            request = urllib.request.Request(
                _url(srv, path),
                method=method,
                data=json.dumps({"content": "ATTACK", "scope": "provider:test"}).encode()
                if method == "POST"
                else None,
                headers={"X-API-Key": key, "Content-Type": "application/json"},
            )
            with pytest.raises(urllib.error.HTTPError) as failure:
                urllib.request.urlopen(request, timeout=2)
            assert failure.value.code == (409 if mode == "production" else 400)
    assert victim.read_text() == "PRIVATE"


@pytest.mark.parametrize("field", ["default", "provider", "schedule"])
def test_setup_http_rejects_external_prompt_filename_before_persisting(
    tmp_path, monkeypatch, field
):
    from unittest.mock import MagicMock

    key = "synthetic-prompt-test-credential"
    monkeypatch.setenv("SAMUEL_API_KEY", key)
    config = MagicMock()
    config.get.side_effect = lambda k, d=None: str(tmp_path) if k == "agent.config_dir" else d
    payload: dict[str, object] = {"system_prompt": "/tmp/private.md"}
    if field == "provider":
        payload = {"system_prompt_by_provider": {"deepseek": "/tmp/private.md"}}
    if field == "schedule":
        payload = {
            "schedule": {
                "active": True,
                "from": "00:00",
                "to": "23:59",
                "provider": "deepseek",
                "model": "test",
                "system_prompt": "/tmp/private.md",
            }
        }
    (tmp_path / "auth.json").write_text(
        (Path(__file__).parents[1] / "config/auth.json").read_text(), encoding="utf-8"
    )
    srv = create_server(Bus(), host="127.0.0.1", port=0, config=config, configuration_mode="setup")
    with _serve(srv):
        request = urllib.request.Request(
            _url(srv, "/api/v1/settings/llm/task"),
            method="POST",
            data=json.dumps({"task": "planning", "config": payload}).encode(),
            headers={"X-API-Key": key, "Content-Type": "application/json"},
        )
        with pytest.raises(urllib.error.HTTPError) as failure:
            urllib.request.urlopen(request, timeout=2)
        assert failure.value.code == 400
    assert not (tmp_path / "llm/defaults.json").exists()


@pytest.mark.parametrize("mode", ["setup", "production"])
@pytest.mark.parametrize("catalog", ["missing", "stale", "unreachable"])
def test_task_and_schedule_save_do_not_consult_catalog(tmp_path, monkeypatch, mode, catalog):
    from unittest.mock import MagicMock

    from samuel.adapters.llm import costs

    monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
    config = MagicMock()
    config.get.side_effect = lambda k, d=None: str(tmp_path) if k == "agent.config_dir" else d

    def forbidden_catalog(*args, **kwargs):
        raise AssertionError("Saving must not consult the " + catalog + " catalog")

    monkeypatch.setattr(costs, "get_models_for_provider", forbidden_catalog)
    monkeypatch.setattr(costs, "get_pricing_info", forbidden_catalog)
    bus = Bus()
    srv = create_server(
        bus, host="127.0.0.1", port=0, config=config, configuration_mode=mode, authentication=False
    )
    payload = {
        "task": "planning",
        "config": {
            "provider": "openai",
            "model": "new-manual-model-id",
            "schedule": {
                "active": True,
                "from": "22:00",
                "to": "06:00",
                "provider": "deepseek",
                "model": "removed-from-catalog-id",
            },
        },
    }
    with _serve(srv):
        request = urllib.request.Request(
            _url(srv, "/api/v1/settings/llm/task"),
            method="POST",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        if mode == "production":
            with pytest.raises(urllib.error.HTTPError) as failure:
                urllib.request.urlopen(request, timeout=2)
            assert failure.value.code == 409
        else:
            result = json.loads(urllib.request.urlopen(request, timeout=2).read())
            assert result["updated"] is True
    path = tmp_path / "llm/defaults.json"
    if mode == "production":
        assert not path.exists()
    else:
        saved = json.loads(path.read_text())["tasks"]["planning"]
        assert saved["model"] == "new-manual-model-id"
        assert saved["schedule"]["model"] == "removed-from-catalog-id"


def test_task_and_schedule_markup_keep_free_input_and_valid_inline_handlers():
    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    class Fields(HTMLParser):
        def __init__(self):
            super().__init__()
            self.inputs = {}
            self.handlers = []

        def handle_starttag(self, tag, attrs):
            data = dict(attrs)
            if tag == "input":
                self.inputs[data.get("id")] = data
            self.handlers.extend(value for key, value in attrs if key.startswith("on") and value)

    observed = _run_suggestion_ui(
        {},
        r"""
(async()=>{
 await openLLMTaskEditor('planning');
 process.stdout.write(JSON.stringify({html:document.getElementById('llm-edit-planning').innerHTML}));
})().catch(error=>{process.stderr.write(String(error));process.exitCode=1;});
""",
    )
    fields = Fields()
    fields.feed(observed["html"])
    assert fields.inputs["ed-model-planning"]["value"] == "custom-unknown-model"
    assert fields.inputs["ed-sch-model-planning"]["value"] == "saved-schedule-model"
    assert fields.inputs["ed-model-planning"]["list"] == "ed-models-planning"
    assert fields.inputs["ed-sch-model-planning"]["list"] == "ed-sch-models-planning"
    parser = Parser(Language(tree_sitter_javascript.language()))
    assert fields.handlers
    for handler in fields.handlers:
        assert not parser.parse(handler.encode()).root_node.has_error, handler


def test_passive_http_exposes_persisted_writer_failure_without_probe(tmp_path, monkeypatch):
    from samuel.adapters.state.sqlite import SQLiteStateStore
    from samuel.core.health_projection import record_audit_writer

    monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
    state = SQLiteStateStore(tmp_path)
    record_audit_writer(
        state.projections,
        instance_uuid=state.status().authority_instance,
        writer_id="sha256:test-writer",
        process_uuid="writer",
        state="write_failed",
        primary_error="append_refused",
        fallback_error="no_space",
    )
    bus = Bus()
    bus.state_store = SQLiteStateStore(tmp_path)
    bus.run_projection_store = bus.state_store.projections
    bus.register_command("HealthCheck", lambda _: pytest.fail("passive GET ran active health"))
    before = state.projections.list_projections()
    srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
    with _serve(srv):
        for _ in range(2):
            observed = json.loads(
                urllib.request.urlopen(_url(srv, "/api/v1/dashboard/health"), timeout=2).read()
            )
            assert observed["audit_writer"]["status"] == "loss_detected"
            assert observed["audit_writer"]["writers"][0]["summary"]["lost_events"] == 1
    assert state.projections.list_projections() == before


@pytest.mark.parametrize("posted", [False, True])
def test_workflow_http_distinguishes_clarification_from_posted_plan_after_restart(
    tmp_path, monkeypatch, posted
):
    from samuel.adapters.state.sqlite import SQLiteStateStore
    from samuel.slices.run_projection.handler import RunProjectionHandler

    monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
    state = SQLiteStateStore(tmp_path)
    projector = RunProjectionHandler(Bus(), state.projections)
    names = ["IssueReady", "WorkflowBudgetAdmitted", "ClarificationRequested"]
    if posted:
        names.extend(["ClarificationAccepted", "PlanCreated", "PlanPosted", "PlanValidated"])
    for index, name in enumerate(names):
        projector.record(
            issue_number=227,
            correlation_id="clarification",
            event_name=name,
            payload={"issue": 227},
            timestamp=f"2026-11-09T10:00:0{index}Z",
        )
    before = state.projections.list_projections()
    for _ in range(2):
        bus = Bus()
        bus.state_store = SQLiteStateStore(tmp_path)
        bus.run_projection_store = bus.state_store.projections
        srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
        with _serve(srv):
            with urllib.request.urlopen(_url(srv, "/api/v1/dashboard/workflow"), timeout=2) as r:
                row = next(row for row in json.load(r)["issues"] if row["number"] == 227)
            with urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/workflow/227"), timeout=2
            ) as r:
                detail = json.load(r)
            assert row["status"] == detail["status"] == ("planned" if posted else "waiting")
            assert detail["stages"]["plan"]["status"] == ("done" if posted else "pending")
            assert detail["runs"][0]["stages_done"] == (1 if posted else 0)
            assert detail["stages"]["implement"]["status"] == "pending"
            assert detail["stages"]["llm"]["status"] == "pending"
    assert state.projections.list_projections() == before


def test_workflow_http_keeps_failed_run_after_operator_audit_and_restart(tmp_path, monkeypatch):
    from samuel.adapters.state.sqlite import SQLiteStateStore
    from samuel.slices.run_projection.handler import RunProjectionHandler

    monkeypatch.delenv("SAMUEL_API_KEY", raising=False)
    state = SQLiteStateStore(tmp_path)
    projector = RunProjectionHandler(Bus(), state.projections)
    for name, correlation, timestamp, extra in [
        (
            "WorkflowBlocked",
            "workflow",
            "2026-11-09T10:00:00Z",
            {"task": "implementation", "reason": "no_parseable_patches"},
        ),
        ("Implement", "workflow", "2026-11-09T10:00:01Z", {}),
        (
            "AuditEvent",
            "operator",
            "2026-11-09T10:01:00Z",
            {"action": "workflow_attempt_retired"},
        ),
    ]:
        projector.record(
            issue_number=208,
            correlation_id=correlation,
            event_name=name,
            payload={"issue": 208, **extra},
            timestamp=timestamp,
        )
    bus = Bus()
    bus.state_store = SQLiteStateStore(tmp_path)
    bus.run_projection_store = bus.state_store.projections
    before = state.projections.list_projections()
    srv = create_server(bus, host="127.0.0.1", port=0, authentication=False)
    with _serve(srv):
        for _ in range(2):
            with urllib.request.urlopen(_url(srv, "/api/v1/dashboard/workflow"), timeout=2) as r:
                row = next(row for row in json.load(r)["issues"] if row["number"] == 208)
            with urllib.request.urlopen(
                _url(srv, "/api/v1/dashboard/workflow/208"), timeout=2
            ) as r:
                detail = json.load(r)
            assert row["status"] == detail["status"] == "blocked"
            assert row["runs_count"] == len(detail["runs"]) == 1
            assert detail["events"][-1]["event"] == "AuditEvent"
            assert detail["stages"]["implement"]["status"] == "failed"
            assert detail["stages"]["implement"]["reason"] == "no_parseable_patches"
    assert state.projections.list_projections() == before


@pytest.mark.parametrize(
    "status,label",
    [
        ("written", "Letzter Write erfolgreich"),
        ("degraded", "Hauptpfad gestört, Ersatzpfad genutzt"),
        ("loss_detected", "Ereignisverlust festgestellt"),
        ("unknown", "Nicht aktuell geprüft"),
    ],
)
def test_audit_writer_ui_renders_distinct_states_and_escapes_details(status, label):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    parser = Parser(Language(tree_sitter_javascript.language()))
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    functions = []
    for script in collector.scripts:
        for statement in parser.parse(script.encode()).root_node.named_children:
            name = statement.child_by_field_name("name")
            if name and name.text in {b"auditWriterLabel", b"renderAuditWriter"}:
                functions.append((statement.text or b"").decode())
    assert len(functions) == 2
    harness = (
        """
const payload=JSON.parse(require('fs').readFileSync(0,'utf8'));
const esc=value=>String(value).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/"/g,'&quot;');
const fmt=value=>String(value);const fmtTime=value=>String(value);
"""
        + "\n".join(functions)
        + "\nprocess.stdout.write(renderAuditWriter(payload));"
    )
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps(
            {
                "status": status,
                "writers": [
                    {
                        "status": status,
                        "summary": {
                            "writer_id": "<script>alert(1)</script>",
                            "last_write": "primary_written",
                            "lost_events": 2,
                            "last_failure": {"state": "<img src=x onerror=x>"},
                        },
                    }
                ],
            }
        ),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    assert label in result.stdout
    assert "verloren 2" in result.stdout
    assert "<script>" not in result.stdout
    assert "<img src" not in result.stdout


def test_permission_diagnostics_render_operator_guidance_with_escaped_fields():
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    from samuel.core.permission_diagnostics import (
        PermissionActor,
        PermissionDiagnostic,
        PermissionOperation,
        PermissionOutcome,
    )

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    function = next(
        (statement.text or b"").decode()
        for script in collector.scripts
        for statement in parser.parse(script.encode()).root_node.named_children
        if statement.type == "function_declaration"
        and (name := statement.child_by_field_name("name")) is not None
        and name.text == b"renderPermissionDiagnostic"
    )
    value = PermissionDiagnostic(
        PermissionActor.RUNTIME, PermissionOperation.BRANCH_READ, PermissionOutcome.DENIED, 403
    ).to_dict()
    value["cause"] += " <img src=x onerror=alert(1)>"
    harness = (
        "const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');"
        + function
        + "process.stdout.write(renderPermissionDiagnostic(JSON.parse(require('fs').readFileSync(0,'utf8'))));"
    )
    result = subprocess.run(
        [node, "-e", harness],
        input=json.dumps(value),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    assert "Gezielte Operatorprüfung erforderlich" in result.stdout
    assert "Runtime-Bot" in result.stdout and "Operator:" in result.stdout
    assert "Mindestrecht ist unbekannt" in result.stdout
    assert "<img" not in result.stdout
    assert "&lt;img" in result.stdout


def test_permission_guard_survives_audit_and_passive_dashboard_http(tmp_path, monkeypatch):
    import logging
    from unittest.mock import Mock

    from samuel.adapters.audit.jsonl import JSONLAuditSink
    from samuel.adapters.auth.static_token import StaticTokenAuth
    from samuel.adapters.gitea.api import GiteaAPI
    from samuel.core.bus import AuditMiddleware
    from samuel.core.issue_context import issue_scope
    from samuel.core.logging import AuditDiagnosticHandler
    from samuel.core.ports import IVersionControl

    config = Mock()
    config.get.side_effect = lambda key, default=None: (
        str(tmp_path) if key == "agent.data_dir" else default
    )
    bus = Bus()
    bus.add_middleware(
        AuditMiddleware(JSONLAuditSink(tmp_path / "logs" / "agent.jsonl", rotation="none"))
    )
    mirror = AuditDiagnosticHandler(bus)
    logger = logging.getLogger("samuel.adapters.gitea.api")
    logger.addHandler(mirror)
    try:
        with issue_scope(897, "permission-guard-attempt"), pytest.raises(PermissionError):
            GiteaAPI(
                "https://must-not-connect.invalid", StaticTokenAuth("private-fixture")
            ).request("POST", "/repos/o/r/hooks")
    finally:
        logger.removeHandler(mirror)
    audit_before = (tmp_path / "logs" / "agent.jsonl").read_bytes()
    events: list[Event] = []
    bus.subscribe("*", events.append)
    scm = Mock(spec=IVersionControl)
    scm.capabilities = {"branch_protection"}
    error = RuntimeError("private-provider-response")
    error.status = 403
    scm.get_branch_protection.side_effect = error
    srv = create_server(bus, host="127.0.0.1", port=0, scm=scm, config=config, authentication=False)
    with _serve(srv):
        with urllib.request.urlopen(_url(srv, "/api/v1/dashboard/problems"), timeout=2) as response:
            payload = json.loads(response.read())
        data = payload.get("data", payload)
        row = next(p for p in data["problems"] if p.get("permission_diagnostic"))
        assert row["permission_diagnostic"]["state"] == "UNEXPECTED_PRIVILEGE_ESCALATION_REQUEST"
        assert row["permission_diagnostic"]["endpoint"] == "/repos/{owner}/{repo}/hooks"
        assert row["correlation_id"] == "permission-guard-attempt"
        assert row["issue"] == 897
        assert "Aufrufenden Pfad" in row["next_steps"][0]
        with urllib.request.urlopen(_url(srv, "/api/v1/dashboard/security"), timeout=2) as response:
            payload = json.loads(response.read())
        data = payload.get("data", payload)
        assert (
            data["branch_protection"]["permission_diagnostic"]["state"]
            == "OPERATOR_ACTION_REQUIRED"
        )
        assert "private-" not in json.dumps(data)
        with urllib.request.urlopen(_url(srv, "/"), timeout=2) as response:
            assert b"renderPermissionDiagnostic" in response.read()
    scm.get_branch_protection.assert_called_once_with("main")
    assert (tmp_path / "logs" / "agent.jsonl").read_bytes() == audit_before
    assert events == []


@pytest.mark.parametrize("status", [403, 404])
def test_dashboard_setup_default_scm_probe_explains_credential_failure(
    tmp_path, monkeypatch, status
):
    from samuel.adapters.gitea.api import GiteaAPIError
    from samuel.core.config import FileConfig

    for key in (
        "SAMUEL_API_KEY",
        "SCM_REQUIRED_STATUS_CONTEXT",
        "SCM_TOKEN",
        "SCM_URL",
        "SCM_REPO",
    ):
        monkeypatch.delenv(key, raising=False)
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    (config_dir / "agent.json").write_text(json.dumps({"config_dir": str(config_dir)}))
    before = {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()}

    def denied(_self):
        raise GiteaAPIError(status, "GET", "/repos/o/r/labels", "private-response-must-not-leak")

    monkeypatch.setattr("samuel.adapters.gitea.adapter.GiteaAdapter.list_labels", denied)
    srv = create_server(
        Bus(),
        host="127.0.0.1",
        port=0,
        config=FileConfig(config_dir),
        configuration_mode="setup",
        authentication=False,
    )
    with _serve(srv):
        request = urllib.request.Request(
            _url(srv, "/api/v1/setup/configure"),
            data=json.dumps(
                {
                    "scm_provider": "gitea",
                    "scm_url": "https://scm.invalid",
                    "scm_repo": "o/r",
                    "scm_token": "private-fixture",
                    "llm_provider": "manual",
                }
            ).encode(),
            method="POST",
            headers={"Content-Type": "application/json"},
        )
        with pytest.raises(urllib.error.HTTPError) as error:
            urllib.request.urlopen(request, timeout=2)
        assert error.value.code == 400
        raw = error.value.read()
        result = json.loads(raw)
        data = result.get("data", result)
    probe = data["probes"]["scm"]
    assert probe["permission_diagnostic"]["actor"] == "runtime_bot"
    assert probe["permission_diagnostic"]["operation"] == "label_read"
    assert probe["permission_diagnostic"]["state"] == (
        "OPERATOR_ACTION_REQUIRED" if status == 403 else "UNKNOWN"
    )
    assert "Operator:" in probe["detail"]
    assert b"private-" not in raw
    assert {str(p): p.read_bytes() for p in tmp_path.rglob("*") if p.is_file()} == before


@pytest.mark.parametrize("read", [False, True])
def test_delivered_webhook_ui_separates_read_action_and_escapes_values(read):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    names = {b"renderWebhookDiagnostics", b"loadWebhookDiagnostics", b"renderPermissionDiagnostic"}
    functions = []
    for script in collector.scripts:
        tree = parser.parse(script.encode())
        assert not tree.root_node.has_error
        for statement in tree.root_node.named_children:
            name = statement.child_by_field_name("name")
            if statement.type == "function_declaration" and name and name.text in names:
                functions.append((statement.text or b"").decode())
    assert len(functions) == len(names)
    harness = r"""
const read=JSON.parse(require('fs').readFileSync(0,'utf8'));
const out={innerHTML:'',textContent:''},requests=[];
const document={getElementById:()=>out};
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const apiFetch=async(url,options)=>{requests.push({url,options});return {ok:true,status:200,json:async()=>({
 provider:'gitea',note:'Keine neue Startsperre',checks:[{name:'Native Zustellung',state:'not_proven',status:'warn',detail:'<script>bad</script>',fix:'Protokolle abgleichen'}],
 hooks:[{target:{display:'<img onerror=bad>',private_target:true,receiver_path:false},missing_events:['<svg onload=bad>']}]
})};};
loadWebhookDiagnostics(read).then(()=>process.stdout.write(JSON.stringify({html:out.innerHTML,requests})));
"""
    result = subprocess.run(
        [node, "-e", "\n".join(functions) + harness],
        input=json.dumps(read),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    rendered = json.loads(result.stdout)
    assert rendered["requests"][0]["url"] == "/api/v1/dashboard/webhook" + ("/read" if read else "")
    assert rendered["requests"][0]["options"].get("method") == ("POST" if read else None)
    assert len(rendered["requests"]) == 1
    assert "not_proven" in rendered["html"] and "Nächster Schritt" in rendered["html"]
    assert "ALLOWED_HOST_LIST" in rendered["html"]
    assert "<script>" not in rendered["html"] and "<img" not in rendered["html"]
    assert "&lt;svg" in rendered["html"]


@pytest.mark.parametrize("response", ["ok", "forbidden", "unauthorized", "offline"])
def test_system_diagnostics_ui_is_passive_and_handles_errors_without_old_green_results(response):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    names = {
        b"renderSystemDiagnostics",
        b"loadSystemDiagnostics",
        b"renderWebhookDiagnostics",
        b"renderPermissionDiagnostic",
    }
    functions = []
    for script in collector.scripts:
        tree = parser.parse(script.encode())
        assert not tree.root_node.has_error
        for statement in tree.root_node.named_children:
            name = statement.child_by_field_name("name")
            if statement.type == "function_declaration" and name and name.text in names:
                functions.append((statement.text or b"").decode())
    assert len(functions) == len(names)
    harness = r"""
const response=JSON.parse(require('fs').readFileSync(0,'utf8'));
class Element {
 constructor(){this.html='old green';}
 set innerHTML(value){this.html=value;}
 get innerHTML(){return this.html;}
 set textContent(value){this.html=value;}
}
const out=new Element(),webhook=new Element(),requests=[];
const document={getElementById:id=>id==='set-diagnostics'?out:webhook};
const esc=s=>String(s).replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;');
const apiFetch=async(url,options)=>{
 requests.push({url,options});
 if(response==='offline')throw new Error('fixture-sensitive-error');
 return {ok:response==='ok',status:response==='forbidden'?403:401,json:async()=>({
 note:'Keine Gesamtfreigabe',coverage:'<img onerror=bad>',
 checks:['passed','failed','unknown','degraded'].map(status=>({name:'<script>bad</script>',status,source:'health',expected:'Begrenzter Befund',fix:'<svg onload=bad>',freshness:'stale',previous_failure:status==='unknown'})),
 webhook:{checks:[{name:'Native Zustellung',state:'not_proven',status:'warn',detail:'Kein Nachweis',fix:'Logs abgleichen'}]}
 })};
};
loadSystemDiagnostics().then(()=>process.stdout.write(JSON.stringify({html:out.innerHTML,webhook:webhook.innerHTML,requests})));
"""
    result = subprocess.run(
        [node, "-e", "\n".join(functions) + harness],
        input=json.dumps(response),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    rendered = json.loads(result.stdout)
    assert rendered["requests"] == [{"url": "/api/v1/dashboard/diagnostics"}]
    assert "old green" not in rendered["html"] + rendered["webhook"]
    assert "fixture-sensitive-error" not in rendered["html"]
    if response == "ok":
        for text in (
            "Geprüfte Voraussetzung erfüllt",
            "Fehler festgestellt",
            "Nachweis fehlt",
            "Eingeschränkt",
            "Letzter Befund war ein Fehler",
            "Nächster Schritt",
        ):
            assert text in rendered["html"]
        assert "<script>" not in rendered["html"] and "<img" not in rendered["html"]
        assert "&lt;svg" in rendered["html"]
        assert "not_proven" in rendered["webhook"]
    elif response == "forbidden":
        assert "Diagnoserecht fehlt" in rendered["html"]
    else:
        assert "Serververbindung prüfen" in rendered["html"]


@pytest.mark.parametrize(
    "scenario",
    [
        "open",
        "opened_during_fetch",
        "closed",
        "explicit",
        "explicit_opened_during_fetch",
        "explicit_reopened_during_fetch",
    ],
)
def test_delivered_settings_refresh_preserves_open_task_inputs(scenario):
    import shutil
    import subprocess

    import tree_sitter_javascript
    from tree_sitter import Language, Parser

    node = shutil.which("node")
    if not node:
        pytest.skip("Node is needed for the UI behavior regression")
    collector = _InlineScriptCollector()
    collector.feed(DASHBOARD_HTML)
    parser = Parser(Language(tree_sitter_javascript.language()))
    names = {b"loadSettings", b"loadTabData"}
    functions = []
    for script in collector.scripts:
        tree = parser.parse(script.encode())
        assert not tree.root_node.has_error
        for statement in tree.root_node.named_children:
            name = statement.child_by_field_name("name")
            if statement.type == "function_declaration" and name and name.text in names:
                functions.append((statement.text or b"").decode())
    assert len(functions) == len(names)
    harness = r"""
function routingOperator(){return false;}
const scenario=JSON.parse(require('fs').readFileSync(0,'utf8'));
let open=scenario==='open'||scenario==='explicit'||scenario==='explicit_reopened_during_fetch',requests=0,release,editor={};
const gate=scenario.endsWith('during_fetch')?new Promise(resolve=>{release=resolve;}):Promise.resolve();
const elements=new Map();
const document={querySelectorAll(){return open?[editor]:[];},getElementById(id){
 if(!elements.has(id))elements.set(id,{innerHTML:'',textContent:'',style:{},querySelectorAll(){return [];}});
 return elements.get(id);
}};
const draft=document.getElementById('set-llm-config');draft.innerHTML='unsaved manual model';
const freshness=document.getElementById('last-refresh');freshness.textContent='previous';
const window={},errors=[];
const ts=()=> 'fixture time';
console.error=(...args)=>errors.push(args.map(String).join(' '));
const esc=value=>String(value);
function loadDlq(){} function loadIdentityPanel(){} function loadUpdatePreview(){}
const loadDoctorStatus=async()=>{};
async function apiFetch(path){requests++;await gate;return {json:async()=>path.includes('/settings')?{configuration:{writable:false}}:{transfer_warnings:[]}};}
(async()=>{
 const pending=scenario.startsWith('explicit')?loadSettings():loadTabData('settings');
 if(release){open=true;editor={};release();}
 await pending;
 process.stdout.write(JSON.stringify({html:draft.innerHTML,requests,errors,freshness:freshness.textContent}));
})().catch(e=>{process.stderr.write(String(e));process.exit(1);});
"""
    result = subprocess.run(
        [node, "-e", "\n".join(functions) + harness],
        input=json.dumps(scenario),
        text=True,
        capture_output=True,
        check=True,
        timeout=NODE_TEST_TIMEOUT_SECONDS,
    )
    observed = json.loads(result.stdout)
    assert observed["errors"] == []
    if scenario in {
        "open",
        "opened_during_fetch",
        "explicit_opened_during_fetch",
        "explicit_reopened_during_fetch",
    }:
        assert observed["html"] == "unsaved manual model"
        assert observed["freshness"] == "previous"
    else:
        assert "Keine LLM-Config" in observed["html"]
    assert observed["requests"] == (0 if scenario == "open" else 2)


def test_only_main_login_dialog_collects_session_password():
    assert 'id="auth-key"' in DASHBOARD_HTML
    assert 'id="configuration-reauth"' not in DASHBOARD_HTML
    assert 'id="identity-current-password"' not in DASHBOARD_HTML
    assert "/api/v1/auth/reauth" not in DASHBOARD_HTML
