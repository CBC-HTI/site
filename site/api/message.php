<?php
// Contact page form -> e-mail to CBC. The topic picks the address (from config.php, never from the form).
require __DIR__ . '/_lib.php';

guard_request(64 * 1024);
if (is_bot()) out(['ok' => true]);

$labels = [['prenom', 'Prénom'], ['nom', 'Nom'], ['courriel', 'Courriel'], ['telephone', 'Téléphone'], ['sujet', 'Sujet'], ['message', 'Message']];
$topics = ['general' => 'Information générale', 'marketing' => 'Marketing et communication', 'rh' => 'Ressources humaines'];

$v = [];
foreach ($labels as [$k]) $v[$k] = clean($_POST[$k] ?? '', $k === 'message' ? 5000 : 200);
$topic = isset($topics[$v['sujet']]) ? $v['sujet'] : 'general';
$v['sujet'] = $topics[$topic];

foreach (['prenom', 'nom', 'courriel', 'message'] as $k)
    if ($v[$k] === '') out(['ok' => false, 'error' => 'Merci de remplir tous les champs marqués *.'], 400);
if (!valid_email($v['courriel'])) out(['ok' => false, 'error' => 'Adresse courriel invalide.'], 400);

$c = cfg();
$pick = function (array $keys) use ($c): string {
    foreach ($keys as $k) if (!empty($c[$k])) return $c[$k];
    return '';
};
if ($topic === 'marketing') $to = $pick(['MARKETING_TO', 'CONTACT_TO', 'TO_EMAIL']);
elseif ($topic === 'rh') $to = $pick(['HR_TO', 'TO_EMAIL']);
else $to = $pick(['CONTACT_TO', 'TO_EMAIL']);
$to = list_emails($to);

if (!$to || empty($c['FROM_EMAIL']) || empty($c['TURNSTILE_SECRET']))
    out(['ok' => false, 'error' => "L'envoi en ligne n'est pas encore activé. Écrivez-nous à info@cbc.ht ou appelez le +509 3702-1701."], 503);
if (!human_ok()) out(['ok' => false, 'error' => 'La vérification anti-robot a échoué. Rechargez la page et réessayez.'], 400);

$html = '<div style="font-family:Arial,sans-serif;font-size:15px;color:#013462">'
    . '<h2 style="margin:0 0 6px">Nouveau message du site</h2>'
    . '<p style="margin:0 0 16px;color:#555">Reçu depuis la page « Contactez-nous » du site CBC. Répondez directement à ce courriel pour écrire à la personne.</p>'
    . '<table style="border-collapse:collapse">' . rows_html($labels, $v) . '</table></div>';

$ok = send_mail($to, $v['courriel'], "Message du site ({$v['sujet']}) : {$v['prenom']} {$v['nom']}", $html);
if (!$ok) out(['ok' => false, 'error' => "L'envoi n'a pas fonctionné. Réessayez plus tard ou écrivez à info@cbc.ht."], 502);
out(['ok' => true]);
