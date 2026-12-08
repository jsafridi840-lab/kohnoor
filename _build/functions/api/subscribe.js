// POST /api/subscribe — road & season email updates (BUILD-PLAN §6E owned list).
// GET  /api/subscribe?unsub=TOKEN — one-click unsubscribe link for update emails.
// Accepts JSON (the page script) or a plain form post (no-JS fallback).
import { json, clean, ipHash, PLACES, noDB } from "../_lib.js";

const DDL = "CREATE TABLE IF NOT EXISTS subscribers (id INTEGER PRIMARY KEY AUTOINCREMENT, email TEXT NOT NULL UNIQUE, place TEXT, lang TEXT, status TEXT NOT NULL DEFAULT 'active', token TEXT NOT NULL, created INTEGER NOT NULL, ip_hash TEXT)";
const EMAIL = /^[^\s@<>"']{1,64}@[^\s@<>"']{1,190}\.[a-z]{2,24}$/i;
const page = (msg) => new Response(`<!doctype html><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>KohNoor</title><body style="font-family:system-ui;max-width:560px;margin:60px auto;padding:0 20px;color:#0E2433"><h1>KohNoor</h1><p>${msg}</p><p><a href="/">Back to the guide</a></p></body>`, { headers: { "content-type": "text/html; charset=utf-8" } });

export async function onRequestPost({ request, env }) {
  const isForm = !(request.headers.get("content-type") || "").includes("application/json");
  let b;
  try { b = isForm ? Object.fromEntries(await request.formData()) : await request.json(); } catch { return json({ ok: false, error: "Bad request" }, 400); }
  if (b.website) return isForm ? page("Thanks! You're on the list.") : json({ ok: true }); // honeypot
  if (!env.DB) return noDB();
  const email = clean(b.email, 254).toLowerCase();
  if (!EMAIL.test(email)) return json({ ok: false, error: "Please enter a valid email address." }, 400);
  const place = PLACES.has(clean(b.place, 40)) ? clean(b.place, 40) : null;
  const lang = b.lang === "ur" ? "ur" : "en";
  await env.DB.prepare(DDL).run();
  const h = await ipHash(request);
  const recent = await env.DB.prepare("SELECT COUNT(*) AS n FROM subscribers WHERE ip_hash = ?1 AND created > ?2").bind(h, Date.now() - 3600_000).first();
  if ((recent?.n || 0) >= 5) return json({ ok: false, error: "Too many sign-ups from here, please try again later." }, 429);
  const token = crypto.randomUUID();
  await env.DB.prepare("INSERT INTO subscribers (email, place, lang, status, token, created, ip_hash) VALUES (?1,?2,?3,'active',?4,?5,?6) ON CONFLICT(email) DO UPDATE SET status='active'")
    .bind(email, place, lang, token, Date.now(), h).run();
  return isForm ? page("Thanks! You're on the list for road and season updates.") : json({ ok: true });
}

export async function onRequestGet({ request, env }) {
  const t = clean(new URL(request.url).searchParams.get("unsub"), 64);
  if (!t || !env.DB) return page("This link is not valid.");
  await env.DB.prepare(DDL).run();
  const r = await env.DB.prepare("UPDATE subscribers SET status='unsubscribed' WHERE token = ?1").bind(t).run();
  return page(r.meta && r.meta.changes ? "You're unsubscribed. You won't get any more update emails." : "This link is not valid or was already used.");
}
