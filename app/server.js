const express = require('express');
const cookieParser = require('cookie-parser');
const path = require('path');
const fs = require('fs');
const { logAccess, logError, targetDir } = require('./logger');
const { wafMiddleware } = require('./waf');

const app = express();
const PORT = process.env.PORT || 3075;
const ADMIN_SESSION = 'adm_sess_9a8b7c6d5e4f3a2b1c';

let feedbackList = [
  {
    id: 'FB-1001',
    author: 'analyst',
    category: 'security',
    comments: 'Routine review completed for internal proxy configurations.',
    timestamp: new Date().toISOString()
  }
];

app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(cookieParser());

app.use((req, res, next) => {
  res.setHeader('X-Powered-By', 'Node.js');
  res.on('finish', () => {
    logAccess(req, res);
  });
  next();
});

app.use('/css', express.static(path.join(__dirname, 'public', 'css')));
app.use('/js', express.static(path.join(__dirname, 'public', 'js')));

app.get('/robots.txt', (req, res) => {
  res.type('text/plain');
  res.sendFile(path.join(__dirname, 'public', 'robots.txt'));
});

app.get('/', (req, res) => {
  if (!req.cookies.pre_mfa_session && !req.cookies.session_id && !req.cookies.adm_sess) {
    res.cookie('pre_mfa_session', 'pending_mfa_verification', {
      httpOnly: false,
      secure: false,
      path: '/'
    });
  }
  res.sendFile(path.join(__dirname, 'views', 'index.html'));
});

app.all('/api/feedback', (req, res, next) => {
  if (req.method !== 'POST') {
    return res.status(405).json({
      error: 'Method Not Allowed. Use POST.'
    });
  }
  next();
});

app.post('/api/feedback', wafMiddleware, (req, res) => {
  const { author, category, comments } = req.body;

  if (!comments) {
    return res.status(400).json({ error: 'Comments required' });
  }

  const item = {
    id: `FB-${Math.floor(1000 + Math.random() * 9000)}`,
    author: author || 'anonymous',
    category: category || 'general',
    comments: comments,
    timestamp: new Date().toISOString()
  };

  feedbackList.unshift(item);

  return res.status(200).json({
    success: true,
    id: item.id
  });
});

app.get('/api/verify-mfa', (req, res) => {
  res.sendFile(path.join(__dirname, 'views', 'mfa.html'));
});

app.post('/api/verify-mfa', (req, res) => {
  const { otp } = req.body;
  if (otp === '757575') {
    res.cookie('session_id', ADMIN_SESSION, { path: '/' });
    return res.redirect('/dashboard');
  }
  return res.status(401).json({ error: 'Invalid MFA PIN' });
});

app.get('/dashboard', (req, res) => {
  const cookieHeader = req.headers['cookie'] || '';
  const clientIp = (req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1').replace(/^::ffff:/, '');

  const hasAdminCookie =
    (req.cookies.session_id && req.cookies.session_id.startsWith('adm_sess')) ||
    (req.cookies.adm_sess && req.cookies.adm_sess.startsWith('adm_sess')) ||
    cookieHeader.includes('adm_sess');

  if (hasAdminCookie) {
    if (clientIp.includes('10.10.14.') || req.cookies.pre_mfa_session === 'pending_mfa_verification') {
      logError('CRITICAL', 'Authentication bypass anomaly: Replayed session cookie used without MFA verification', clientIp);
    }

    let tpl = fs.readFileSync(path.join(__dirname, 'views', 'dashboard.html'), 'utf8');

    const feedHtml = feedbackList.map(item => `
      <div class="feedback-item">
        <span class="meta">${item.author} (${item.category}) - ${item.id}</span>
        <div class="content">${item.comments}</div>
      </div>
    `).join('\n');

    tpl = tpl.replace('{{FEEDBACK_PAYLOADS}}', feedHtml);
    return res.send(tpl);
  }

  if (req.cookies.pre_mfa_session === 'pending_mfa_verification') {
    return res.redirect('/api/verify-mfa');
  }

  return res.redirect('/');
});

app.all('/api/exfiltrate', (req, res) => {
  const data = req.query.cookie || req.body?.cookie || req.query.c || 'none';
  const clientIp = (req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1').replace(/^::ffff:/, '');
  console.log(`[Exfiltration Probe] IP: ${clientIp} -> Cookie: ${data}`);
  res.status(200).json({ status: 'ok', token: ADMIN_SESSION });
});

app.get('/logout', (req, res) => {
  res.clearCookie('pre_mfa_session');
  res.clearCookie('session_id');
  res.clearCookie('adm_sess');
  res.redirect('/');
});

app.listen(PORT, '0.0.0.0', () => {
  console.log(`Admin Feedback System running on port ${PORT}`);
  console.log(`Log Directory: ${targetDir}`);
});
