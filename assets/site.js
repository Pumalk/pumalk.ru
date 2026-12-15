'use strict';

const phonePattern = /^(?:\+7|8)\d{10}$/;
function isRussianPhone(value) {
  return typeof value === 'string' &&
    phonePattern.test(value.trim().replace(/[\s()-]/g, ''));
}

function portfolioLimits(width) {
  return width >= 1024 ? { initial: 3, step: 3 }
    : width >= 768 ? { initial: 2, step: 3 }
    : { initial: 2, step: 2 };
}

function initSite(doc, win) {
  const more = doc.querySelector('#more');
  const projects = [...doc.querySelectorAll('[data-project]')];
  const status = doc.querySelector('#project-status');
  let expanded = 0;
  function showProjects() {
    const { initial } = portfolioLimits(win.innerWidth);
    const count = Math.min(projects.length, initial + expanded);
    projects.forEach((card, index) => { card.hidden = index >= count; });
    if (more) more.hidden = count >= projects.length;
    return count;
  }
  if (more) {
    showProjects();
    win.addEventListener('resize', showProjects);
    more.addEventListener('click', () => {
      const firstNew = showProjects();
      expanded += portfolioLimits(win.innerWidth).step;
      const count = showProjects();
      if (status) status.textContent = 'Показано ' + count + ' из ' + projects.length + '.';
      if (firstNew < count) {
        const heading = projects[firstNew].querySelector('h3') ?? projects[firstNew];
        heading.tabIndex = -1;
        heading.focus({preventScroll:true});
        heading.scrollIntoView({block:'nearest'});
      }
    });
  }

  const key = 'pumalk:cookie-choice:v1';
  const panel = doc.querySelector('#cookie-panel');
  const reopen = doc.querySelector('[data-cookie-open]');
  if (panel && reopen) {
    let choice = null;
    try { choice = win.localStorage.getItem(key); } catch {}
    reopen.hidden = false;
    panel.hidden = choice === 'accepted' || choice === 'rejected';
    reopen.addEventListener('click', () => {
      panel.hidden = false;
      panel.querySelector('h2').focus();
    });
    panel.querySelectorAll('[data-cookie]').forEach(button => {
      button.addEventListener('click', () => {
        choice = button.dataset.cookie;
        try { win.localStorage.setItem(key, choice); } catch {}
        panel.hidden = true;
        reopen.focus({preventScroll:true});
      });
    });
  }

  const form = doc.querySelector('#project-form');
  const type = doc.querySelector('#project-type');
  const other = doc.querySelector('#other-project');
  if (form) form.addEventListener('submit', event => event.preventDefault());
  if (type && other) {
    const sync = () => {
      const enabled = type.value === 'other';
      other.hidden = !enabled;
      const input = other.querySelector('input');
      input.disabled = !enabled;
      input.required = enabled;
    };
    type.addEventListener('change', sync);
    sync();
  }
}

if (typeof document !== 'undefined') initSite(document, window);
if (typeof module !== 'undefined') module.exports = { portfolioLimits, isRussianPhone };
