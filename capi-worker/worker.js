// Cloudflare Worker: recibe los eventos de la tienda y los reenvía a la API de conversiones de Meta.
// Variables del Worker: META_TOKEN (secreto, token de la API de conversiones del píxel).
const PIXEL_ID = '1193091049946000';
const ORIGEN = 'https://wuiljosefp.github.io';
const PERMITIDOS = ['PageView', 'ViewContent', 'Contact', 'Lead', 'InitiateCheckout'];

export default {
  async fetch(req, env) {
    const cors = {'Access-Control-Allow-Origin': ORIGEN, 'Access-Control-Allow-Methods': 'POST', 'Access-Control-Allow-Headers': 'Content-Type'};
    if (req.method === 'OPTIONS') return new Response(null, {headers: cors});
    if (req.method !== 'POST') return new Response('ok', {headers: cors});
    const origen = req.headers.get('Origin') || '';
    if (origen && origen !== ORIGEN) return new Response('origen no permitido', {status: 403});

    let b;
    try { b = JSON.parse(await req.text()); } catch { return new Response('json', {status: 400, headers: cors}); }
    if (!PERMITIDOS.includes(b.event_name) || !b.event_id) return new Response('evento', {status: 400, headers: cors});
    if (!String(b.event_source_url || '').startsWith(ORIGEN + '/wfstore-web')) return new Response('url', {status: 400, headers: cors});

    const user_data = {
      client_ip_address: req.headers.get('CF-Connecting-IP') || undefined,
      client_user_agent: req.headers.get('User-Agent') || undefined,
      fbp: b.fbp || undefined,
      fbc: b.fbc || undefined,
    };
    const evento = {
      event_name: b.event_name,
      event_id: String(b.event_id).slice(0, 100),
      event_time: Math.floor(Date.now() / 1000),
      action_source: 'website',
      event_source_url: b.event_source_url,
      user_data,
      custom_data: b.custom_data && typeof b.custom_data === 'object' ? b.custom_data : {},
    };
    const r = await fetch(`https://graph.facebook.com/v21.0/${PIXEL_ID}/events?access_token=${encodeURIComponent(env.META_TOKEN)}`, {
      method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({data: [evento]}),
    });
    return new Response(r.ok ? 'ok' : 'error', {status: r.ok ? 200 : 502, headers: cors});
  },
};
