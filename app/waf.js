const { logError } = require('./logger');

function wafMiddleware(req, res, next) {
  const bodyStr = JSON.stringify(req.body || {});
  const queryStr = JSON.stringify(req.query || {});
  const payload = `${bodyStr} ${queryStr}`;
  const clientIp = (req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1').replace(/^::ffff:/, '');

  if (/<script\b[^<]*(?:(?!<\/script>)<[^<]*)*<\/script>|<script/i.test(payload)) {
    logError('error', "Blocked payload matching pattern '<script>' - Status 403 Forbidden", clientIp);
    return res.status(403).json({
      error: 'Forbidden: Script tag detected by filter.',
      status: 403
    });
  }

  if (/document\s*\.\s*cookie|document\s*\[\s*['"`]cookie['"`]\s*\]/i.test(payload)) {
    logError('error', 'Blocked direct cookie access keyword - Status 403 Forbidden', clientIp);
    return res.status(403).json({
      error: 'Forbidden: Direct cookie property access blocked.',
      status: 403
    });
  }

  next();
}

module.exports = {
  wafMiddleware
};
