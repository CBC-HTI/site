# Site internet CBC (Caribbean Bottling Company)

Site statique (HTML, CSS, JS) en français, anglais (`/en/`) et kreyòl (`/ht/`), hébergé sur un serveur Apache avec PHP (HostGator).
Réalisé par YGB Studios.

## Contenu

- `site/` : le site, à publier tel quel à la racine du domaine (www.cbc.ht).
- `site/.htaccess` : redirections des anciennes adresses cbc.ht, https, en-têtes de sécurité, cache.
- `site/api/` : les deux formulaires (PHP).
  - `contact.php` : page Contact. Le sujet choisi envoie vers info@, marketing@ ou ressourceshumaines@.
  - `candidature.php` : page Offre d'emploi, avec CV et lettre en pièces jointes (PDF ou Word, 5 Mo max).
  - Rien n'est enregistré sur le serveur : les messages partent par courriel.

## Mise en ligne

1. Publier le contenu de `site/` sur le serveur.
2. Copier `site/api/config.example.php` en `site/api/config.php` sur le serveur et le remplir
   (adresses, expéditeur, clé secrète Turnstile, clé Resend optionnelle). Ce fichier n'est pas dans Git.
3. Turnstile (anti-robot) : le domaine du site doit être autorisé sur le widget Cloudflare Turnstile.
4. Tester les deux formulaires.

Les copies de test dont l'adresse commence par `staging.` ne sont pas indexées par Google.

## Mises à jour

Les modifications sont faites par YGB Studios puis poussées sur la branche `main`.
