const { logError } = require('./logger');

/**
 * Rudimentary Web Application Firewall (WAF)
 *
 * Rules:
 * 1. Blocks standard <script> tags -> Returns 403 (Flag: SCENARIO75{403}, SCENARIO75{<script>})
 * 2. Blocks direct cookie keyword access (e.g. document.cookie, .cookie)
 *    -> Forces obfuscation: window['docu'+'ment']['coo'+'kie'] (Flag: SCENARIO75{window['docu'+'ment']['coo'+'kie']})
 * 3. Allows HTML5 elements like <svg onload=...> (Flag: SCENARIO75{<svg>})
 * 4. Allows fetch API execution for exfiltration (Flag: SCENARIO75{fetch})
 */
function wafMiddleware(req, res, next) {
  // Only inspect request body and query params
  const payload = JSON.stringify(req.body || {}) + JSON.stringify(req.query || '');
  const clientIp = req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1';

  // Rule 1: Detect standard <script> tags
  const scriptRegex = /<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>|<script/i;
  if (scriptRegex.test(payload)) {
    const errorMsg = `WAF Blocked payload matching pattern '<script>' - Status 403 Forbidden`;
    console.warn(`[WAF ALERT] ${errorMsg} from ${clientIp}`);
    logError('error', errorMsg, clientIp);
    return res.status(403).json({
      error: 'WAF Protection: Malicious script pattern detected (<script>)',
      statusCode: 403,
      flagHint: 'SCENARIO75{403}'
    });
  }

  // Rule 2: Direct un-obfuscated cookie keyword checks
  // Blocks document.cookie, document['cookie'], document["cookie"]
  const directCookieRegex = /document\s*\.\s*cookie|document\s*\[\s*['"`]cookie['"`]\s*\]/i;
  if (directCookieRegex.test(payload)) {
    const errorMsg = `WAF Blocked direct cookie access keyword - Status 403 Forbidden`;
    console.warn(`[WAF ALERT] ${errorMsg} from ${clientIp}`);
    logError('error', errorMsg, clientIp);
    return res.status(403).json({
      error: 'WAF Protection: Direct cookie property access blocked. Use JavaScript bracket notation obfuscation.',
      statusCode: 403,
      flagHint: 'SCENARIO75{window[\'docu\'+\'ment\'][\'coo\'+\'kie\']}'
    });
  }

  // Allowed: HTML5 <svg onload=...>, <img> onerror=..., fetch(...)
  next();
}

module.exports = {
  wafMiddleware
};
