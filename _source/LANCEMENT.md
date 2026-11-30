# Mise en ligne sur Cloudflare Pages : check-list

Le dépôt GitHub sert deux choses à la fois :
- **la maquette** (GitHub Pages) : les fichiers à la racine, bloqués pour Google ;
- **le vrai site** (Cloudflare Pages) : Cloudflare le reconstruit lui-même à partir du dossier `_source`,
  en mode production (indexable, mêmes URL que le site Wix, vraies redirections 301).

## 1. Créer le projet Cloudflare (une seule fois, gratuit)

1. Créer un compte sur dash.cloudflare.com.
2. Workers & Pages > Create > Pages > **Connect to Git** > choisir le dépôt `O-D-3D`.
3. Réglages de build :
   - Framework preset : **None**
   - Build command : `cd _source && python3 build.py --prod`
   - Build output directory : `_source/dist`
   - Variable d'environnement : `PYTHON_VERSION` = `3.12`
4. Save and Deploy. Le site est en ligne sur `od3d-xxx.pages.dev` (adresse de test).

Ensuite, chaque commit + push dans GitHub Desktop met à jour la maquette ET le site Cloudflare.

## 2. Ce que fait le mode production (`build.py --prod`)

- retire le « noindex » et le badge « Maquette », ouvre `robots.txt` (Google + robots IA) ;
- garde exactement les URL du site Wix, sans barre finale : `od3d.be/services/impression-3d-sls` ;
- écrit `_redirects` : ~1 100 redirections 301 (anciennes URL Wix, variantes avec barre finale,
  URL accentuées encodées) — limite Cloudflare : 2 000 ;
- écrit `_headers` (cache des images 7 jours, en-têtes de sécurité).

## 3. Phase de test sur un sous-domaine (facultatif)

Cloudflare > projet > Custom domains > ajouter `nouveau.od3d.be`, puis ajouter chez Wix
(Domaines > od3d.be > Enregistrements DNS) le CNAME indiqué par Cloudflare.
od3d.be reste sur Wix pendant ce temps.
⚠️ Le site de production est indexable : tant que c'est un test, ne pas diffuser l'adresse
et supprimer le sous-domaine au moment de la bascule (la balise canonical pointe déjà vers www.od3d.be).

## 4. Le jour de la bascule

1. Mentions légales : remplacer l'hébergeur « Wix.com Ltd. » par Cloudflare (adresse à vérifier
   sur cloudflare.com au moment de la bascule) — obligation légale.
2. Cloudflare > Custom domains : ajouter `www.od3d.be` et `od3d.be` (redirection od3d.be -> www).
3. **Robots IA** : à l'ajout du domaine, Cloudflare demande s'il faut bloquer les robots IA.
   Choisir **Autoriser**, puis vérifier Security > Bots / AI Crawl Control : « Block AI bots » désactivé.
   Sinon ChatGPT, Claude, Perplexity ne peuvent plus lire le site (le blocage passe avant robots.txt).
4. Faire pointer le domaine vers Cloudflare (DNS chez Wix ou transfert des serveurs DNS),
   en suivant les instructions affichées par Cloudflare.
5. Garder le forfait Wix quelques semaines : retour arrière possible en remettant les DNS.
6. Formulaire : passer `MAIL_FROM` à `Site O&D <site@od3d.be>` une fois od3d.be vérifié chez Resend
   (voir section 5), puis faire un envoi test depuis www.od3d.be/contact.
7. Search Console : vérifier la propriété, envoyer `sitemap.xml`, inspecter 5–10 anciennes URL
   pour confirmer la 301.
8. Comparer clics / positions à J+14 et J+42 (Search Console > Performances).

## 5. Formulaire de contact / devis

Le formulaire envoie vers `/api/devis` (fichier `functions/api/devis.js`, à la racine du dépôt),
qui transmet la demande par e-mail via Resend (gratuit : 3 000 e-mails/mois, 100/jour),
avec le fichier 3D en pièce jointe (jusqu'à 15 Mo), « Répondre » = e-mail du client.

1. Créer un compte sur resend.com avec l'adresse qui doit recevoir les demandes.
2. Resend > API Keys > Create API key (Sending access).
3. Cloudflare > projet od3d > Settings > Variables and Secrets (Production) :
   - `RESEND_API_KEY` (type **Secret**) = la clé Resend ;
   - `DEVIS_TO` = l'adresse qui reçoit les demandes (la même que le compte Resend tant que le domaine
     n'est pas vérifié ; plusieurs adresses séparées par des virgules ensuite).
4. Deployments > Retry deployment, puis tester le formulaire sur od3d.pages.dev/contact.
5. Plus tard : Resend > Domains > ajouter od3d.be, copier les enregistrements DNS (chez Wix ou Cloudflare),
   puis ajouter `MAIL_FROM` = `Site O&D <site@od3d.be>`.

Fichiers clés : `geo.py` (données structurées, llms.txt, sitemap, redirections), `cfprod.py`
(URL sans barre + `_redirects` Cloudflare), `content/seo.json`, `i18n/slugs_*.json`,
`content/redirects.json` (anciennes URL).
