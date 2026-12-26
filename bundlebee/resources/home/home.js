// Some of the services may not be deployed: tell the ones that do not answer (the ingress answers 5xx)
const answers = url => fetch(url, { method: 'HEAD', redirect: 'manual' }).then(r => r.status < 500, () => false);
document.querySelectorAll('[data-check]').forEach(async e => e.classList.toggle('stopped', !await answers(e.dataset.check)));
fetch('/aide/', { method: 'HEAD' }).then(r => { document.getElementById('doc').hidden = !r.ok; }, () => {});
