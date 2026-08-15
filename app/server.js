const express = require('express');
const cookieParser = require('cookie-parser');
const path = require('path');
const fs = require('fs');
const { logAccess, logError, activeLogDir } = require('./logger');
const { wafMiddleware } = require('./waf');

const app = express();
const PORT = process.env.PORT || 3075;

// Valid admin session token constant (uses required prefix 'adm_sess')
const VALID_ADMIN_SESSION = 'adm_sess_9a8b7c6d5e4f3a2b1c';

// In-memory feedback store
const feedbackStore = [
  {
    id: 'FB-1001',
    author: 'analyst',
    category: 'security',
    comments: 'Routine review completed for proxy configs.',
    timestamp: new Date().toISOString()
  }
];

// In-memory exfiltration store for CTF demonstration
const exfiltratedCookies = [];

// Middleware
app.use(express.json());
app.use(express.urlencoded({ extended: true }));
app.use(cookieParser());

// Custom Header Requirement: X-Powered-By: Node.js (Flag: SCENARIO75{Node.js})
app.use((req, res, next) => {
  res.setHeader('X-Powered-By', 'Node.js');

  // Intercept response finish for Nginx-style access logging
  const startTime = Date.now();
  res.on('finish', () => {
    logAccess(req, res, Date.now() - startTime);
  });

  next();
});

// Static assets
app.use('/css', express.static(path.join(__dirname, 'public', 'css')));
app.use('/js', express.static(path.join(__dirname, 'public', 'js')));

// Serve robots.txt
app.get('/robots.txt', (req, res) => {
  res.type('text/plain');
  res.sendFile(path.join(__dirname, 'public', 'robots.txt'));
});

// Root: Feedback submission portal & Pre-MFA cookie issuance
app.get('/', (req, res) => {
  // Session Initialization Requirement:
  // Cookie named exactly 'pre_mfa_session' with value 'pending_mfa_verification'
  // Cookie vulnerability: HttpOnly MUST be set to False (Flag: SCENARIO75{pre_mfa_session}, SCENARIO75{pending_mfa_verification}, SCENARIO75{False})
  if (!req.cookies.pre_mfa_session && !req.cookies.adm_sess && !req.cookies.session_id) {
    res.cookie('pre_mfa_session', 'pending_mfa_verification', {
      httpOnly: false, // Intentionally vulnerable (Flag: SCENARIO75{False})
      secure: false,
      path: '/'
    });
  }

  res.sendFile(path.join(__dirname, 'views', 'index.html'));
});

// Reject non-POST requests to feedback endpoint (Flag: SCENARIO75{POST})
app.all('/api/feedback', (req, res, next) => {
  if (req.method !== 'POST') {
    return res.status(405).json({
      error: 'Method Not Allowed. Feedback submissions must exclusively use POST method.',
      flagHint: 'SCENARIO75{POST}'
    });
  }
  next();
});

// Feedback submission endpoint (Protected by WAF)
app.post('/api/feedback', wafMiddleware, (req, res) => {
  const { author, category, comments } = req.body;

  if (!comments) {
    return res.status(400).json({ error: 'Comments field is required.' });
  }

  const submission = {
    id: `FB-${Math.floor(1000 + Math.random() * 9000)}`,
    author: author || 'anonymous',
    category: category || 'general',
    comments: comments,
    timestamp: new Date().toISOString()
  };

  feedbackStore.unshift(submission);

  console.log(`[FEEDBACK INGESTED] ID: ${submission.id} | Author: ${submission.author}`);

  res.status(200).json({
    message: 'Feedback submitted successfully',
    id: submission.id,
    flagHint: 'SCENARIO75{POST}'
  });
});

// MFA Verification Endpoint
app.get('/api/verify-mfa', (req, res) => {
  res.sendFile(path.join(__dirname, 'views', 'mfa.html'));
});

app.post('/api/verify-mfa', (req, res) => {
  const { otp } = req.body;
  // Simulated OTP check
  if (otp === '757575') {
    // Issue privileged session cookie
    res.cookie('session_id', VALID_ADMIN_SESSION, {
      httpOnly: false,
      path: '/'
    });
    return res.redirect('/dashboard');
  }
  return res.status(401).json({ error: 'Invalid MFA verification token.' });
});

// Restricted Admin Dashboard
app.get('/dashboard', (req, res) => {
  const cookieHeader = req.headers['cookie'] || '';
  const clientIp = req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1';

  // Check for admin session cookie with required prefix 'adm_sess' (Flag: SCENARIO75{adm_sess})
  const hasAdmCookie =
    (req.cookies.session_id && req.cookies.session_id.startsWith('adm_sess')) ||
    (req.cookies.adm_sess && req.cookies.adm_sess.startsWith('adm_sess')) ||
    cookieHeader.includes('adm_sess');

  // PHASE 3: MFA Bypass via Session Replay
  // If user replays a valid stolen admin cookie, backend logic completely skips /api/verify-mfa (Flag: SCENARIO75{/api/verify-mfa})
  if (hasAdmCookie) {
    // Telemetry Anomaly Logging:
    // If request originates from untrusted/external IP (e.g. 10.10.14.50), log CRITICAL security warning
    if (clientIp.includes('10.10.14.') || req.cookies.pre_mfa_session === 'pending_mfa_verification') {
      logError('CRITICAL', 'Authentication bypass anomaly: Stolen admin session cookie reused from unverified source without MFA', clientIp);
    }

    // Read dashboard template
    let dashboardHtml = fs.readFileSync(path.join(__dirname, 'views', 'dashboard.html'), 'utf8');

    // Build payload feed inside container with CSS class name 'xss-payload' (Flag: SCENARIO75{xss-payload})
    const payloadItems = feedbackStore.map(fb => `
      <div style="border-left: 3px solid var(--accent); padding: 0.75rem; margin-bottom: 0.75rem; background: #0f172a;">
        <div style="font-size: 0.8rem; color: var(--text-secondary); margin-bottom: 0.25rem;">
          From: <strong>${fb.author}</strong> | Category: <span class="badge">${fb.category}</span> | ID: ${fb.id}
        </div>
        <div class="feedback-content" style="color: var(--text-primary);">
          ${fb.comments}
        </div>
      </div>
    `).join('\n');

    dashboardHtml = dashboardHtml.replace('{{FEEDBACK_PAYLOADS}}', payloadItems);

    return res.send(dashboardHtml);
  }

  // Unauthenticated / Incomplete MFA -> Redirect to MFA endpoint
  if (req.cookies.pre_mfa_session === 'pending_mfa_verification') {
    return res.redirect('/api/verify-mfa');
  }

  // No session at all -> redirect to root
  return res.redirect('/');
});

// Red Team Exfiltration Listener Endpoint (Demonstrates fetch API exfiltration)
app.all('/api/exfiltrate', (req, res) => {
  const cookieData = req.query.cookie || req.body?.cookie || req.query.c || 'none';
  const clientIp = req.headers['x-forwarded-for']?.split(',')[0].trim() || req.socket.remoteAddress || '127.0.0.1';

  exfiltratedCookies.push({
    cookie: cookieData,
    ip: clientIp,
    time: new Date().toISOString()
  });

  console.log(`[EXFILTRATION RECEIVED] Stolen Cookie: "${cookieData}" from IP: ${clientIp}`);

  res.status(200).json({
    status: 'exfiltrated',
    receivedCookie: cookieData,
    adminSessionToken: VALID_ADMIN_SESSION,
    flagHint: 'SCENARIO75{fetch}'
  });
});

// Administrative Cookie Helper (for local testing / bot simulation)
app.get('/api/admin-token-seed', (req, res) => {
  res.json({
    admin_session_cookie: VALID_ADMIN_SESSION,
    cookie_name: 'session_id',
    prefix: 'adm_sess'
  });
});

// Logout
app.get('/logout', (req, res) => {
  res.clearCookie('pre_mfa_session');
  res.clearCookie('session_id');
  res.clearCookie('adm_sess');
  res.redirect('/');
});

// Start Server
app.listen(PORT, '0.0.0.0', () => {
  console.log(`=======================================================`);
  console.log(`  Nauli Cyber Range: Admin Feedback System Running`);
  console.log(`  Target Port : HTTP ${PORT}`);
  console.log(`  Log Dir     : ${activeLogDir}`);
  console.log(`  Admin Token : ${VALID_ADMIN_SESSION}`);
  console.log(`=======================================================`);
});
