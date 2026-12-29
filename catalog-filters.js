(function (root) {
  'use strict';
  const defaults = {kind:'all', role:'all', domain:'all', family:'all', physics:'all', workflow:'all', query:''};
  function matchesProject(project, input) {
    const filter = Object.assign({}, defaults, input);
    if (filter.kind !== 'all' && project.kind !== filter.kind) return false;
    if (filter.role !== 'all' && project.role !== filter.role) return false;
    if (filter.family !== 'all' && project.kind !== 'model') return false;
    for (const pair of [['domain','domains'],['family','families'],['physics','physics'],['workflow','workflows']]) {
      if (filter[pair[0]] !== 'all' && !(project[pair[1]] || []).includes(filter[pair[0]])) return false;
    }
    const haystack = (project.search || project.name).toLowerCase();
    return filter.query.trim().toLowerCase().split(/\s+/).filter(Boolean).every(token => haystack.includes(token));
  }
  function selectProjects(projects, filter) { return projects.filter(project => matchesProject(project, filter)); }
  const api = {defaults, matchesProject, selectProjects};
  if (typeof module !== 'undefined' && module.exports) module.exports = api;
  else root.PhysicalAICatalog = api;
})(typeof globalThis !== 'undefined' ? globalThis : this);
