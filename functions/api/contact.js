// ETouch Web Studio — contact form handler (Cloudflare Pages Function)
// POST /api/contact
//
// The Pages app owns the form UI and validation; the actual send happens in
// the `etouch-mailer` Worker, reached over a **service binding**. Pages
// Functions cannot hold the `send_email` binding, and the Cloudflare REST
// send endpoint is not free on the Workers Free plan — so Worker + service
// binding is the path that keeps this form on the free tier.
//
// If MAILER is not bound yet, the enquiry is still validated and logged so a
// visitor never sees a broken page.

const EMAIL_RE = /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/;

export async function onRequestPost(context) {
  const { request, env } = context;

  let body;
  try {
    body = await request.json();
  } catch {
    return json({ ok: false, error: 'Could not read the form data.' }, 400);
  }

  const name = String(body.name || '').trim().slice(0, 120);
  const email = String(body.email || '').trim().slice(0, 160);
  const phone = String(body.phone || '').trim().slice(0, 40);
  const service = String(body.service || '').trim().slice(0, 80);
  const message = String(body.message || '').trim().slice(0, 4000);

  if (!name) return json({ ok: false, error: 'Please add your name.' }, 400);
  if (!EMAIL_RE.test(email)) return json({ ok: false, error: 'That email address does not look right.' }, 400);
  if (message.length < 10) return json({ ok: false, error: 'Please tell us a little more about the project.' }, 400);

  // Honeypot — bots fill every field they find; humans never see this one.
  if (String(body.website || '').trim()) {
    return json({ ok: true, message: 'Thanks — we have your details and will reply within one business day.' });
  }

  const enquiry = {
    name,
    email,
    phone,
    service,
    message,
    received_at: new Date().toISOString(),
    user_agent: request.headers.get('user-agent') || null,
  };

  // Service binding to the mail Worker.
  if (env.MAILER) {
    try {
      const res = await env.MAILER.fetch('https://mailer.internal/send', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(enquiry),
      });
      const out = await res.json().catch(() => null);
      if (res.ok && out && out.ok) {
        return json({ ok: true, message: out.message || 'Thanks — we have your details and will reply within one business day.' });
      }
      return json({ ok: false, error: (out && out.error) || 'Could not send the message. Please email us directly.' }, 502);
    } catch (err) {
      console.error('MAILER_BINDING_FAILED', err && err.message ? err.message : err);
      return json({ ok: false, error: 'Could not send the message. Please email us directly.' }, 502);
    }
  }

  // No binding yet — log it so nothing is lost, and acknowledge the visitor.
  console.log('ENQUIRY (no mailer bound)', JSON.stringify(enquiry));

  return json({
    ok: true,
    message: 'Thanks — we have your details and will reply within one business day.',
  });
}

export async function onRequestOptions() {
  return new Response(null, {
    status: 204,
    headers: {
      'Access-Control-Allow-Origin': '*',
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
    },
  });
}

function json(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'Access-Control-Allow-Origin': '*',
    },
  });
}
