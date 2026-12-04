<?php
// Link previews on Apache (docs/API.md "Link previews"; 29 Nov 2026). Copied to dist/ by
// scripts/prerender.mjs with the API's address filled in; .htaccess sends only the chat apps'
// preview bots here, and only on a share link's page. It asks the API for the page (the app
// shell with the link's own title, words and picture) and answers it; if the API has none or
// can't be reached, the app shell itself.
$api = '__API_ORIGIN__';
$path = parse_url($_SERVER['REQUEST_URI'] ?? '/', PHP_URL_PATH) ?: '/';
$context = stream_context_create(['http' => ['timeout' => 5, 'ignore_errors' => true]]);
$html = @file_get_contents($api . '/api/previews/page?path=' . rawurlencode($path), false, $context);
$found = $html !== false && isset($http_response_header[0]) && preg_match('/\s200\s/', $http_response_header[0] . ' ');

header('Content-Type: text/html; charset=utf-8');
header('X-Robots-Tag: noindex');
if ($found) {
  header('Cache-Control: public, max-age=300');
  echo $html;
} else {
  header('Cache-Control: no-cache');
  readfile(__DIR__ . '/app-shell.html');
}
