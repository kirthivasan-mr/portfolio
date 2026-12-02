(() => {
  'use strict';
  const doc = document;
  const one = (selector, scope = doc) => scope.querySelector(selector);
  const all = (selector, scope = doc) => Array.from(scope.querySelectorAll(selector));

  // Clean URLs on a server, local HTML files when opened directly from a folder.
  if (location.protocol === 'file:') {
    for (const link of all('a[href]')) {
      const href = link.getAttribute('href');
      if (href.startsWith('#')) continue;
      const target = new URL(link.href);
      if (target.protocol === 'file:' && target.pathname.endsWith('/')) {
        target.pathname += 'index.html';
        link.href = target.href;
      }
    }
  }
  const menu = one('.mobile-menu');
  const summary = one('summary', menu);
  function closeMenu() { menu.open = false; }
  menu.addEventListener('toggle', () => summary.setAttribute('aria-expanded', String(menu.open)));
  menu.addEventListener('click', event => { if (event.target.closest('nav a')) closeMenu(); });
  doc.addEventListener('pointerdown', event => {
    if (menu.open && !menu.contains(event.target)) closeMenu();
  });
  doc.addEventListener('keydown', event => {
    if (event.key === 'Escape' && menu.open) { closeMenu(); summary.focus(); }
    if (event.key === 'Tab' && menu.open) {
      const links = all('a', menu);
      if (event.shiftKey && doc.activeElement === summary) { event.preventDefault(); links.at(-1).focus(); }
      if (!event.shiftKey && doc.activeElement === links.at(-1)) { event.preventDefault(); summary.focus(); }
    }
  });
  matchMedia('(min-width:768px)').addEventListener('change', event => { if (event.matches) closeMenu(); });
  const openHash = () => {
    const target = doc.getElementById(location.hash.slice(1));
    if (target instanceof HTMLDetailsElement) target.open = true;
  };
  openHash();
  window.addEventListener('hashchange', openHash);

  // No third-party code or analytics requests until a visitor explicitly opts in.
  const dialog = one('#consent'), analytics = one('#analytics-choice');
  const key = 'kmr-privacy-v1';
  function readConsent() {
    try { return JSON.parse(localStorage.getItem(key) || 'null'); } catch { return null; }
  }
  function applyConsent(choices) {
    const source = one('meta[name="analytics-script"]')?.content;
    if (!source || !choices?.analytics || one('#optional-analytics')) return;
    const script = doc.createElement('script');
    script.id = 'optional-analytics'; script.src = source; script.defer = true;
    doc.head.append(script);
  }
  applyConsent(readConsent());
  one('.cookie-open').addEventListener('click', () => {
    analytics.checked = readConsent()?.analytics === true;
    dialog.showModal();
  });
  function saveChoice(allowed) {
    const choices = {necessary:true,analytics:allowed};
    try { localStorage.setItem(key, JSON.stringify(choices)); } catch {}
    dialog.close();
    if (!allowed && one('#optional-analytics')) location.reload();
    else applyConsent(choices);
  }
  one('#save-consent').addEventListener('click', () => saveChoice(analytics.checked));
  one('#necessary-only').addEventListener('click', () => saveChoice(false));

  const form = one('#contact-form');
  if (!form) return;
  form.noValidate = true;
  const status = one('#form-status'), send = one('button[type=submit]',form);
  const fields = ['name','topic','message','email'];
  function showErrors(errors) {
    let first;
    for (const key of fields) {
      const input = one('[name="'+key+'"]',form);
      const message = errors[key] || '';
      one('#error-'+key).textContent = message;
      if (message) {
        input.setAttribute('aria-invalid','true');
        first ||= input;
      } else input.removeAttribute('aria-invalid');
    }
    first?.focus();
  }
  function fallback(data, message) {
    const link = doc.createElement('a');
    const subject = one('input[name=topic]:checked',form)?.nextElementSibling.textContent || 'Portfolio enquiry';
    const payload = data.message + '\n\n' + data.name + '\n' + data.email;
    link.href = 'mailto:'+form.dataset.email+'?subject='+encodeURIComponent(subject)+'&body='+encodeURIComponent(payload);
    link.textContent = 'Open your draft in email';
    status.replaceChildren(doc.createTextNode(message+' '),link,doc.createTextNode(' or write to '+form.dataset.email+'.'));
    status.focus();
  }
  form.addEventListener('submit', async event => {
    event.preventDefault();
    if (send.disabled) return;
    const data = Object.fromEntries(new FormData(form));
    for (const k of fields) data[k] = String(data[k] || '').trim();
    const errors = {};
    if (!data.name || data.name.length>100) errors.name = 'Please enter a name of 1 to 100 characters.';
    if (!['collaboration','question','other'].includes(data.topic)) errors.topic = 'Choose a reason for writing.';
    if (data.message.length<2 || data.message.length>5000) errors.message = 'Write a message between 2 and 5,000 characters.';
    if (!one('[name=email]',form).validity.valid || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(data.email)) errors.email = 'Enter a complete email address.';
    showErrors(errors);
    status.replaceChildren();
    if (Object.keys(errors).length) return;
    if (location.protocol==='file:') { fallback(data,'Direct form delivery needs a server.'); return; }
    send.disabled = true;
    const controller = new AbortController();
    const timeout = setTimeout(() => controller.abort(), 20000);
    try {
      const response = await fetch(form.action,{method:'POST',headers:{'Content-Type':'application/json','Accept':'application/json'},body:JSON.stringify(data),signal:controller.signal});
      const result = response.headers.get('content-type')?.includes('application/json') ? await response.json() : {};
      if (response.ok && result.sent === true) {
        form.hidden = true; status.textContent = 'Thank you, '+data.name+'. Your message is on its way to my inbox. I’ll reply to the email address you shared.';status.focus();
      } else if (result.errors) showErrors(result.errors);
      else fallback(data,response.status===429 ? 'Please give the form a little time before trying again.' : 'The form couldn’t deliver your message.');
    } catch { fallback(data,'Delivery could not be confirmed. Your draft is still here.'); }
    finally { clearTimeout(timeout); send.disabled = false; }
  });
})();