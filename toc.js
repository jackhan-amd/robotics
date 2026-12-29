// Two-level section navigation shared by the homepage and reading notes.
'use strict';
(() => {
  const nav = document.querySelector('.contents');
  if (!nav) return;
  const groups = [...nav.querySelectorAll('.toc-group')];
  const toggleGroup = (group, open) => {
    const button = group.querySelector('.toc-toggle');
    const label = group.querySelector('.toc-line > a').textContent;
    button.setAttribute('aria-expanded', String(open));
    button.setAttribute('aria-label', (open ? 'Hide' : 'Show') + ' subsections: ' + label);
    document.getElementById(button.getAttribute('aria-controls')).hidden = !open;
  };
  groups.forEach(group => {
    const button = group.querySelector('.toc-toggle');
    button.hidden = false;
    toggleGroup(group, false);
    button.addEventListener('click', () => toggleGroup(group, button.getAttribute('aria-expanded') !== 'true'));
  });
  const links = [...nav.querySelectorAll('a[href^="#"]')];
  const byId = new Map(links.map(link => [decodeURIComponent(link.hash.slice(1)), link]));
  const targets = [...document.querySelectorAll('main section[id], main h3[id]')].filter(target => byId.has(target.id));
  let active = '';
  const markCurrent = id => {
    if (id === active) return;
    active = id;
    links.forEach(link => link.toggleAttribute('data-current', link === byId.get(id)));
    links.forEach(link => {if (link === byId.get(id)) link.setAttribute('aria-current','location'); else link.removeAttribute('aria-current');});
    groups.forEach(group => group.removeAttribute('data-current-section'));
    const group = byId.get(id)?.closest('.toc-group');
    if (group) {group.setAttribute('data-current-section',''); toggleGroup(group,true);}
  };
  const update = () => {
    const current = targets.filter(target => target.getBoundingClientRect().top <= Math.min(innerHeight * .3, 180)).at(-1);
    markCurrent(current?.id || '');
  };
  let scheduled = false;
  window.addEventListener('scroll', () => {
    if (scheduled) return;
    scheduled = true;
    requestAnimationFrame(() => {scheduled = false; update();});
  }, {passive:true});
  const followHash = () => {
    const id = decodeURIComponent(location.hash.slice(1));
    if (byId.has(id)) markCurrent(id); else update();
  };
  nav.addEventListener('click', event => {
    const link = event.target.closest('a[href^="#"]');
    if (link && !event.metaKey && !event.ctrlKey && !event.shiftKey && !event.altKey) {
      markCurrent(decodeURIComponent(link.hash.slice(1)));
      const target = document.getElementById(decodeURIComponent(link.hash.slice(1)));
      if (target) {target.tabIndex = -1; target.focus({preventScroll:true});}
    }
  });
  window.addEventListener('hashchange',followHash);
  window.addEventListener('resize',update);
  followHash();
})();
