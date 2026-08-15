const fs = require('fs');
const path = require('path');

const LOG_DIR = process.env.LOG_DIR || '/opt/admin/logs';
const FALLBACK_DIR = path.join(__dirname, '..', 'logs');

let targetDir = LOG_DIR;

try {
  if (!fs.existsSync(targetDir)) {
    fs.mkdirSync(targetDir, { recursive: true });
  }
  fs.accessSync(targetDir, fs.constants.W_OK);
} catch (e) {
  targetDir = FALLBACK_DIR;
  if (!fs.existsSync(targetDir)) {
    fs.mkdirSync(targetDir, { recursive: true });
  }
}

const accessLogPath = path.join(targetDir, 'access.log');
const errorLogPath = path.join(targetDir, 'error.log');

const months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];

function getNginxTime(d = new Date()) {
  const day = String(d.getDate()).padStart(2, '0');
  const month = months[d.getMonth()];
  const year = d.getFullYear();
  const h = String(d.getHours()).padStart(2, '0');
  const m = String(d.getMinutes()).padStart(2, '0');
  const s = String(d.getSeconds()).padStart(2, '0');
  return `${day}/${month}/${year}:${h}:${m}:${s} +0000`;
}

function getErrorTime(d = new Date()) {
  const year = d.getFullYear();
  const month = String(d.getMonth() + 1).padStart(2, '0');
  const day = String(d.getDate()).padStart(2, '0');
  const h = String(d.getHours()).padStart(2, '0');
  const m = String(d.getMinutes()).padStart(2, '0');
  const s = String(d.getSeconds()).padStart(2, '0');
  return `${year}/${month}/${day} ${h}:${m}:${s}`;
}

function logAccess(req, res) {
  const ip = (req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1').replace(/^::ffff:/, '');
  const time = getNginxTime();
  const method = req.method;
  const url = req.originalUrl || req.url;
  const httpVer = `HTTP/${req.httpVersion || '1.1'}`;
  const status = res.statusCode || 200;
  const bytes = res.getHeader('content-length') || '-';
  const referer = req.headers['referer'] || '-';
  const ua = req.headers['user-agent'] || 'Mozilla/5.0';
  const xff = req.headers['x-forwarded-for'] || '-';

  const line = `${ip} - - [${time}] "${method} ${url} ${httpVer}" ${status} ${bytes} "${referer}" "${ua}" "${xff}"\n`;

  try {
    fs.appendFileSync(accessLogPath, line, 'utf8');
  } catch (err) {
    console.error('Failed writing access.log:', err.message);
  }
}

function logError(level, message, ip = '127.0.0.1') {
  const time = getErrorTime();
  const cleanIp = ip.replace(/^::ffff:/, '');
  const line = `${time} [${level.toLowerCase()}] 1042#0: *78 [SECURITY] [${level.toUpperCase()}] ${message}, client: ${cleanIp}\n`;

  try {
    fs.appendFileSync(errorLogPath, line, 'utf8');
  } catch (err) {
    console.error('Failed writing error.log:', err.message);
  }
}

module.exports = {
  logAccess,
  logError,
  accessLogPath,
  errorLogPath,
  targetDir
};
