'use strict';
const stageContent = {
  simulate: {status:'Measured GPU workloads', title:'Start with a supplied scene.', body:'Run a pinned example, confirm its GPU backend and numerical checks, then scale the environment count. The simulator series covers rigid bodies, particles, fluids and a separate Gaussian renderer.', repo:'robotics-simulators', action:'Open simulator recipes'},
  adapt: {status:'Reviewed inference, serving and adaptation smokes', title:'Start from a released checkpoint.', body:'Exercise native inputs and outputs, send a real serving request, then run a bounded fine-tuning path. Sixteen robot and driving models have reviewed checks. Three optimizer updates establish execution and reload behavior; convergence and task quality need longer evaluation.', repo:'robotics-policies', action:'Open policy recipes'},
  predict: {status:'Standalone inference and resident-model benchmarks', title:'Generate a possible future.', body:'Vista predicts driving frames, Cosmos generates native multiview video and MILE imagines BEV/action states. Six MI300X timing profiles keep their native output units and timing boundaries. World-model fine-tuning remains a next experiment.', repo:'robotics-worldmodels', action:'Open world-model recipes'},
  evaluate: {status:'Reviewed bounded feedback smokes', title:'Feed the next state back into the policy.', body:'OpenVLA/LIBERO and pi0.5/LIBERO verify fresh observation/action feedback. The policy runs on GPU; these LIBERO physics and rendering paths run on CPU. MILE checks native actor/RSSM latent feedback on GPU. Task-success rates and feedback throughput were not measured.', repo:'robotics-evaluation', action:'Open feedback recipes'}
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
const filters = document.querySelector('.filters');
const filterButtons = [...filters.querySelectorAll('button')];
const rows = [...document.querySelectorAll('.policy-table tbody tr')];
const count = document.querySelector('.filter-count');
filters.hidden = false; count.hidden = false;
function filterModels(button) {
  rows.forEach(row => {row.hidden = button.dataset.domain !== 'all' && row.dataset.domain !== button.dataset.domain;});
  filterButtons.forEach(item => item.setAttribute('aria-pressed', String(item === button)));
  count.textContent = rows.filter(row => !row.hidden).length + ' reviewed models shown';
}
filterButtons.forEach(button => button.addEventListener('click', () => filterModels(button)));
filterModels(filterButtons[0]);
if ('IntersectionObserver' in window) {
  const links = [...document.querySelectorAll('.contents a')];
  const observer = new IntersectionObserver(entries => {
    const visible = entries.filter(entry => entry.isIntersecting).sort((a,b) => a.boundingClientRect.top - b.boundingClientRect.top)[0];
    if (!visible) return;
    links.forEach(link => {if (link.hash === '#' + visible.target.id) link.setAttribute('aria-current', 'location'); else link.removeAttribute('aria-current');});
  }, {rootMargin: '-5% 0px -68% 0px', threshold: 0});
  document.querySelectorAll('main > section[id]').forEach(section => observer.observe(section));
}
