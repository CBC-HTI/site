<?php
// Job application form -> e-mail to HR with the CV (and cover letter) attached. Nothing is stored on the server.
require __DIR__ . '/_lib.php';

guard_request(12 * 1024 * 1024);
if (stripos($_SERVER['CONTENT_TYPE'] ?? '', 'multipart/form-data') === false) out(['ok' => false, 'error' => 'Formulaire invalide.'], 400);
if (is_bot()) out(['ok' => true]);

$labels = [
    ['prenom', 'Prénom'], ['nom', 'Nom'], ['courriel', 'Courriel'], ['telephone', 'Numéro de contact'],
    ['adresse', 'Adresse'], ['ville', 'Ville'], ['region', 'État / Province / Région'], ['code_postal', 'Code postal'], ['pays', 'Pays'],
    ['domaine', "Domaine d'études"], ['date_debut', 'Date de début disponible'], ['situation', "Situation d'emploi actuelle"],
    ['infos', 'Informations complémentaires'],
];
$v = [];
foreach ($labels as [$k]) $v[$k] = clean($_POST[$k] ?? '', $k === 'infos' ? 5000 : 300);
foreach (['prenom', 'nom', 'courriel', 'telephone', 'domaine', 'situation'] as $k)
    if ($v[$k] === '') out(['ok' => false, 'error' => 'Merci de remplir tous les champs marqués *.'], 400);
if (!valid_email($v['courriel'])) out(['ok' => false, 'error' => 'Adresse courriel invalide.'], 400);

// Check what each file really is, not only its name
function real_type(string $head, string $ext): bool {
    if ($ext === 'pdf') return strncmp($head, '%PDF', 4) === 0;
    if ($ext === 'docx') return strncmp($head, "PK\x03\x04", 4) === 0;
    if ($ext === 'doc') return strncmp($head, "\xD0\xCF\x11\xE0", 4) === 0;
    return false;
}

$attachments = [];
$ascii = function_exists('iconv') ? (string) @iconv('UTF-8', 'ASCII//TRANSLIT//IGNORE', "{$v['prenom']}-{$v['nom']}") : "{$v['prenom']}-{$v['nom']}";
$who = substr(preg_replace('/[^A-Za-z0-9-]+/', '', $ascii), 0, 60) ?: 'candidat';
foreach ([['cv', 'CV', true], ['lettre', 'Lettre de motivation', false]] as [$key, $label, $required]) {
    $f = $_FILES[$key] ?? null;
    if (!$f || ($f['error'] ?? UPLOAD_ERR_NO_FILE) === UPLOAD_ERR_NO_FILE || empty($f['size'])) {
        if ($required) out(['ok' => false, 'error' => 'Merci de joindre votre CV.'], 400);
        continue;
    }
    if ($f['error'] !== UPLOAD_ERR_OK || !is_uploaded_file($f['tmp_name'])) out(['ok' => false, 'error' => "$label : le fichier n'a pas pu être reçu."], 400);
    if (!preg_match('/\.(pdf|docx?)$/i', $f['name'])) out(['ok' => false, 'error' => "$label : envoyez un fichier PDF ou Word."], 400);
    if ($f['size'] > 5 * 1024 * 1024) out(['ok' => false, 'error' => "$label : 5 Mo maximum."], 400);
    $ext = strtolower(pathinfo($f['name'], PATHINFO_EXTENSION));
    $data = file_get_contents($f['tmp_name']);
    if ($data === false || !real_type(substr($data, 0, 8), $ext)) out(['ok' => false, 'error' => "$label : envoyez un fichier PDF ou Word."], 400);
    $attachments[] = ['filename' => ($key === 'cv' ? 'CV' : 'Lettre') . "_$who.$ext", 'data' => $data];
}

$c = cfg();
$to = list_emails(($c['HR_TO'] ?? '') ?: ($c['TO_EMAIL'] ?? ''));
if (!$to || empty($c['FROM_EMAIL']) || empty($c['TURNSTILE_SECRET']))
    out(['ok' => false, 'error' => "L'envoi en ligne n'est pas encore activé. Écrivez à ressourceshumaines@cbc.ht avec votre CV."], 503);
if (!human_ok()) out(['ok' => false, 'error' => 'La vérification anti-robot a échoué. Rechargez la page et réessayez.'], 400);

$names = implode(', ', array_map(fn($a) => esc($a['filename']), $attachments));
$html = '<div style="font-family:Arial,sans-serif;font-size:15px;color:#013462">'
    . '<h2 style="margin:0 0 6px">Nouvelle candidature spontanée</h2>'
    . '<p style="margin:0 0 16px;color:#555">Reçue depuis le formulaire « Offre d\'emploi » du site CBC. Répondez directement à ce courriel pour écrire au candidat.</p>'
    . '<table style="border-collapse:collapse">' . rows_html($labels, $v) . '</table>'
    . '<p style="margin-top:16px;color:#555">Pièces jointes : ' . $names . '</p></div>';

$ok = send_mail($to, $v['courriel'], "Candidature spontanée : {$v['prenom']} {$v['nom']} ({$v['domaine']})", $html, $attachments);
if (!$ok) out(['ok' => false, 'error' => "L'envoi n'a pas fonctionné. Réessayez plus tard ou écrivez à ressourceshumaines@cbc.ht."], 502);
out(['ok' => true]);
