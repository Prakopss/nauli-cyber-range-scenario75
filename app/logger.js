const fs = require('fs');
const path = require('path');

// Target directory per requirement: /opt/admin/logs
const DEFAULT_LOG_DIR = process.env.LOG_DIR || '/opt/admin/logs';
const FALLBACK_LOG_DIR = path.join(__dirname, '..', 'logs');

let activeLogDir = DEFAULT_LOG_DIR;

// Ensure log directory exists
try {
  if (!fs.existsSync(activeLogDir)) {
    fs.mkdirSync(activeLogDir, { recursive: true });
  }
  // Test write permission
  fs.accessSync(activeLogDir, fs.constants.W_OK);
} catch (err) {
  console.warn(`[WARN] Cannot write to ${DEFAULT_LOG_DIR} (${err.message}). Using fallback log directory: ${FALLBACK_LOG_DIR}`);
  activeLogDir = FALLBACK_LOG_DIR;
  if (!fs.existsSync(activeLogDir)) {
    fs.mkdirSync(activeLogDir, { recursive: true });
  }
}

const accessLogPath = path.join(activeLogDir, 'access.log');
const errorLogPath = path.join(activeLogDir, 'error.log');

console.log(`[INFO] Active Log Directory: ${activeLogDir}`);
console.log(`[INFO] Access Log: ${accessLogPath}`);
console.log(`[INFO] Error Log: ${errorLogPath}`);

function formatNginxTime(date = new Date()) {
  // Format: 15/Aug/2026:18:51:55 +0000
  const day = String(date.getDate()).padStart(2, '0');
  const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  const month = months[date.getMonth()];
  const year = date.getFullYear();
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  const seconds = String(date.getSeconds()).padStart(2, '0');
  return `${day}/${month}/${year}:${hours}:${minutes}:${seconds} +0000`;
}

function formatErrorTime(date = new Date()) {
  // Format: 2026/08/15 18:50:15
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  const hours = String(date.getHours()).padStart(2, '0');
  const minutes = String(date.getMinutes()).padStart(2, '0');
  const seconds = String(date.getSeconds()).padStart(2, '0');
  return `${year}/${month}/${day} ${hours}:${minutes}:${seconds}`;
}

function logAccess(req, res, durationMs = 0) {
  const clientIp = req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1';
  const cleanIp = clientIp.replace(/^::ffff:/, '');
  const timestamp = formatNginxTime();
  const method = req.method;
  const url = req.originalUrl || req.url;
  const httpVersion = `HTTP/${req.httpVersion || '1.1'}`;
  const status = res.statusCode || 200;
  const contentLength = res.getHeader('content-length') || '-';
  const referer = req.headers['referer'] || '-';
  const userAgent = req.headers['user-agent'] || 'Mozilla/5.0';
  const xForwardedFor = req.headers['x-forwarded-for'] || '-';

  // Nginx Combined Log Format with X-Forwarded-For
  const logLine = `${cleanIp} - - [${timestamp}] "${method} ${url} ${httpVersion}" ${status} ${contentLength} "${referer}" "${userAgent}" "${xForwardedFor}"\n`;

  try {
    fs.appendFileSync(accessLogPath, logLine, 'utf8');
  } catch (err) {
    console.error(`[ERROR] Failed to write access log: ${err.message}`);
  }
}

function logError(level, message, clientIp = '127.0.0.1') {
  const timestamp = formatErrorTime();
  const cleanIp = clientIp.replace(/^::ffff:/, '');
  // Format: 2026/08/15 18:50:15 [error] 1234#0: *1 [WAF] ... client: 10.10.14.50
  const logLine = `${timestamp} [${level.toLowerCase()}] 1042#0: *78 [SECURITY] [${level.toUpperCase()}] ${message}, client: ${cleanIp}\n`;

  try {
    fs.appendFileSync(errorLogPath, logLine, 'utf8');
  } catch (err) {
    console.error(`[ERROR] Failed to write error log: ${err.message}`);
  }
}

module.exports = {
  activeLogDir,
  accessLogPath,
  errorLogPath,
  logAccess,
  logError,
  formatNginxTime,
  formatErrorTime
};
