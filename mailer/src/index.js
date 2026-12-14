/**
 * ETouch Web Studio — outbound mail Worker
 *
 * Pages Functions cannot hold the `send_email` binding, so the Pages contact
 * form calls this Worker over a service binding. The Worker owns the binding
 * and the allowed destination.
 *
 * FREE-TIER RULE: Cloudflare Email Sending on the Workers Free plan may only
 * send to destination addresses that are VERIFIED in the Cloudflare account.
 * `allowed_destination_addresses` is therefore pinned to the studio inbox —
 * the form only ever mails one address, so it stays free and quota-exempt.
 * To mail customers as well, that account needs Workers Paid ($5/mo); this
 * Worker does not change that rule, it just keeps the form on the free path.
 */

export default {
  /**
   * POST body: { name, email, phone, service, message }
   * Always returns { ok: true } on success so the form shows a thank-you.
   */
  async fetch(request, env) {
    if (request.method !== 'POST') {
      return json({ ok: false, error: 'Method not allowed.' }, 405);
    }

    let body;
    try {
      body = await request.json();
    } catch {
      return json({ ok: false, error: 'Could not read the form data.' }, 400);
    }

    const name = str(body.name).slice(0, 120);
    const email = str(body.email).slice(0, 160);
    const phone = str(body.phone).slice(0, 40);
    const service = str(body.service).slice(0, 80);
    const message = str(body.message).slice(0, 4000);

    if (!name || !email || message.length < 10) {
      return json({ ok: false, error: 'Name, email and project details are required.' }, 400);
    }

    const to = env.MAIL_TO;
    if (!to) {
      return json({ ok: false, error: 'Mail is not configured yet.' }, 500);
    }

    const from = env.MAIL_FROM || 'info@etouchwebstudio.com';

    try {
      await env.EMAIL.send({
        // `from` takes a plain string or { email, name } — there is no Address
        // class on the send_email binding.
        from: { email: from, name: 'ETouch Web Studio' },
        to,
        subject: `New enquiry — ${service || 'General'} — ${name}`,
        replyTo: email,
        html: renderEmail({ name, email, phone, service, message }),
        text: textEmail({ name, email, phone, service, message }),
      });
    } catch (err) {
      // Keep the real reason server-side; return something safe to the browser.
      console.error('MAIL_SEND_FAILED', err && err.message ? err.message : err);
      return json({ ok: false, error: 'Could not send the message. Please email us directly.' }, 502);
    }

    console.log('ENQUIRY_SENT', JSON.stringify({ name, email, service, at: new Date().toISOString() }));
    return json({ ok: true, message: 'Thanks — we have your details and will reply within one business day.' });
  },
};

function str(v) {
  return typeof v === 'string' ? v.trim() : '';
}

function renderEmail({ name, email, phone, service, message }) {
  const row = (label, value) =>
    value
      ? `<tr><td style="padding:8px 16px 8px 0;color:#6b7280;font-size:14px;white-space:nowrap;vertical-align:top;">${label}</td>
           <td style="padding:8px 0;color:#111827;font-size:14px;">${escapeHtml(value)}</td></tr>`
      : '';

  return `<!DOCTYPE html>
<html><body style="margin:0;padding:0;background:#f4f4f5;font-family:-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,sans-serif;">
  <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="background:#f4f4f5;padding:24px 12px;">
    <tr><td align="center">
      <table role="presentation" width="100%" cellpadding="0" cellspacing="0" style="max-width:560px;background:#ffffff;border-radius:16px;overflow:hidden;border:1px solid #e4e4e7;">
        <tr><td style="background:#0f1f3d;padding:24px 28px;">
          <div style="color:#ffffff;font-size:19px;font-weight:600;letter-spacing:-0.01em;">ETouch Web Studio</div>
          <div style="color:#93a4c4;font-size:13px;margin-top:4px;">New website enquiry</div>
        </td></tr>
        <tr><td style="padding:28px;">
          <table role="presentation" width="100%" cellpadding="0" cellspacing="0">
            ${row('Name', name)}
            ${row('Email', email)}
            ${row('Phone', phone)}
            ${row('Service', service)}
          </table>
          <div style="margin-top:20px;padding:16px;background:#fafafa;border:1px solid #e4e4e7;border-radius:12px;">
            <div style="color:#6b7280;font-size:12px;letter-spacing:0.1em;text-transform:uppercase;margin-bottom:8px;">Project details</div>
            <div style="color:#111827;font-size:15px;line-height:1.6;white-space:pre-wrap;">${escapeHtml(message)}</div>
          </div>
          <div style="margin-top:22px;padding-top:18px;border-top:1px solid #e4e4e7;color:#6b7280;font-size:13px;">
            Reply to this email to reach ${escapeHtml(name)} directly.
          </div>
        </td></tr>
      </table>
    </td></tr>
  </table>
</body></html>`;
}

function textEmail({ name, email, phone, service, message }) {
  const lines = [
    'New website enquiry — ETouch Web Studio',
    '',
    `Name:    ${name}`,
    `Email:   ${email}`,
  ];
  if (phone) lines.push(`Phone:   ${phone}`);
  if (service) lines.push(`Service: ${service}`);
  lines.push('', 'Project details:', message, '', `Reply to this email to reach ${name}.`);
  return lines.join('\n');
}

function escapeHtml(s) {
  return String(s)
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;');
}

function json(payload, status = 200) {
  return new Response(JSON.stringify(payload), {
    status,
    headers: { 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'no-store' },
  });
}
