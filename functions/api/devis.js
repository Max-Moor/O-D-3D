// Formulaire de contact / devis : reçoit la demande et l'envoie par e-mail (Resend).
// Variables à définir dans Cloudflare Pages > Settings > Variables and Secrets :
//   RESEND_API_KEY  (secret)  clé API Resend
//   DEVIS_TO                  adresse qui reçoit les demandes
//   MAIL_FROM       (option)  expéditeur, ex. "Site O&D <site@od3d.be>" une fois le domaine vérifié

const MAX_FILE = 15 * 1024 * 1024; // 15 Mo par pièce jointe
const MAX_TOTAL = 25 * 1024 * 1024; // 25 Mo au total (limite d'envoi de l'e-mail)

const esc = (s) => String(s ?? "").replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

function b64(buf) {
  const bytes = new Uint8Array(buf);
  let bin = "";
  for (let i = 0; i < bytes.length; i += 0x8000) bin += String.fromCharCode(...bytes.subarray(i, i + 0x8000));
  return btoa(bin);
}

function page(status, title, text) {
  return new Response(
    `<!doctype html><html lang="fr"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>${title}</title>` +
      `<body style="font-family:system-ui,sans-serif;max-width:560px;margin:80px auto;padding:0 20px;line-height:1.5"><h1>${title}</h1><p>${text}</p><p><a href="/contact">← Retour au formulaire</a></p></body></html>`,
    { status, headers: { "content-type": "text/html; charset=utf-8" } }
  );
}

export async function onRequestPost({ request, env }) {
  let f;
  try { f = await request.formData(); } catch { return page(400, "Demande invalide", "Le formulaire n'a pas pu être lu."); }

  const ref = request.headers.get("referer") || "";
  const wantsJson = (request.headers.get("accept") || "").includes("application/json");
  const quiz = f.get("source") === "quiz";
  const ok = () => wantsJson ? Response.json({ ok: true }) : Response.redirect(thanks, 303);
  const fail = (status, title, text) => wantsJson ? Response.json({ ok: false, error: title }, { status }) : page(status, title, text);
  const lang = (new URL(ref || request.url).pathname.match(/^\/(en|nl|de)\//) || [])[1];
  const thanks = new URL(lang ? `/${lang}/merci` : "/merci", request.url);

  // Refuse les envois depuis un autre site (formulaire copié ailleurs, robots)
  const origin = request.headers.get("origin");
  if (origin && new URL(origin).host !== new URL(request.url).host) return fail(403, "Demande refusée", "Envoyez votre demande depuis od3d.be.");

  // Pot de miel anti-robots : on fait semblant d'avoir reçu
  if ((f.get("bot") || "").trim()) return ok();

  const nom = (f.get("nom") || "").trim();
  const email = (f.get("email") || "").trim();
  const message = (f.get("message") || "").trim();
  const tel = (f.get("tel") || "").trim();
  if (!nom || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email) || !message || tel.replace(/\D/g, "").length < 8)
    return fail(400, "Champs manquants", "Merci d'indiquer votre nom, une adresse e-mail valide, un numéro de téléphone et votre demande.");

  if (!env.RESEND_API_KEY || !env.DEVIS_TO)
    return fail(500, "Envoi impossible", "Le formulaire n'est pas encore configuré. Appelez-nous au 0471 68 66 53.");

  const rows = [
    ["Nom", nom], ["Prénom", f.get("prenom")], ["Société", f.get("societe")], ["E-mail", email], ["Téléphone", f.get("tel")],
    ["Adresse", [f.get("adresse"), [f.get("cp"), f.get("ville")].filter(Boolean).join(" ")].filter(Boolean).join(", ")],
    ["Technologie", f.getAll("techno").join(", ")], ["Quantité", f.get("quantite")], ["Délai", f.get("delai")],
    ["Page", ref],
  ];
  if (quiz) rows.unshift(
    ["Source", "Quiz technologie (lead à rappeler)"],
    ["Recommandation", [f.get("quiz_tech"), f.get("quiz_material"), f.get("quiz_score")].filter(Boolean).join(" · ")]
  );

  const attachments = [];
  const notes = [];
  let total = 0;
  for (const key of ["fichier", "fichier2"]) {
    const file = f.get(key);
    if (!file || typeof file !== "object" || !file.size) continue;
    if (file.size <= MAX_FILE && total + file.size <= MAX_TOTAL) {
      attachments.push({ filename: file.name || key, content: b64(await file.arrayBuffer()) });
      total += file.size;
    } else notes.push(`Fichier trop lourd pour être joint (${file.name}, ${(file.size / 1048576).toFixed(1)} Mo) : demandez-le au client.`);
  }
  const fileNote = notes.join(" ");

  const html =
    `<h2>Nouvelle demande depuis od3d.be</h2><table cellpadding="6" style="border-collapse:collapse">` +
    rows.filter(([, v]) => v).map(([k, v]) => `<tr><td style="color:#666">${k}</td><td><b>${esc(v)}</b></td></tr>`).join("") +
    `</table><h3>Demande</h3><p style="white-space:pre-wrap">${esc(message)}</p>` +
    (quiz && f.get("quiz_answers") ? `<h3>Réponses au quiz</h3><p style="white-space:pre-wrap">${esc(f.get("quiz_answers"))}</p>` : "") +
    (fileNote ? `<p style="color:#b00">${esc(fileNote)}</p>` : "");

  const r = await fetch("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: `Bearer ${env.RESEND_API_KEY}`, "Content-Type": "application/json" },
    body: JSON.stringify({
      from: env.MAIL_FROM || "Site O&D <onboarding@resend.dev>",
      to: env.DEVIS_TO.split(",").map((s) => s.trim()),
      reply_to: email,
      subject: `${quiz ? "Lead quiz à rappeler" : "Demande de devis"} : ${[f.get("prenom"), nom].filter(Boolean).join(" ")}${f.get("societe") ? " (" + f.get("societe") + ")" : ""}${tel ? " · " + tel : ""}`,
      html,
      attachments,
    }),
  });

  if (!r.ok) {
    console.log("Resend error", r.status, await r.text());
    return fail(502, "Envoi impossible", "Votre demande n'a pas pu être envoyée. Appelez-nous au 0471 68 66 53 ou réessayez dans quelques minutes.");
  }
  return ok();
}

export const onRequestGet = ({ request }) => Response.redirect(new URL("/contact", request.url), 302);
