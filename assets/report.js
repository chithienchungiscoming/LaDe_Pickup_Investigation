/* Optional public Power BI embed; no authentication tokens are used. */
(() => {
  const cfg = window.LADE_CONFIG || {};
  let report;
  try {
    const url = new URL(cfg.powerBiEmbedUrl);
    if (url.protocol === 'https:' && url.hostname === 'app.powerbi.com' &&
        !url.port && url.pathname === '/view' && url.searchParams.get('r')?.trim() && !url.username && !url.password) report = url.href;
  } catch (_) { /* Keep the honest download fallback. */ }
  if (report) {
    document.getElementById('report-fallback').hidden = true;
    document.getElementById('embed-controls').hidden = false;
    document.getElementById('embed-links').hidden = false;
    document.getElementById('open-report').href = report;
    document.getElementById('load-report').addEventListener('click', () => {
      const frame = document.createElement('iframe');
      frame.title = 'LaDe pickup investigation — interactive Power BI report';
      frame.className = 'report-frame';
      frame.src = report;
      frame.allowFullscreen = true;
      document.getElementById('report-host').replaceChildren(frame);
      document.getElementById('embed-controls').hidden = true;
      frame.focus();
    });
  }
  let repo = cfg.repositoryUrl;
  if (!repo && location.hostname.endsWith('.github.io')) {
    const owner = location.hostname.split('.')[0];
    const name = location.pathname.split('/').filter(Boolean)[0];
    repo = `https://github.com/${owner}/${name && name !== 'dashboard' ? name : owner + '.github.io'}`;
  }
  try {
    const url = new URL(repo);
    if (url.protocol === 'https:' && url.hostname === 'github.com' && !url.port && !url.username && !url.password) {
      document.querySelectorAll('.repository-link').forEach(a => { a.href = url.href; });
    }
  } catch (_) { /* Relative documentation remains accessible. */ }
})();
