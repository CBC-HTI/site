<?php
// Copy this file to config.php (same folder) on the server and fill it in.
// config.php is NOT in Git: it holds the secret keys.
return [
    // Sender. With mail() it must be an address of the site's own domain.
    'FROM_EMAIL'       => 'CBC <noreply@cbc.ht>',

    // Where the forms go
    'TO_EMAIL'         => 'ressourceshumaines@cbc.ht', // default
    'CONTACT_TO'       => 'info@cbc.ht',               // contact form, topic "Information générale"
    'MARKETING_TO'     => 'marketing@cbc.ht',          // contact form, topic "Marketing et communication"
    'HR_TO'            => 'ressourceshumaines@cbc.ht', // contact form "Ressources humaines" + job applications

    // Cloudflare Turnstile secret key (anti-robot). Without it the forms do not send.
    'TURNSTILE_SECRET' => '',

    // Optional: Resend API key. Empty = the server's own mail() is used.
    'RESEND_API_KEY'   => '',
];
