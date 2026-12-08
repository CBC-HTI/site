<?php
// Shared code for the two site forms (message.php, candidature.php).
// Settings live in config.php (same folder, never in Git). See config.example.php.

if (basename($_SERVER['SCRIPT_FILENAME'] ?? '') === basename(__FILE__)) { http_response_code(404); exit; }

header('Content-Type: application/json; charset=utf-8');
header('Cache-Control: no-store');
header('X-Content-Type-Options: nosniff');

function out(array $body, int $status = 200): void {
    http_response_code($status);
    echo json_encode($body, JSON_UNESCAPED_UNICODE);
    exit;
}

function cfg(): array {
    static $c = null;
    if ($c === null) {
        $file = __DIR__ . '/config.php';
        $c = is_file($file) ? (require $file) : [];
        if (!is_array($c)) $c = [];
    }
    return $c;
}

function clean($v, int $max = 2000): string {
    if (!is_string($v)) return '';
    $v = trim(str_replace("\0", '', $v));
    return mb_substr($v, 0, $max, 'UTF-8');
}

function esc(string $s): string { return htmlspecialchars($s, ENT_QUOTES, 'UTF-8'); }

// One-line header values only (no line breaks = no header injection)
function hdr(string $s): string { return trim(preg_replace('/[\r\n]+/', ' ', $s)); }

function valid_email(string $e): bool {
    return (bool) preg_match('/^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/', $e) && filter_var($e, FILTER_VALIDATE_EMAIL);
}

function list_emails(string $s): array {
    return array_values(array_filter(array_map('trim', explode(',', $s)), 'valid_email'));
}

// Only POST, only from this site
function guard_request(int $maxBytes): void {
    if (($_SERVER['REQUEST_METHOD'] ?? '') !== 'POST') out(['ok' => false, 'error' => 'Méthode non autorisée.'], 405);
    $origin = $_SERVER['HTTP_ORIGIN'] ?? '';
    if ($origin !== '') {
        $oh = strtolower((string) parse_url($origin, PHP_URL_HOST));
        $host = strtolower(preg_replace('/:\d+$/', '', $_SERVER['HTTP_HOST'] ?? ''));
        if ($oh === '' || $oh !== $host) out(['ok' => false, 'error' => 'Requête refusée.'], 403);
    }
    if ((int) ($_SERVER['CONTENT_LENGTH'] ?? 0) > $maxBytes) out(['ok' => false, 'error' => 'Envoi trop lourd.'], 413);
}

// Spam traps: hidden field filled, or form sent in under 3 seconds -> answer OK, send nothing
function is_bot(): bool {
    return clean($_POST['site_web'] ?? '') !== '' || (int) ($_POST['ms'] ?? 0) < 3000;
}

function http_post(string $url, $body, array $headers = []): array {
    if (function_exists('curl_init')) {
        $ch = curl_init($url);
        curl_setopt_array($ch, [
            CURLOPT_POST => true, CURLOPT_POSTFIELDS => $body, CURLOPT_HTTPHEADER => $headers,
            CURLOPT_RETURNTRANSFER => true, CURLOPT_TIMEOUT => 20,
        ]);
        $res = curl_exec($ch);
        $code = (int) curl_getinfo($ch, CURLINFO_HTTP_CODE);
        curl_close($ch);
        return [$code, $res === false ? '' : $res];
    }
    $ctx = stream_context_create(['http' => [
        'method' => 'POST', 'timeout' => 20, 'ignore_errors' => true,
        'header' => implode("\r\n", array_merge($headers, is_array($body) ? ['Content-Type: application/x-www-form-urlencoded'] : [])),
        'content' => is_array($body) ? http_build_query($body) : $body,
    ]]);
    $res = @file_get_contents($url, false, $ctx);
    $code = 0;
    foreach ($http_response_header ?? [] as $h) if (preg_match('#^HTTP/\S+\s+(\d+)#', $h, $m)) $code = (int) $m[1];
    return [$code, $res === false ? '' : $res];
}

// Cloudflare Turnstile, checked on the server
function human_ok(): bool {
    $secret = cfg()['TURNSTILE_SECRET'] ?? '';
    $token = clean($_POST['cf-turnstile-response'] ?? '', 2048);
    if ($secret === '' || $token === '') return false;
    $body = ['secret' => $secret, 'response' => $token];
    if (!empty($_SERVER['REMOTE_ADDR'])) $body['remoteip'] = $_SERVER['REMOTE_ADDR'];
    [$code, $res] = http_post('https://challenges.cloudflare.com/turnstile/v0/siteverify', $body);
    $j = json_decode($res, true);
    return $code === 200 && is_array($j) && ($j['success'] ?? false) === true;
}

function rows_html(array $labels, array $v): string {
    $rows = '';
    foreach ($labels as [$k, $l]) {
        if (($v[$k] ?? '') === '') continue;
        $rows .= '<tr><td style="padding:6px 14px 6px 0;color:#555;vertical-align:top;white-space:nowrap">' . esc($l)
            . '</td><td style="padding:6px 0">' . nl2br(esc($v[$k])) . '</td></tr>';
    }
    return $rows;
}

/**
 * Send an e-mail. Uses Resend if RESEND_API_KEY is set, otherwise the server's own mail().
 * $attachments: [['filename' => ..., 'data' => raw bytes], ...]
 */
function send_mail(array $to, string $replyTo, string $subject, string $html, array $attachments = []): bool {
    $c = cfg();
    $from = hdr($c['FROM_EMAIL'] ?? '');
    $subject = hdr(mb_substr($subject, 0, 200, 'UTF-8'));
    if ($from === '' || !$to) return false;

    if (!empty($c['RESEND_API_KEY'])) {
        $payload = ['from' => $from, 'to' => $to, 'reply_to' => $replyTo, 'subject' => $subject, 'html' => $html];
        if ($attachments) $payload['attachments'] = array_map(fn($a) => ['filename' => $a['filename'], 'content' => base64_encode($a['data'])], $attachments);
        [$code] = http_post('https://api.resend.com/emails', json_encode($payload), [
            'Authorization: Bearer ' . $c['RESEND_API_KEY'], 'Content-Type: application/json',
        ]);
        return $code >= 200 && $code < 300;
    }

    // Server mail(): FROM_EMAIL must be an address of this domain (e.g. CBC <noreply@cbc.ht>)
    $b = 'cbc' . bin2hex(random_bytes(12));
    $headers = "From: $from\r\nReply-To: " . hdr($replyTo) . "\r\nMIME-Version: 1.0\r\n";
    $htmlPart = "Content-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64\r\n\r\n" . chunk_split(base64_encode($html));
    if ($attachments) {
        $headers .= "Content-Type: multipart/mixed; boundary=\"$b\"";
        $body = "--$b\r\n$htmlPart";
        foreach ($attachments as $a) {
            $fn = preg_replace('/[^\w.-]+/', '_', $a['filename']);
            $body .= "--$b\r\nContent-Type: application/octet-stream; name=\"$fn\"\r\nContent-Transfer-Encoding: base64\r\n"
                . "Content-Disposition: attachment; filename=\"$fn\"\r\n\r\n" . chunk_split(base64_encode($a['data']));
        }
        $body .= "--$b--";
    } else {
        $headers .= "Content-Type: text/html; charset=UTF-8\r\nContent-Transfer-Encoding: base64";
        $body = chunk_split(base64_encode($html));
    }
    $envelope = preg_match('/<([^>]+)>/', $from, $m) ? $m[1] : $from;
    return mail(implode(', ', $to), '=?UTF-8?B?' . base64_encode($subject) . '?=', $body, $headers, '-f' . $envelope);
}
