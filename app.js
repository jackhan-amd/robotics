'use strict';
const stageContent = {
  simulate: {status:'Verified example execution', title:'Start with a supplied scene.', body:'Run a supplied scene with its pinned backend and numerical checks. The simulator projects separate setup, simulation and benchmark tools; fine-tuning belongs to learned models.', repo:'physical-ai-simulators', action:'Open simulator recipes'},
  adapt: {status:'Reviewed inference, serving and adaptation smokes', title:'Start from a released checkpoint.', body:'Exercise native inputs and outputs, send a real serving request, then run a bounded fine-tuning path. Robot and driving projects separate model execution, service interfaces and fine-tuning from released weights.', repo:'physical-ai-policies', action:'Open policy recipes'},
  predict: {status:'Released-checkpoint inference', title:'Generate a possible future.', body:'Vista predicts driving frames, Cosmos generates native multiview video and MILE imagines BEV/action states. Open each model project for its recorded software and native inputs. World-model fine-tuning is not included.', repo:'physical-ai-worldmodels', action:'Open world-model recipes'},
  evaluate: {status:'Reviewed bounded feedback smokes', title:'Feed the next state back into the policy.', body:'OpenVLA/LIBERO and pi0.5/LIBERO verify fresh observation/action feedback. The policy runs on GPU; these LIBERO physics and rendering paths run on CPU. MILE checks native actor/RSSM latent feedback on GPU. The examples verify action and state feedback.', repo:'physical-ai-evaluation', action:'Open feedback recipes'}
};
const stageButtons = [...document.querySelectorAll('[data-stage]')];
function selectStage(button) {
  const data = stageContent[button.dataset.stage];
  stageButtons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  const panel = document.getElementById('stage-detail');
  panel.querySelector('.status').textContent = data.status;
  panel.querySelector('h3').textContent = data.title;
  panel.querySelector('div > p:last-child').textContent = data.body;
  const link = panel.querySelector('a');
  link.href = 'https://github.com/jackhan-amd/' + data.repo;
  link.textContent = data.action + ' ↗';
}
stageButtons.forEach((button, index) => {
  button.addEventListener('click', () => selectStage(button));
  button.addEventListener('keydown', event => {
    const keys = ['ArrowLeft', 'ArrowRight', 'Home', 'End'];
    if (!keys.includes(event.key)) return;
    event.preventDefault();
    const next = event.key === 'Home' ? 0 : event.key === 'End' ? stageButtons.length - 1 : (index + (event.key === 'ArrowRight' ? 1 : -1) + stageButtons.length) % stageButtons.length;
    stageButtons[next].focus(); selectStage(stageButtons[next]);
  });
});
const projectData = document.getElementById('project-data');
if (projectData && globalThis.PhysicalAICatalog) {
  const projects = JSON.parse(projectData.textContent);
  const api = globalThis.PhysicalAICatalog;
  const presets = JSON.parse(document.getElementById('workflow-link-data')?.textContent || '{}');
  const controls = document.querySelector('.catalog-controls');
  const buttons = [...document.querySelectorAll('[data-catalog-kind]')];
  const rows = [...document.querySelectorAll('[data-project-id]')];
  const selects = Object.fromEntries(['role','domain','family','physics','workflow'].map(key => [key, document.getElementById('catalog-' + key)]));
  const query = document.getElementById('catalog-query');
  const count = document.querySelector('.catalog-count');
  const context = document.getElementById('catalog-context');
  const selection = document.getElementById('catalog-selection');
  const reset = document.querySelector('.catalog-reset');
  const empty = document.querySelector('.catalog-empty');
  let kind = 'all';
  let view = '';
  function readFilter() {return {kind, query:query.value, ...Object.fromEntries(Object.entries(selects).map(([key,input]) => [key,input.value]))};}
  function syncAvailableFields() {
    selects.family.disabled = kind === 'simulator' || kind === 'rendering' || kind === 'integration';
    selects.physics.disabled = kind === 'model' || kind === 'integration';
    if (selects.family.disabled) selects.family.value = 'all';
    if (selects.physics.disabled) selects.physics.value = 'all';
    if (kind !== 'all' && selects.role.value !== 'all' && !projects.some(project => project.kind === kind && project.role === selects.role.value)) selects.role.value = 'all';
    if ((kind === 'simulator' || kind === 'rendering') && selects.workflow.value !== 'execution') selects.workflow.value = 'all';
    if (kind === 'model' && selects.workflow.value === 'feedback') selects.workflow.value = 'all';
    if (kind === 'integration' && selects.workflow.value === 'fine_tuning') selects.workflow.value = 'all';
  }
  function setFilter(input) {
    kind = buttons.some(button => button.dataset.catalogKind === input.kind) ? input.kind : 'all';
    query.value = typeof input.query === 'string' ? input.query : '';
    Object.entries(selects).forEach(([key,select]) => {
      select.value = [...select.options].some(option => option.value === input[key]) ? input[key] : 'all';
    });
    syncAvailableFields();
  }
  function updateCatalog() {
    const filter = readFilter();
    const selected = api.selectProjects(projects, filter);
    const ids = new Set(selected.map(project => project.id));
    rows.forEach(row => {row.hidden = !ids.has(row.dataset.projectId);});
    buttons.forEach(button => button.setAttribute('aria-pressed', String(button.dataset.catalogKind === kind)));
    document.querySelectorAll('.project-tag').forEach(button => button.setAttribute('aria-pressed', String(filter[button.dataset.facet] === button.dataset.value)));
    const all = Object.entries(filter).every(([key,value]) => key === 'query' ? !value.trim() : value === 'all');
    if (all) {
      const totals = Object.fromEntries(['model','simulator','rendering','integration'].map(key => [key,projects.filter(project => project.kind === key).length]));
      count.textContent = projects.length + ' entries: ' + totals.model + ' models, ' + totals.simulator + ' simulators, ' + totals.rendering + ' renderer, ' + totals.integration + ' feedback examples';
    } else count.textContent = selected.length + ' of ' + projects.length + ' entries';
    selection.replaceChildren();
    const labels = {role:'Role',domain:'Domain',family:'Family',physics:'Method',workflow:'Workflow'};
    const addSelection = (label, value, tone) => {
      const chip = document.createElement('span'); chip.className = 'catalog-badge'; chip.dataset.tone = tone;
      chip.textContent = label + ': ' + value; selection.append(chip);
    };
    if (kind !== 'all') addSelection('Type', buttons.find(button => button.dataset.catalogKind === kind).textContent, ({simulator:'physics',integration:'feedback',rendering:'render',model:'domain'}[kind]));
    Object.entries(selects).forEach(([key,input]) => {if (input.value !== 'all') addSelection(labels[key], input.selectedOptions[0].textContent, key === 'role' ? ({policy:'policy',world_model:'world',physics_engine:'physics',renderer:'render',feedback_example:'feedback'}[input.value]) : key);});
    if (query.value.trim()) addSelection('Search', query.value.trim(), 'domain');
    selection.hidden = !selection.children.length;
    document.querySelector('.project-table').dataset.workflowFocus = filter.workflow;
    empty.hidden = selected.length !== 0;
    reset.disabled = all;
    const preset = Object.prototype.hasOwnProperty.call(presets, view) ? presets[view] : null;
    const matchesPreset = preset && Object.entries(api.defaults).every(([key,fallback]) => filter[key] === (preset.filters[key] ?? fallback));
    if (!matchesPreset) view = '';
    context.hidden = !matchesPreset;
    context.textContent = matchesPreset ? preset.label + ': ' + preset.description : '';
  }
  function writeLocation(mode = 'replace', hash) {
    const url = new URL(window.location.href);
    Object.entries(readFilter()).forEach(([key,value]) => {
      const name = key === 'query' ? 'q' : key;
      if (value === api.defaults[key] || (key === 'query' && !value.trim())) url.searchParams.delete(name);
      else url.searchParams.set(name,value);
    });
    if (view) url.searchParams.set('view',view); else url.searchParams.delete('view');
    if (hash) url.hash = hash;
    history[mode + 'State'](null,'',url);
  }
  function readLocation() {
    const params = new URLSearchParams(window.location.search);
    const filter = Object.fromEntries(Object.keys(api.defaults).map(key => [key,params.get(key === 'query' ? 'q' : key)]));
    setFilter(filter); view = params.get('view') || ''; updateCatalog();
  }
  function manualChange() {view = ''; syncAvailableFields(); updateCatalog(); writeLocation();}
  buttons.forEach(button => button.addEventListener('click', () => {
    kind = button.dataset.catalogKind; syncAvailableFields(); manualChange();
  }));
  Object.values(selects).forEach(input => input.addEventListener('change',manualChange));
  query.addEventListener('input',manualChange);
  document.querySelectorAll('.project-tag').forEach(button => button.addEventListener('click', () => {
    selects[button.dataset.facet].value = button.dataset.value; manualChange();
  }));
  reset.addEventListener('click', () => {setFilter(api.defaults); manualChange();});
  document.querySelectorAll('a[data-workflow-node]').forEach(link => link.addEventListener('click', event => {
    if (event.defaultPrevented || event.button !== 0 || event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
    const key = link.dataset.workflowNode;
    const preset = Object.prototype.hasOwnProperty.call(presets,key) ? presets[key] : null;
    if (!preset || preset.href) return;
    event.preventDefault();
    setFilter({...api.defaults,...preset.filters}); view = key; updateCatalog(); writeLocation('push','evidence');
    document.getElementById('evidence-title').focus({preventScroll:true});
    document.getElementById('evidence').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth',block:'start'});
  }));
  window.addEventListener('popstate',readLocation);
  controls.hidden = false; readLocation(); writeLocation();
}
if ('IntersectionObserver' in window) {
  const links = [...document.querySelectorAll('.contents a')];
  const sections = [...document.querySelectorAll('main > section[id]')];
  const observer = new IntersectionObserver(() => {
    const visible = sections.filter(section => section.getBoundingClientRect().top <= innerHeight * .3).at(-1);
    if (!visible) return;
    links.forEach(link => {if (link.hash === '#' + visible.id) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');});
  }, {rootMargin: '-5% 0px -68% 0px', threshold: 0});
  sections.forEach(section => observer.observe(section));
}
